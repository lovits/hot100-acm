'use strict';

const HEAT_LABELS = { blazing: '必刷爆热', hot: '近期高频', warm: '常考', cool: '低频' };
const HEAT_EMOJIS = { blazing: '🔥', hot: '🌡️', warm: '📌', cool: '❄️' };
const HEAT_RULES = [
  { key: 'blazing', emoji: '🔥', label: '必刷爆热', rule: 'CodeTop 总考察次数 ≥ 300 次，或总频次排名前 20', meaning: '面试最高频核心母题，优先掌握' },
  { key: 'hot', emoji: '🌡️', label: '近期高频', rule: '总考察次数 ≥ 120 次；或总考察 ≥ 80 次且最近 45 天内被考过', meaning: '近阶段大厂高频出现，建议重点刷' },
  { key: 'warm', emoji: '📌', label: '常考', rule: '总考察次数 40 ～ 119 次（未达到近期高频条件）', meaning: '常见面试题，巩固专题时覆盖' },
  { key: 'cool', emoji: '❄️', label: '低频', rule: '总考察次数 < 40 次', meaning: '出现频次较低，按专题查漏补缺' },
  { key: 'rising', emoji: '📈', label: '本周飙升', rule: '相对上一周快照，本周新增考察次数 ≥ 3 次（可与其他热度叠加）', meaning: '近期热度上升明显，面试风向标' },
];

function heatRuleTooltip(meta, freq) {
  const base = HEAT_RULES.find(r => r.key === meta.heatLevel);
  const parts = [];
  if (base) parts.push(`${base.emoji} ${base.label}：${base.rule}`);
  const rankText = freq?.rank && freq.rank < 999 ? `第 ${freq.rank} 名` : '未进榜';
  parts.push(`当前数据：总计 ${freq?.value ?? 0} 次（${rankText}）${freq?.lastAsked ? `，最近考察 ${freq.lastAsked}` : ''}`);
  if (meta.weeklyDelta > 0) parts.push(`本周变化：+${meta.weeklyDelta} 次${meta.rising ? '（≥ 3 次触发「📈 本周飙升」）' : ''}`);
  return parts.join('\n');
}

function heatRulesTableHTML() {
  return `<div class="ct-rules-box">
    <div class="ct-rules-head"><strong>热度标签与题单判定标准</strong><span>依据 CodeTop 全部题库总频次、最近考察日期与每周快照差值自动计算</span></div>
    <div class="ct-table-wrap"><table class="ct-table ct-rules-table">
      <thead><tr><th>标签</th><th>判定标准</th><th>含义</th></tr></thead>
      <tbody>${HEAT_RULES.map(r => `<tr>
        <td><span class="topic-chip ${r.key === 'rising' ? 'ct-delta-tag' : `heat-chip heat-${r.key}`}">${r.emoji} ${r.label}</span></td>
        <td class="ct-wrap">${esc(r.rule)}</td>
        <td class="ct-wrap muted">${esc(r.meaning)}</td>
      </tr>`).join('')}</tbody>
    </table></div>
    <p class="ct-rules-note">补充说明：① 基础热度四档（必刷爆热 / 近期高频 / 常考 / 低频）按全局考察次数与 45 天活跃度互斥判定；「📈 本周飙升」为叠加趋势标。② 题单标签分为 <b>Hot 100</b>（力扣热题 100）与 <b>CodeTop 100</b>（CodeTop 频次前 100，重合 67 题同时显示双标签）。③ 切换「公司」筛选时，考察次数展示该公司的考察频次，热度档位仍基于全局频次。④ 系统默认每 7 天自动检查每周快照，也可手动刷新或直连 CodeTop 实时更新。</p>
  </div>`;
}

function openHeatRulesModal() {
  modal('热度标签与题单规则说明', heatRulesTableHTML());
}
let codetopSnapshot = null;
let codetopSourceType = 'bundled';
let codetopView = { collection: '', heat: '', company: '' };

