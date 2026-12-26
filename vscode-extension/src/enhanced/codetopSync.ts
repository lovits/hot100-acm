import * as fs from 'fs';
import * as path from 'path';
import * as vscode from 'vscode';
import { HOT_100_IDS, canonicalIdFromAny } from '../data/hot100Data';
import { CatalogProblem, catalog, collectionLabels, frequency } from './catalog';
import {
    CodetopSnapshot,
    HEAT_EMOJIS,
    HEAT_LABELS,
    HEAT_RULE_SPECS,
    ProblemCompanyFreq,
    ProblemFrequency,
    computeHeat,
    isSnapshotStale,
    mergeSnapshotIntoCatalog,
    weekKeyOf
} from './frequency';
import { escapeHtml } from '../utils/htmlUtil';

const CACHE_KEY = 'codetopFrequencyCache';
const DEFAULT_SNAPSHOT_URL = 'https://raw.githubusercontent.com/lovits/hot100-acm/main/data/codetop-frequency.json';

function parseIsoDateCn(raw: unknown): string {
    if (typeof raw !== 'string' || !raw) return '';
    const ts = Date.parse(raw);
    if (!Number.isFinite(ts)) return raw.slice(0, 10);
    return new Date(ts + 8 * 3_600_000).toISOString().slice(0, 10);
}

export class CodetopSyncService {
    private snapshot?: CodetopSnapshot;
    private sourceLabel: 'bundled' | 'cache' | 'remote' | 'live' = 'bundled';
    private readonly _onUpdated = new vscode.EventEmitter<CodetopSnapshot>();
    readonly onUpdated = this._onUpdated.event;

    constructor(private readonly context: vscode.ExtensionContext) {
        this.loadInitial();
    }

    get currentSnapshot(): CodetopSnapshot | undefined {
        return this.snapshot;
    }

    get currentSourceLabel(): string {
        return {
            bundled: '随包快照',
            cache: '本地缓存',
            remote: 'GitHub 周快照',
            live: 'CodeTop 实时接口'
        }[this.sourceLabel];
    }

    private loadInitial(): void {
        let bundled: CodetopSnapshot | undefined;
        try {
            const file = path.join(this.context.extensionPath, 'data', 'codetop-frequency.json');
            if (fs.existsSync(file)) {
                bundled = JSON.parse(fs.readFileSync(file, 'utf8')) as CodetopSnapshot;
            }
        } catch {
            // ignore corrupt bundled file
        }
        const cached = this.context.globalState?.get<CodetopSnapshot>(CACHE_KEY);
        const bundledTs = Date.parse(bundled?.capturedAt || '') || 0;
        const cachedTs = Date.parse(cached?.capturedAt || '') || 0;

        if (cached && cachedTs >= bundledTs && cached.problems) {
            this.snapshot = cached;
            this.sourceLabel = 'cache';
        } else if (bundled && bundled.problems) {
            this.snapshot = bundled;
            this.sourceLabel = 'bundled';
        }
        if (this.snapshot) {
            mergeSnapshotIntoCatalog(catalog, this.snapshot, HOT_100_IDS);
        }
    }

    private async applyAndSave(snapshot: CodetopSnapshot, source: 'remote' | 'live'): Promise<CodetopSnapshot> {
        this.snapshot = snapshot;
        this.sourceLabel = source;
        mergeSnapshotIntoCatalog(catalog, snapshot, HOT_100_IDS);
        await this.context.globalState?.update(CACHE_KEY, snapshot);
        this._onUpdated.fire(snapshot);
        return snapshot;
    }

    async autoCheck(): Promise<boolean> {
        const cfg = vscode.workspace.getConfiguration('hot100Pro');
        if (!cfg.get<boolean>('codetopAutoSync', true)) return false;
        const intervalDays = cfg.get<number>('codetopSyncIntervalDays', 7);
        if (!isSnapshotStale(this.snapshot?.capturedAt, intervalDays)) return false;
        try {
            await this.refreshFromSnapshot();
            return true;
        } catch {
            return false;
        }
    }

