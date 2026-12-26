import * as fs from 'fs';
import * as path from 'path';
import { ALL_PROBLEMS_LIST, canonicalIdFromAny, categoryLabel } from '../data/hot100Data';
import { CollectionId, HeatLevel, ProblemFrequency, computeHeat } from './frequency';

export interface CatalogProblem {
    id: number;
    displayId?: string;
    codetopAlias?: string;
    aliases?: string[];
    collections: CollectionId[];
    title: string;
    difficulty: string;
    topic: string;
    topicTags: string[];
    url: string;
    explain?: string;
    officialHtml: string;
    officialTemplates: Record<string, string>;
    acm: { input: string; output: string; examples: Array<{input: string; output: string}>; template: Record<string, string> };
    core: unknown;
    freq: ProblemFrequency;
}

export const catalog: CatalogProblem[] = JSON.parse(fs.readFileSync(path.join(__dirname, '../../data/problems.json'), 'utf8'));
for (const p of catalog) {
    const base = ALL_PROBLEMS_LIST.find(q => q.frontendQuestionId === String(p.id));
    if (base) {
        p.topic = categoryLabel(base.category);
        if (!p.displayId && base.displayId) p.displayId = base.displayId;
        if (!p.codetopAlias && base.codetopAlias) p.codetopAlias = base.codetopAlias;
        if (!p.aliases && base.aliases) p.aliases = base.aliases;
    }
    if (!Array.isArray(p.collections) || p.collections.length === 0) {
        p.collections = ['hot100'];
    }
    const heat = computeHeat(p.freq, p.freq?.updatedAt);
    p.freq = {
        ...p.freq,
        companies: p.freq?.companies || [],
        heatLevel: p.freq?.heatLevel || heat.heatLevel,
        heatLabel: p.freq?.heatLabel || heat.heatLabel,
        rising: p.freq?.rising ?? heat.rising,
        weeklyDelta: p.freq?.weeklyDelta ?? heat.weeklyDelta
    };
}

export const catalogById = new Map(catalog.map(p => [String(p.id), p]));

export function canonicalIdOf(idOrDisplayOrSlug: string | number | undefined): string | undefined {
    if (idOrDisplayOrSlug === undefined || idOrDisplayOrSlug === null) return undefined;
    const raw = String(idOrDisplayOrSlug).trim();
    if (!raw) return undefined;
    if (catalogById.has(raw)) return raw;
    const viaData = canonicalIdFromAny(raw);
    if (viaData && catalogById.has(viaData)) return viaData;
    const byAlias = catalog.find(p => p.displayId === raw || p.aliases?.includes(raw) || p.url.split('/').filter(Boolean).at(-1) === raw);
    return byAlias ? String(byAlias.id) : undefined;
}

export function resolveCatalogProblem(idOrDisplayOrSlug: string | number | undefined): CatalogProblem | undefined {
    const id = canonicalIdOf(idOrDisplayOrSlug);
    return id ? catalogById.get(id) : undefined;
}

export function collectionLabels(p: Pick<CatalogProblem, 'collections'>): string[] {
    const cols = p.collections || ['hot100'];
    const labels: string[] = [];
    if (cols.includes('hot100')) labels.push('Hot 100');
    if (cols.includes('codetop100')) labels.push('CodeTop 100');
    return labels;
}

export type CollectionFilter = '' | 'hot100' | 'codetop100' | 'both';
export type HeatFilter = '' | HeatLevel | 'rising';
export type SortMode = 'topic' | 'frequency' | 'rising' | 'id';

export interface Filters {
    difficulty: string;
    topic: string;
    tag: string;
    company: string;
    collection: CollectionFilter;
    heat: HeatFilter;
    search: string;
    due: boolean;
    sort: SortMode;
}

export const defaultFilters: Filters = {
    difficulty: '',
    topic: '',
    tag: '',
    company: '',
    collection: '',
    heat: '',
    search: '',
    due: false,
    sort: 'topic'
};

export function frequency(p: CatalogProblem, company = ''): number {
    return company ? p.freq.companies.find(c => c.name === company)?.value ?? 0 : p.freq.value;
}

export function matchesCollection(p: CatalogProblem, collection: CollectionFilter): boolean {
    if (!collection) return true;
    const cols = p.collections || ['hot100'];
    if (collection === 'both') return cols.includes('hot100') && cols.includes('codetop100');
    return cols.includes(collection);
}

export function matchesHeat(p: CatalogProblem, heat: HeatFilter): boolean {
    if (!heat) return true;
    const info = computeHeat(p.freq, p.freq?.updatedAt);
    if (heat === 'rising') return info.rising;
    return (p.freq?.heatLevel || info.heatLevel) === heat;
}

export function matches(p: CatalogProblem, f: Filters, due = false): boolean {
    const needle = (f.search || '').toLowerCase();
    const haystack = `${p.id} ${p.displayId || ''} ${p.title} ${p.codetopAlias || ''} ${(p.aliases || []).join(' ')} ${p.url} ${p.topicTags.join(' ')}`.toLowerCase();
    return (!f.difficulty || p.difficulty === f.difficulty)
        && (!f.topic || p.topic === f.topic)
        && (!f.tag || p.topicTags.includes(f.tag))
        && (!f.company || p.freq.companies.some(c => c.name === f.company))
        && matchesCollection(p, f.collection)
        && matchesHeat(p, f.heat)
        && (!f.due || due)
        && (!needle || haystack.includes(needle));
}

export function topCompanyNames(p: CatalogProblem): string[] {
    return [...p.freq.companies].sort((a, b) => b.value - a.value).slice(0, 7).map(c => c.name);
}