function heatMeta(freq, refIso) {
  const value = Number(freq?.value || 0);
  const rank = Number(freq?.rank || 999);
  const weeklyDelta = Number(freq?.weeklyDelta || 0);
  let daysAgo = 9999;
  if (freq?.lastAsked) {
    const refMs = refIso ? Date.parse(refIso) : Date.now();
    const lastMs = Date.parse(String(freq.lastAsked).slice(0, 10) + 'T00:00:00+08:00');
    if (Number.isFinite(refMs) && Number.isFinite(lastMs)) daysAgo = Math.floor((refMs - lastMs) / 86400000);
  }
  let heatLevel = freq?.heatLevel;
  if (!heatLevel) {
    if (value >= 300 || (rank > 0 && rank <= 20)) heatLevel = 'blazing';
    else if (value >= 120 || (value >= 80 && daysAgo <= 45)) heatLevel = 'hot';
    else if (value >= 40) heatLevel = 'warm';
    else heatLevel = 'cool';
  }
  return {
    heatLevel,
    heatLabel: HEAT_LABELS[heatLevel] || '常考',
    heatEmoji: HEAT_EMOJIS[heatLevel] || '📌',
    rising: typeof freq?.rising === 'boolean' ? freq.rising : weeklyDelta >= 3,
    weeklyDelta,
  };
}

function collectionBadgesHTML(problem) {
  const cols = Array.isArray(problem?.collections) && problem.collections.length ? problem.collections : ['hot100'];
  const badges = [];
  if (cols.includes('hot100')) badges.push('<span class="topic-chip collection-chip hot100">Hot 100</span>');
  if (cols.includes('codetop100')) badges.push('<span class="topic-chip collection-chip codetop100">CodeTop 100</span>');
  return badges.join('');
}

function applyCodetopSnapshot(snapshot) {
  if (!snapshot || !snapshot.problems) return;
  codetopSnapshot = snapshot;
  const top100Set = new Set((snapshot.top100Ids || []).map(Number));
  for (const p of problems) {
    const incoming = snapshot.problems[String(p.id)];
    const tr = trainingIndex.get(p.id);
    if (incoming && tr) {
      const merged = {
        ...(tr.freq || {}),
        ...incoming,
        companies: incoming.companies?.length ? incoming.companies : (tr.freq?.companies || []),
      };
      const meta = heatMeta(merged, snapshot.capturedAt);
      tr.freq = { ...merged, ...meta };
    }
    if (top100Set.size > 0) {
      const isHot = (p.collections || []).includes('hot100');
      const next = [];
      if (isHot) next.push('hot100');
      if (top100Set.has(Number(p.id)) || !isHot) next.push('codetop100');
      p.collections = next;
    }
  }
}

async function fetchCodetopFrequency() {
  try {
    const res = await fetch('/api/codetop/frequency');
    if (res.ok) {
      const data = await res.json();
      return {
        snapshot: data.snapshot || null,
        sourceType: data.sourceType || 'bundled',
        stale: !!data.stale,
      };
    }
  } catch {}
  try {
    const res = await fetch('training/data/codetop-frequency.json');
    if (res.ok) {
      return { snapshot: await res.json(), sourceType: 'bundled', stale: false };
    }
  } catch {}
  return { snapshot: null, sourceType: 'bundled', stale: false };
}

function scheduleCodetopRefreshIfStale(codetopData) {
  if (!codetopData?.stale) return;
  fetch('/api/codetop/refresh', {
    method: 'POST',
    headers: { 'Content-Type': 'application/json', 'X-Hot100-Token': session.token },
    body: JSON.stringify({ mode: 'snapshot' }),
  }).then(r => r.ok ? r.json() : null).then(next => {
    if (next?.snapshot) {
      codetopSourceType = next.sourceType || 'cache';
      applyCodetopSnapshot(next.snapshot);
      renderList();
      if (current && !editor?.instance?.hasTextFocus?.()) renderContent();
    }
  }).catch(() => {});
}

async function loadCodetopFrequency() {
  const data = await fetchCodetopFrequency();
  codetopSourceType = data.sourceType || 'bundled';
  if (data.snapshot) applyCodetopSnapshot(data.snapshot);
  scheduleCodetopRefreshIfStale(data);
}

