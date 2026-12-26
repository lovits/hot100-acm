import { test } from 'node:test';
import * as assert from 'node:assert';
import { ALL_PROBLEMS_LIST, HOT_100_LIST, CODETOP_100_EXTRA_LIST, canonicalIdFromAny } from '../data/hot100Data';
import { catalog, defaultFilters, matches, resolveCatalogProblem, collectionLabels } from '../enhanced/catalog';
import { computeHeat, isSnapshotStale, mergeSnapshotIntoCatalog, CodetopSnapshot, ProblemFrequency } from '../enhanced/frequency';

test('题库合并：Hot 100 + CodeTop 100 补充题去重后共 133 题', () => {
    assert.strictEqual(HOT_100_LIST.length, 100);
    assert.strictEqual(CODETOP_100_EXTRA_LIST.length, 33);
    assert.strictEqual(ALL_PROBLEMS_LIST.length, 133);
    assert.strictEqual(catalog.length, 133);
    const ids = new Set(catalog.map(p => p.id));
    assert.strictEqual(ids.size, 133);
    const hotCount = catalog.filter(p => p.collections.includes('hot100')).length;
    const ctCount = catalog.filter(p => p.collections.includes('codetop100')).length;
    const bothCount = catalog.filter(p => p.collections.includes('hot100') && p.collections.includes('codetop100')).length;
    assert.strictEqual(hotCount, 100);
    assert.strictEqual(ctCount, 100);
    assert.strictEqual(bothCount, 67);
});

test('非纯数字题号别名映射与检索', () => {
    assert.strictEqual(canonicalIdFromAny('补充题4'), '912');
    assert.strictEqual(canonicalIdFromAny('剑指 Offer 22'), '100294');
    assert.strictEqual(canonicalIdFromAny('LCR 140'), '100294');
    const q912 = resolveCatalogProblem('补充题4');
    assert.ok(q912 && q912.id === 912);
    const q140 = resolveCatalogProblem('LCR 140');
    assert.ok(q140 && q140.id === 100294 && q140.displayId === 'LCR 140');
    assert.ok(matches(q912!, { ...defaultFilters, search: '手撕快速排序' }));
    assert.ok(matches(q140!, { ...defaultFilters, search: '剑指 Offer 22' }));
});

test('题单筛选与标签展示', () => {
    const q1 = resolveCatalogProblem('1')!;
    const q912 = resolveCatalogProblem('912')!;
    assert.deepStrictEqual(collectionLabels(q912), ['CodeTop 100']);
    assert.ok(collectionLabels(q1).includes('Hot 100'));
    assert.strictEqual(matches(q912, { ...defaultFilters, collection: 'hot100' }), false);
    assert.strictEqual(matches(q912, { ...defaultFilters, collection: 'codetop100' }), true);
    assert.strictEqual(matches(q912, { ...defaultFilters, collection: 'both' }), false);
});

test('热度标签计算与周快照过期判断', () => {
    const now = '2026-12-26T12:00:00Z';
    assert.strictEqual(computeHeat({ value: 500, rank: 5, weeklyDelta: 4, lastAsked: '2026-12-20' }, now).heatLevel, 'blazing');
    assert.strictEqual(computeHeat({ value: 500, rank: 5, weeklyDelta: 4, lastAsked: '2026-12-20' }, now).rising, true);
    assert.strictEqual(computeHeat({ value: 90, rank: 80, weeklyDelta: 1, lastAsked: '2026-12-10' }, now).heatLevel, 'hot');
    assert.strictEqual(computeHeat({ value: 60, rank: 150, weeklyDelta: 0, lastAsked: '2025-01-01' }, now).heatLevel, 'warm');
    assert.strictEqual(computeHeat({ value: 12, rank: 400, weeklyDelta: 0, lastAsked: '2024-01-01' }, now).heatLevel, 'cool');

    assert.strictEqual(isSnapshotStale('2026-12-25T00:00:00Z', 7, Date.parse(now)), false);
    assert.strictEqual(isSnapshotStale('2026-12-15T00:00:00Z', 7, Date.parse(now)), true);
    assert.strictEqual(isSnapshotStale(undefined, 7, Date.parse(now)), true);
});

test('mergeSnapshotIntoCatalog 合并增量与热度', () => {
    const mock: Array<{ id: number; collections: Array<'hot100' | 'codetop100'>; freq: ProblemFrequency }> = [{
        id: 1,
        collections: ['hot100'],
        freq: { value: 100, updatedAt: '2026-11-16T00:00:00Z', companies: [{ name: '字节跳动', value: 50 }] }
    }];
    const snap: CodetopSnapshot = {
        schemaVersion: 1,
        weekKey: '2026-W52',
        capturedAt: '2026-12-26T00:00:00Z',
        source: 'test',
        top100Ids: [1],
        problems: {
            '1': { value: 320, rank: 12, weeklyDelta: 5, lastAsked: '2026-12-20', updatedAt: '2026-12-26T00:00:00Z', companies: [] }
        },
        weeklyHistory: []
    };
    mergeSnapshotIntoCatalog(mock, snap, new Set(['1']));
    assert.deepStrictEqual(mock[0].collections, ['hot100', 'codetop100']);
    assert.strictEqual(mock[0].freq.value, 320);
    assert.strictEqual(mock[0].freq.heatLevel, 'blazing');
    assert.strictEqual(mock[0].freq.rising, true);
    assert.strictEqual(mock[0].freq.companies[0].name, '字节跳动');
});