    async refreshFromSnapshot(): Promise<CodetopSnapshot> {
        const cfg = vscode.workspace.getConfiguration('hot100Pro');
        const url = cfg.get<string>('codetopSnapshotUrl', DEFAULT_SNAPSHOT_URL) || DEFAULT_SNAPSHOT_URL;
        const resp = await fetch(url, { signal: AbortSignal.timeout(15000) });
        if (!resp.ok) {
            throw new Error(`拉取周快照失败（HTTP ${resp.status}）`);
        }
        const data = (await resp.json()) as CodetopSnapshot;
        if (!data || typeof data !== 'object' || !data.problems || typeof data.problems !== 'object') {
            throw new Error('周快照格式无效');
        }
        return this.applyAndSave(data, 'remote');
    }

    async refreshLiveFromCodetop(): Promise<CodetopSnapshot> {
        const tracked = new Set(catalog.map(p => String(p.id)));
        const globalItems = new Map<string, { rank: number; value: number; lastAsked: string; companies: ProblemCompanyFreq[] }>();
        const top100Ids: number[] = [];
        let globalCount = 0;

        for (let page = 1; page <= 25; page++) {
            const resp = await fetch(`https://codetop.cc/api/questions/?page=${page}&ordering=-frequency`, {
                headers: { 'User-Agent': 'Mozilla/5.0 Hot100ACM' },
                signal: AbortSignal.timeout(12000)
            });
            if (!resp.ok) throw new Error(`CodeTop 接口请求失败（HTTP ${resp.status}）`);
            const data = (await resp.json()) as { count?: number; list?: any[] };
            if (page === 1) globalCount = Number(data.count || 0);
            const rows = data.list || [];
            if (!rows.length) break;
            rows.forEach((item, idx) => {
                const rank = (page - 1) * 20 + idx + 1;
                const cid = canonicalIdFromAny(item?.leetcode?.frontend_question_id);
                if (rank <= 100 && cid && !top100Ids.includes(Number(cid))) {
                    top100Ids.push(Number(cid));
                }
                if (cid && tracked.has(cid) && !globalItems.has(cid)) {
                    globalItems.set(cid, {
                        rank,
                        value: Number(item?.value || 0),
                        lastAsked: parseIsoDateCn(item?.time),
                        companies: []
                    });
                }
            });
            if (page >= 5 && [...tracked].every(id => globalItems.has(id))) break;
        }

        const nowIso = new Date().toISOString().replace(/\.\d{3}Z$/, 'Z');
        const weekKey = weekKeyOf(new Date());
        const prevSnap = this.snapshot;
        const problemsOut: Record<string, ProblemFrequency> = {};

        const sameWeek = prevSnap?.weekKey === weekKey;
        for (const p of catalog) {
            const key = String(p.id);
            const prev = prevSnap?.problems?.[key] || p.freq;
            const cur = globalItems.get(key);
            const rank = cur ? cur.rank : Number(prev?.rank ?? 999);
            const value = cur ? cur.value : Number(prev?.value ?? 0);
            const lastAsked = cur?.lastAsked || prev?.lastAsked || '';
            const baseVal = sameWeek ? (prev?.prevValue ?? prev?.value) : prev?.value;
            const baseRank = sameWeek ? (prev?.prevRank ?? prev?.rank) : prev?.rank;
            const hasPrev = (baseVal ?? 0) > 0;
            const prevValue = hasPrev ? Number(baseVal) : value;
            const prevRank = hasPrev && baseRank !== undefined ? Number(baseRank) : rank;
            const weeklyDelta = value - prevValue;
            const rankDelta = prevRank < 999 && rank < 999 ? prevRank - rank : 0;
            const heat = computeHeat({ value, rank, lastAsked, weeklyDelta }, nowIso);
            problemsOut[key] = {
                rank,
                prevRank,
                rankDelta,
                value,
                prevValue,
                weeklyDelta,
                lastAsked,
                companies: prev?.companies || [],
                updatedAt: nowIso,
                heatLevel: heat.heatLevel,
                heatLabel: heat.heatLabel,
                rising: heat.rising
            };
        }

        const topMovers = Object.entries(problemsOut)
            .filter(([, v]) => (v.weeklyDelta || 0) > 0 || (v.rankDelta || 0) > 0)
            .map(([id, v]) => ({
                id: Number(id),
                weeklyDelta: v.weeklyDelta || 0,
                rankDelta: v.rankDelta || 0,
                value: v.value,
                rank: v.rank || 999,
                heatLevel: v.heatLevel || 'cool'
            }))
            .sort((a, b) => b.weeklyDelta - a.weeklyDelta || b.rankDelta - a.rankDelta || b.value - a.value)
            .slice(0, 15);

        const prevTop = new Set(prevSnap?.top100Ids || []);
        const enteredTop100 = top100Ids.filter(id => prevTop.size > 0 && !prevTop.has(id));
        const droppedTop100 = [...prevTop].filter(id => top100Ids.length > 0 && !top100Ids.includes(id));

        const history = [
            { weekKey, capturedAt: nowIso, topMovers, enteredTop100, droppedTop100 },
            ...(prevSnap?.weeklyHistory || []).filter(h => h.weekKey !== weekKey)
        ].slice(0, 12);

        const next: CodetopSnapshot = {
            schemaVersion: 1,
            weekKey,
            capturedAt: nowIso,
            previousCapturedAt: prevSnap?.capturedAt,
            source: 'https://codetop.cc/api/questions/',
            companiesSource: 'https://codetop.cc/api/companies/',
            globalCount,
            companyCount: prevSnap?.companyCount,
            trackedCount: catalog.length,
            top100Ids,
            problems: problemsOut,
            weeklyHistory: history
        };
        return this.applyAndSave(next, 'live');
    }
}

