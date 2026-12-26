export type HeatLevel = 'blazing' | 'hot' | 'warm' | 'cool';
export type CollectionId = 'hot100' | 'codetop100';

export interface ProblemCompanyFreq {
    name: string;
    value: number;
    lastAsked?: string;
}

export interface ProblemFrequency {
    rank?: number;
    prevRank?: number;
    rankDelta?: number;
    value: number;
    prevValue?: number;
    weeklyDelta?: number;
    lastAsked?: string;
    updatedAt: string;
    heatLevel?: HeatLevel;
    heatLabel?: string;
    rising?: boolean;
    companies: ProblemCompanyFreq[];
}

export interface WeeklyMover {
    id: number;
    weeklyDelta: number;
    rankDelta: number;
    value: number;
    rank: number;
    heatLevel: HeatLevel;
}

export interface WeeklyHistoryEntry {
    weekKey: string;
    capturedAt: string;
    topMovers: WeeklyMover[];
    enteredTop100: number[];
    droppedTop100: number[];
}

export interface CodetopSnapshot {
    schemaVersion: number;
    weekKey: string;
    capturedAt: string;
    previousCapturedAt?: string;
    source: string;
    companiesSource?: string;
    globalCount?: number;
    companyCount?: number;
    trackedCount?: number;
    top100Ids: number[];
    problems: Record<string, ProblemFrequency>;
    weeklyHistory: WeeklyHistoryEntry[];
}

export const HEAT_LABELS: Record<HeatLevel, string> = {
    blazing: '必刷爆热',
    hot: '近期高频',
    warm: '常考',
    cool: '低频'
};

export const HEAT_EMOJIS: Record<HeatLevel, string> = {
    blazing: '🔥',
    hot: '🌡️',
    warm: '📌',
    cool: '❄️'
};

export interface HeatRuleSpec {
    key: HeatLevel | 'rising';
    emoji: string;
    label: string;
    rule: string;
    meaning: string;
}

export const HEAT_RULE_SPECS: HeatRuleSpec[] = [
    { key: 'blazing', emoji: '🔥', label: '必刷爆热', rule: 'CodeTop 总考察次数 ≥ 300 次，或总频次排名前 20', meaning: '面试最高频核心母题，优先掌握' },
    { key: 'hot', emoji: '🌡️', label: '近期高频', rule: '总考察次数 ≥ 120 次；或总考察 ≥ 80 次且最近 45 天内被考过', meaning: '近阶段大厂高频出现，建议重点刷' },
    { key: 'warm', emoji: '📌', label: '常考', rule: '总考察次数 40 ～ 119 次（未达到近期高频条件）', meaning: '常见面试题，巩固专题时覆盖' },
    { key: 'cool', emoji: '❄️', label: '低频', rule: '总考察次数 < 40 次', meaning: '出现频次较低，按专题查漏补缺' },
    { key: 'rising', emoji: '📈', label: '本周飙升', rule: '相对上一周快照，本周新增考察次数 ≥ 3 次（可与其他热度叠加）', meaning: '近期热度上升明显，面试风向标' }
];

export function heatRuleTooltip(info: HeatInfo, freq?: Partial<ProblemFrequency>): string {
    const spec = HEAT_RULE_SPECS.find(r => r.key === info.heatLevel);
    const lines: string[] = [];
    if (spec) {
        lines.push(`${spec.emoji} ${spec.label}：${spec.rule}`);
    }
    const rankText = freq?.rank && freq.rank < 999 ? `第 ${freq.rank} 名` : '未进榜';
    lines.push(`当前数据：总计 ${freq?.value ?? 0} 次（${rankText}）${freq?.lastAsked ? `，最近考察 ${freq.lastAsked}` : ''}`);
    if (info.weeklyDelta > 0) {
        lines.push(`本周变化：+${info.weeklyDelta} 次${info.rising ? '（≥ 3 次触发「📈 本周飙升」）' : ''}`);
    }
    return lines.join('\n');
}