function renderCodetopDialog() {
  const dialog = $('#codetop-dialog');
  if (!dialog) return;
  const companies = [...new Set([...trainingIndex.values()].flatMap(p => (p.freq?.companies || []).map(c => c.name)))].sort((a, b) => a.localeCompare(b, 'zh-CN'));
  const snap = codetopSnapshot;
  const updatedStr = snap?.capturedAt
    ? new Date(Date.parse(snap.capturedAt) + 8 * 3600000).toISOString().replace('T', ' ').slice(0, 16) + ' (北京时间)'
    : '暂无快照';
  const sourceLabel = codetopSourceType === 'cache' ? '本地缓存' : '随包快照';
  const { collection, heat, company } = codetopView;

  const freqOf = (p) => {
    const f = trainingIndex.get(p.id)?.freq;
    return company ? (f?.companies?.find(c => c.name === company)?.value || 0) : (f?.value || 0);
  };

  const rows = problems.filter(p => {
    const cols = p.collections || ['hot100'];
    if (collection === 'hot100' && !cols.includes('hot100')) return false;
    if (collection === 'codetop100' && !cols.includes('codetop100')) return false;
    if (collection === 'both' && !(cols.includes('hot100') && cols.includes('codetop100'))) return false;
    const f = trainingIndex.get(p.id)?.freq;
    if (company && !(f?.companies || []).some(c => c.name === company)) return false;
    const meta = heatMeta(f, snap?.capturedAt);
    if (heat === 'rising' && !meta.rising) return false;
    if (heat && heat !== 'rising' && meta.heatLevel !== heat) return false;
    return true;
  }).sort((a, b) => freqOf(b) - freqOf(a) || (trainingIndex.get(b.id)?.freq?.weeklyDelta || 0) - (trainingIndex.get(a.id)?.freq?.weeklyDelta || 0) || a.id - b.id);

  const movers = rows
    .filter(p => {
      const f = trainingIndex.get(p.id)?.freq;
      return (f?.weeklyDelta || 0) > 0 || (f?.rankDelta || 0) > 0;
    })
    .sort((a, b) => {
      const fa = trainingIndex.get(a.id)?.freq, fb = trainingIndex.get(b.id)?.freq;
      return (fb?.weeklyDelta || 0) - (fa?.weeklyDelta || 0) || (fb?.rankDelta || 0) - (fa?.rankDelta || 0) || freqOf(b) - freqOf(a);
    })
    .slice(0, 8);

  dialog.innerHTML = `<div class="ct-shell">
    <header class="sp-head">
      <div class="sp-heading">${icon('chart')}<strong>每周 CodeTop 频次（${esc(snap?.weekKey || '-')}）</strong><span>${esc(sourceLabel)} · ${esc(updatedStr)}</span></div>
      <div class="sp-actions">
        <button type="button" class="button" data-ct-refresh="snapshot">刷新每周快照</button>
        <button type="button" class="button" data-ct-refresh="live">实时拉取</button>
        <button type="button" class="icon-btn" data-ct-action="close" aria-label="关闭">${icon('close')}</button>
      </div>
    </header>
    <div class="ct-filters">
      <select id="ct-collection" aria-label="按题单筛选">
        <option value="">全部题库</option>
        <option value="hot100" ${collection === 'hot100' ? 'selected' : ''}>LeetCode Hot 100</option>
        <option value="codetop100" ${collection === 'codetop100' ? 'selected' : ''}>CodeTop 100</option>
        <option value="both" ${collection === 'both' ? 'selected' : ''}>双榜重合</option>
      </select>
      <select id="ct-heat" aria-label="按热度筛选">
        <option value="">全部热度</option>
        <option value="blazing" ${heat === 'blazing' ? 'selected' : ''}>🔥 必刷爆热</option>
        <option value="hot" ${heat === 'hot' ? 'selected' : ''}>🌡️ 近期高频</option>
        <option value="rising" ${heat === 'rising' ? 'selected' : ''}>📈 本周飙升</option>
        <option value="warm" ${heat === 'warm' ? 'selected' : ''}>📌 常考</option>
        <option value="cool" ${heat === 'cool' ? 'selected' : ''}>❄️ 低频</option>
      </select>
      <select id="ct-company" aria-label="按公司筛选">
        <option value="">全部公司</option>
        ${companies.map(c => `<option value="${esc(c)}" ${company === c ? 'selected' : ''}>${esc(c)}</option>`).join('')}
      </select>
      <span class="ct-count muted">共 ${rows.length} 题</span>
    </div>
    <div class="ct-body">
      <details class="ct-rules-details" open>
        <summary>热度标签与题单判定标准（点击展开 / 收起）</summary>
        ${heatRulesTableHTML()}
      </details>
      <h3>📈 本周飙升 / 上升题目</h3>
      <div class="ct-movers">${movers.length ? movers.map(p => {
        const f = trainingIndex.get(p.id)?.freq, meta = heatMeta(f, snap?.capturedAt);
        const delta = f?.weeklyDelta || 0, rDelta = f?.rankDelta || 0;
        return `<button type="button" class="ct-mover" data-ct-open="${p.id}">
          <div class="ct-mover-top"><span>#${esc(p.displayId || p.id)}</span><b>${delta > 0 ? (meta.rising ? '📈 本周新增 +' : '▲ 本周新增 +') + delta + ' 次' : ''}${rDelta > 0 ? ' · 排名↑' + rDelta : ''}</b></div>
          <div class="ct-mover-title">${esc(p.title)}</div>
          <div class="ct-mover-sub">${meta.heatEmoji} ${meta.heatLabel} · 总计 ${freqOf(p)} 次</div>
        </button>`;
      }).join('') : '<p class="muted">当前筛选下本周暂无新增上升题目，可点击右上角刷新。</p>'}</div>
      <div class="ct-table-wrap"><table class="ct-table">
        <thead><tr><th>题号</th><th>题目</th><th>题单标签</th><th>热度标签</th><th class="num">${company ? esc(company) : '总'}考察次数</th><th class="num">本周新增考察</th><th>最近考察</th></tr></thead>
        <tbody>${rows.map(p => {
          const f = trainingIndex.get(p.id)?.freq, meta = heatMeta(f, snap?.capturedAt);
          const delta = f?.weeklyDelta || 0;
          return `<tr>
            <td>${esc(p.displayId || p.id)}</td>
            <td><button type="button" class="text-btn ct-link" data-ct-open="${p.id}">${esc(p.title)}</button>${p.codetopAlias ? `<small class="ct-alias">${esc(p.codetopAlias)}</small>` : ''}</td>
            <td>${collectionBadgesHTML(p)}</td>
            <td><span class="topic-chip heat-chip heat-${meta.heatLevel}" title="${esc(heatRuleTooltip(meta, f))}">${meta.heatEmoji} ${meta.heatLabel}</span>${meta.rising ? `<span class="ct-rising">📈 本周飙升 +${delta} 次</span>` : delta > 0 ? `<span class="ct-rising">▲ 本周 +${delta} 次</span>` : ''}</td>
            <td class="num">${freqOf(p)} 次</td>
            <td class="num ${delta > 0 ? 'ct-up' : delta < 0 ? 'ct-down' : 'muted'}">${delta > 0 ? '+' + delta + ' 次' : delta + ' 次'}</td>
            <td class="muted">${esc(f?.lastAsked || '-')}</td>
          </tr>`;
        }).join('')}</tbody>
      </table></div>
    </div>
  </div>`;

  for (const [sel, key] of [['#ct-collection', 'collection'], ['#ct-heat', 'heat'], ['#ct-company', 'company']]) {
    $(sel).onchange = e => { codetopView[key] = e.target.value; renderCodetopDialog(); };
  }
}