export function renderWeeklyReportHtml(
    snapshot: CodetopSnapshot | undefined,
    sourceLabel: string,
    problems: CatalogProblem[],
    options: { collection?: string; heat?: string; company?: string } = {}
): string {
    const updatedStr = snapshot?.capturedAt
        ? new Date(Date.parse(snapshot.capturedAt) + 8 * 3_600_000).toISOString().replace('T', ' ').slice(0, 16) + ' (北京时间)'
        : '暂无快照';
    const weekKey = snapshot?.weekKey || '-';
    const companies = [...new Set(problems.flatMap(p => (p.freq.companies || []).map(c => c.name)))].sort((a, b) => a.localeCompare(b, 'zh-CN'));
    const collection = options.collection || '';
    const heat = options.heat || '';
    const company = options.company || '';

    const filtered = problems
        .filter(p => {
            if (collection === 'hot100' && !p.collections.includes('hot100')) return false;
            if (collection === 'codetop100' && !p.collections.includes('codetop100')) return false;
            if (collection === 'both' && !(p.collections.includes('hot100') && p.collections.includes('codetop100'))) return false;
            if (company && !p.freq.companies.some(c => c.name === company)) return false;
            const info = computeHeat(p.freq, snapshot?.capturedAt);
            if (heat === 'rising' && !info.rising) return false;
            if (heat && heat !== 'rising' && info.heatLevel !== heat) return false;
            return true;
        })
        .sort((a, b) => frequency(b, company) - frequency(a, company) || (b.freq.weeklyDelta || 0) - (a.freq.weeklyDelta || 0) || a.id - b.id);

    const movers = [...filtered]
        .filter(p => (p.freq.weeklyDelta || 0) > 0 || (p.freq.rankDelta || 0) > 0)
        .sort((a, b) => (b.freq.weeklyDelta || 0) - (a.freq.weeklyDelta || 0) || (b.freq.rankDelta || 0) - (a.freq.rankDelta || 0) || b.freq.value - a.freq.value)
        .slice(0, 8);

    const moverCards = movers.length
        ? movers.map(p => {
            const delta = p.freq.weeklyDelta || 0;
            const rDelta = p.freq.rankDelta || 0;
            const info = computeHeat(p.freq, snapshot?.capturedAt);
            return `<button class="mover-card" data-open="${p.id}">
                <div class="mover-top">
                    <span class="mover-id">#${escapeHtml(p.displayId || String(p.id))}</span>
                    <span class="delta-badge">${delta > 0 ? `${info.rising ? '📈' : '▲'} 本周新增 +${delta} 次` : ''}${rDelta > 0 ? ` · 排名↑${rDelta}` : ''}</span>
                </div>
                <div class="mover-title">${escapeHtml(p.title)}</div>
                <div class="mover-meta">${info.heatEmoji} ${info.heatLabel} · 总计 ${frequency(p, company)} 次</div>
            </button>`;
        }).join('')
        : '<div class="empty">当前筛选下本周暂无新增上升题目，点击上方按钮可拉取最新数据。</div>';

    const rowsHtml = filtered.map(p => {
        const info = computeHeat(p.freq, snapshot?.capturedAt);
        const delta = p.freq.weeklyDelta || 0;
        const badges = collectionLabels(p).map(l => `<span class="badge ${l === 'Hot 100' ? 'badge-hot100' : 'badge-ct100'}">${escapeHtml(l)}</span>`).join('');
        return `<tr>
            <td class="col-id">${escapeHtml(p.displayId || String(p.id))}</td>
            <td class="col-title"><a href="#" data-open="${p.id}">${escapeHtml(p.title)}</a>${p.codetopAlias ? `<span class="alias">${escapeHtml(p.codetopAlias)}</span>` : ''}</td>
            <td>${badges}</td>
            <td><span class="heat heat-${info.heatLevel}">${info.heatEmoji} ${info.heatLabel}</span>${info.rising ? `<span class="badge-rising">📈 本周飙升 +${delta} 次</span>` : delta > 0 ? `<span class="badge-rising">▲ 本周 +${delta} 次</span>` : ''}</td>
            <td class="num">${frequency(p, company)} 次</td>
            <td class="num ${delta > 0 ? 'up' : delta < 0 ? 'down' : 'muted'}">${delta > 0 ? '+' + delta + ' 次' : delta + ' 次'}</td>
            <td class="muted">${escapeHtml(p.freq.lastAsked || '-')}</td>
        </tr>`;
    }).join('');

    return `<!doctype html>
<html lang="zh-CN">
<head>
<meta charset="utf-8">
<style>
  body { font-family: var(--vscode-font-family); color: var(--vscode-foreground); background: var(--vscode-editor-background); margin: 0; padding: 18px 22px; }
  header { display: flex; flex-wrap: wrap; justify-content: space-between; align-items: center; gap: 12px; border-bottom: 1px solid var(--vscode-panel-border); padding-bottom: 12px; margin-bottom: 16px; }
  h1 { margin: 0; font-size: 18px; }
  .sub { font-size: 12px; color: var(--vscode-descriptionForeground); margin-top: 4px; }
  .actions { display: flex; gap: 8px; flex-wrap: wrap; }
  button { background: var(--vscode-button-background); color: var(--vscode-button-foreground); border: none; border-radius: 4px; padding: 6px 12px; cursor: pointer; font-size: 12px; }
  button.secondary { background: var(--vscode-button-secondaryBackground); color: var(--vscode-button-secondaryForeground); }
  button:hover { opacity: 0.92; }
  .filters { display: flex; flex-wrap: wrap; gap: 10px; align-items: center; margin-bottom: 14px; }
  select { background: var(--vscode-dropdown-background); color: var(--vscode-dropdown-foreground); border: 1px solid var(--vscode-dropdown-border); border-radius: 4px; padding: 4px 8px; }
  h2 { font-size: 14px; margin: 14px 0 8px; }
  .movers { display: grid; grid-template-columns: repeat(auto-fill, minmax(185px, 1fr)); gap: 10px; margin-bottom: 16px; }
  .mover-card { text-align: left; background: var(--vscode-sideBar-background); color: var(--vscode-foreground); border: 1px solid var(--vscode-panel-border); border-radius: 6px; padding: 10px 12px; cursor: pointer; }
  .mover-card:hover { border-color: var(--vscode-focusBorder); }
  .mover-top { display: flex; justify-content: space-between; align-items: center; font-size: 12px; margin-bottom: 4px; }
  .mover-id { color: var(--vscode-descriptionForeground); }
  .delta-badge { color: #16a34a; font-weight: 600; }
  .mover-title { font-size: 13px; font-weight: 600; margin-bottom: 4px; }
  .mover-meta { font-size: 11px; color: var(--vscode-descriptionForeground); }
  .table-wrap { overflow-x: auto; border: 1px solid var(--vscode-panel-border); border-radius: 6px; }
  table { width: 100%; border-collapse: collapse; font-size: 12px; }
  th, td { padding: 7px 10px; border-bottom: 1px solid var(--vscode-panel-border); text-align: left; white-space: nowrap; }
  th { background: var(--vscode-sideBar-background); font-weight: 600; }
  tr:hover td { background: var(--vscode-list-hoverBackground); }
  a { color: var(--vscode-textLink-foreground); text-decoration: none; font-weight: 500; }
  a:hover { text-decoration: underline; }
  .alias { display: block; font-size: 11px; color: var(--vscode-descriptionForeground); }
  .badge { display: inline-block; font-size: 11px; padding: 1px 6px; border-radius: 999px; margin-right: 4px; border: 1px solid var(--vscode-panel-border); }
  .badge-hot100 { color: #d97706; border-color: rgba(217,119,6,.45); background: rgba(217,119,6,.1); }
  .badge-ct100 { color: #2563eb; border-color: rgba(37,99,235,.45); background: rgba(37,99,235,.1); }
  .heat { font-size: 11px; padding: 1px 6px; border-radius: 999px; font-weight: 600; }
  .heat-blazing { color: #dc2626; background: rgba(220,38,38,.12); }
  .heat-hot { color: #ea580c; background: rgba(234,88,12,.12); }
  .heat-warm { color: #0284c7; background: rgba(2,132,199,.12); }
  .heat-cool { color: var(--vscode-descriptionForeground); background: rgba(128,128,128,.12); }
  .badge-rising { margin-left: 4px; font-size: 11px; color: #16a34a; font-weight: 600; }
  .num { text-align: right; font-variant-numeric: tabular-nums; }
  .up { color: #16a34a; font-weight: 600; }
  .down { color: #dc2626; }
  .muted { color: var(--vscode-descriptionForeground); }
  .empty { color: var(--vscode-descriptionForeground); font-size: 12px; padding: 10px 0; }
  details.rules-box { margin: 0 0 14px; border: 1px solid var(--vscode-panel-border); border-radius: 6px; padding: 8px 12px; background: var(--vscode-sideBar-background); }
  details.rules-box summary { cursor: pointer; font-weight: 600; font-size: 12px; }
  .rules-table td { white-space: normal; line-height: 1.5; }
  .rules-note { margin: 8px 0 2px; font-size: 11.5px; line-height: 1.6; color: var(--vscode-descriptionForeground); }
</style>
</head>
<body>
  <header>
    <div>
      <h1>📊 每周 CodeTop 题目频次（${escapeHtml(weekKey)}）</h1>
      <div class="sub">更新于 ${escapeHtml(updatedStr)} · 数据来源：${escapeHtml(sourceLabel)} · 共展示 ${filtered.length} 题</div>
    </div>
    <div class="actions">
      <button id="btn-snapshot">刷新每周快照</button>
      <button id="btn-live" class="secondary">直连 CodeTop 实时更新</button>
    </div>
  </header>

  <div class="filters">
    <select id="f-collection">
      <option value="">全部题库</option>
      <option value="hot100" ${collection === 'hot100' ? 'selected' : ''}>LeetCode Hot 100</option>
      <option value="codetop100" ${collection === 'codetop100' ? 'selected' : ''}>CodeTop 100</option>
      <option value="both" ${collection === 'both' ? 'selected' : ''}>双榜重合</option>
    </select>
    <select id="f-heat">
      <option value="">全部热度</option>
      <option value="blazing" ${heat === 'blazing' ? 'selected' : ''}>${HEAT_EMOJIS.blazing} ${HEAT_LABELS.blazing}</option>
      <option value="hot" ${heat === 'hot' ? 'selected' : ''}>${HEAT_EMOJIS.hot} ${HEAT_LABELS.hot}</option>
      <option value="rising" ${heat === 'rising' ? 'selected' : ''}>📈 本周飙升</option>
      <option value="warm" ${heat === 'warm' ? 'selected' : ''}>${HEAT_EMOJIS.warm} ${HEAT_LABELS.warm}</option>
      <option value="cool" ${heat === 'cool' ? 'selected' : ''}>${HEAT_EMOJIS.cool} ${HEAT_LABELS.cool}</option>
    </select>
    <select id="f-company">
      <option value="">全部公司</option>
      ${companies.map(c => `<option value="${escapeHtml(c)}" ${company === c ? 'selected' : ''}>${escapeHtml(c)}</option>`).join('')}
    </select>
  </div>

  <details class="rules-box" open>
    <summary>热度标签与题单判定标准（点击展开 / 收起）</summary>
    <div class="table-wrap" style="margin-top:8px">
      <table class="rules-table">
        <thead><tr><th>标签</th><th>判定标准</th><th>含义</th></tr></thead>
        <tbody>${HEAT_RULE_SPECS.map(r => `<tr>
          <td><span class="${r.key === 'rising' ? 'badge-rising' : `heat heat-${r.key}`}">${r.emoji} ${escapeHtml(r.label)}</span></td>
          <td>${escapeHtml(r.rule)}</td>
          <td class="muted">${escapeHtml(r.meaning)}</td>
        </tr>`).join('')}</tbody>
      </table>
    </div>
    <p class="rules-note">说明：① 基础热度四档（必刷爆热 / 近期高频 / 常考 / 低频）按全局考察次数与 45 天活跃度互斥判定；「📈 本周飙升」为叠加趋势标。② 题单标签分为 Hot 100（力扣热题 100）与 CodeTop 100（CodeTop 频次前 100，重合 67 题同时标双榜）。③ 切换公司筛选时，考察次数显示该公司次数，热度档位仍基于全局频次。④ 插件默认每 7 天自动检查 GitHub 每周快照，也支持点击上方按钮手动或实时更新。</p>
  </details>

  <h2>📈 本周飙升 / 上升题目</h2>
  <div class="movers">${moverCards}</div>

  <h2>题库频次与热度明细</h2>
  <div class="table-wrap">
    <table>
      <thead>
        <tr>
          <th>题号</th>
          <th>题目</th>
          <th>题单标签</th>
          <th>热度标签</th>
          <th class="num">${company ? escapeHtml(company) : '总'}考察次数</th>
          <th class="num">本周新增考察</th>
          <th>最近考察</th>
        </tr>
      </thead>
      <tbody>${rowsHtml || '<tr><td colspan="7" class="empty">没有匹配的题目</td></tr>'}</tbody>
    </table>
  </div>

  <script>
    const vscode = acquireVsCodeApi();
    document.getElementById('btn-snapshot').onclick = () => vscode.postMessage({ type: 'refreshSnapshot' });
    document.getElementById('btn-live').onclick = () => vscode.postMessage({ type: 'refreshLive' });
    for (const id of ['f-collection', 'f-heat', 'f-company']) {
      document.getElementById(id).onchange = () => vscode.postMessage({
        type: 'filter',
        collection: document.getElementById('f-collection').value,
        heat: document.getElementById('f-heat').value,
        company: document.getElementById('f-company').value
      });
    }
    document.addEventListener('click', (e) => {
      const target = e.target.closest('[data-open]');
      if (!target) return;
      e.preventDefault();
      vscode.postMessage({ type: 'open', id: target.getAttribute('data-open') });
    });
  </script>
</body>
</html>`;
}