export interface HeatInfo {
    heatLevel: HeatLevel;
    heatLabel: string;
    heatEmoji: string;
    rising: boolean;
    weeklyDelta: number;
}

export function computeHeat(freq: Partial<ProblemFrequency> | undefined, nowIso?: string): HeatInfo {
    const value = Number(freq?.value ?? 0);
    const rank = Number(freq?.rank ?? 999);
    const weeklyDelta = Number(freq?.weeklyDelta ?? 0);
    const lastAsked = freq?.lastAsked || '';

    let daysAgo = 9999;
    if (lastAsked) {
        const refMs = nowIso ? Date.parse(nowIso) : Date.now();
        const lastMs = Date.parse(lastAsked.slice(0, 10) + 'T00:00:00+08:00');
        if (Number.isFinite(refMs) && Number.isFinite(lastMs)) {
            daysAgo = Math.floor((refMs - lastMs) / 86_400_000);
        }
    }

    let heatLevel: HeatLevel;
    if (value >= 300 || (rank > 0 && rank <= 20)) {
        heatLevel = 'blazing';
    } else if (value >= 120 || (value >= 80 && daysAgo <= 45)) {
        heatLevel = 'hot';
    } else if (value >= 40) {
        heatLevel = 'warm';
    } else {
        heatLevel = 'cool';
    }

    return {
        heatLevel,
        heatLabel: HEAT_LABELS[heatLevel],
        heatEmoji: HEAT_EMOJIS[heatLevel],
        rising: weeklyDelta >= 3,
        weeklyDelta
    };
}

export function isSnapshotStale(capturedAt: string | undefined, intervalDays = 7, nowMs = Date.now()): boolean {
    if (!capturedAt) return true;
    const ts = Date.parse(capturedAt);
    if (!Number.isFinite(ts)) return true;
    const days = Math.max(1, intervalDays);
    return nowMs - ts >= days * 86_400_000;
}

export function mergeSnapshotIntoCatalog<T extends { id: number; collections: CollectionId[]; freq: ProblemFrequency }>(
    catalog: T[],
    snapshot: CodetopSnapshot,
    hot100Ids?: Set<string>
): void {
    const top100Set = new Set((snapshot.top100Ids || []).map(String));
    for (const p of catalog) {
        const key = String(p.id);
        const incoming = snapshot.problems?.[key];
        if (incoming) {
            const heat = computeHeat(incoming, snapshot.capturedAt);
            p.freq = {
                ...p.freq,
                ...incoming,
                companies: incoming.companies?.length ? incoming.companies : (p.freq.companies || []),
                heatLevel: heat.heatLevel,
                heatLabel: heat.heatLabel,
                rising: heat.rising,
                weeklyDelta: heat.weeklyDelta,
                updatedAt: incoming.updatedAt || snapshot.capturedAt
            };
        }
        if (top100Set.size > 0) {
            const cols: CollectionId[] = [];
            const isHot = hot100Ids ? hot100Ids.has(key) : p.collections.includes('hot100');
            if (isHot) cols.push('hot100');
            if (top100Set.has(key) || !isHot) cols.push('codetop100');
            p.collections = cols;
        }
    }
}

export function weekKeyOf(date: Date = new Date()): string {
    const cn = new Date(date.getTime() + 8 * 3_600_000);
    const utc = new Date(Date.UTC(cn.getUTCFullYear(), cn.getUTCMonth(), cn.getUTCDate()));
    const dayNum = utc.getUTCDay() || 7;
    utc.setUTCDate(utc.getUTCDate() + 4 - dayNum);
    const yearStart = new Date(Date.UTC(utc.getUTCFullYear(), 0, 1));
    const week = Math.ceil(((utc.getTime() - yearStart.getTime()) / 86_400_000 + 1) / 7);
    return `${utc.getUTCFullYear()}-W${String(week).padStart(2, '0')}`;
}