async function refreshCodetopDesktop(mode) {
  notify(mode === 'live' ? '正在直连 CodeTop 拉取最新频次…' : '正在拉取每周 CodeTop 频次快照…');
  try {
    const res = await fetch('/api/codetop/refresh', {
      method: 'POST',
      headers: { 'Content-Type': 'application/json', 'X-Hot100-Token': session.token },
      body: JSON.stringify({ mode }),
    });
    const data = await res.json();
    if (!res.ok) throw new Error(data.error || '更新失败');
    codetopSourceType = data.sourceType || 'cache';
    applyCodetopSnapshot(data.snapshot);
    renderList();
    if (current) renderContent();
    renderCodetopDialog();
    notify(`CodeTop 频次已更新（${data.snapshot?.weekKey || ''}）`);
  } catch (err) {
    notify('更新失败：' + err.message);
  }
}

function installCodetopUI() {
  const nav = $('#nav-codetop');
  const dialog = $('#codetop-dialog');
  if (!nav || !dialog) return;
  nav.onclick = () => { renderCodetopDialog(); if (!dialog.open) dialog.showModal(); };
  dialog.addEventListener('click', e => {
    const closeBtn = e.target.closest('[data-ct-action="close"]');
    if (closeBtn) { dialog.close(); return; }
    const refreshBtn = e.target.closest('[data-ct-refresh]');
    if (refreshBtn) { refreshCodetopDesktop(refreshBtn.dataset.ctRefresh); return; }
    const openBtn = e.target.closest('[data-ct-open]');
    if (openBtn) { dialog.close(); go(Number(openBtn.dataset.ctOpen)); }
  });
}
