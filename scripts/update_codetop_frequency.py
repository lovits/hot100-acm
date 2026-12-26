#!/usr/bin/env python3
"""Fetch CodeTop frequencies, compute weekly deltas & heat tags, and emit snapshots."""
from __future__ import annotations

import argparse
import datetime as dt
import json
import sys
import urllib.parse
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
TZ_CN = dt.timezone(dt.timedelta(hours=8))

SPECIAL_ID_MAP = {
    "补充题4": 912,
    "剑指 Offer 22": 100294,
}
HOT100_IDS = {
    1, 49, 128, 283, 11, 15, 42, 3, 438, 560, 239, 76,
    53, 56, 189, 238, 41, 73, 54, 48, 240, 160, 206, 234,
    141, 142, 21, 2, 19, 24, 25, 138, 148, 23, 146, 94,
    104, 226, 101, 543, 102, 108, 98, 230, 199, 114, 105,
    437, 236, 124, 200, 994, 207, 208, 46, 78, 17, 39, 22,
    79, 131, 51, 35, 74, 34, 33, 153, 4, 20, 155, 394,
    739, 84, 215, 347, 295, 121, 55, 45, 763, 70, 118, 198,
    279, 322, 139, 300, 152, 416, 32, 62, 64, 5, 1143, 72,
    136, 169, 75, 31, 287,
}

HEAT_LABELS = {
    "blazing": "必刷爆热",
    "hot": "近期高频",
    "warm": "常考",
    "cool": "低频",
}


def canonical_id_from_codetop(frontend_id: str) -> int | None:
    raw = str(frontend_id or "").strip()
    if raw in SPECIAL_ID_MAP:
        return SPECIAL_ID_MAP[raw]
    if raw.isdigit():
        return int(raw)
    return None


def compute_heat(value: int, rank: int, last_asked: str, weekly_delta: int, captured_iso: str) -> dict:
    days_ago = 9999
    if last_asked:
        try:
            last_date = dt.date.fromisoformat(last_asked[:10])
            cap_date = dt.datetime.fromisoformat(captured_iso.replace("Z", "+00:00")).astimezone(TZ_CN).date()
            days_ago = (cap_date - last_date).days
        except ValueError:
            days_ago = 9999

    if value >= 300 or (0 < rank <= 20):
        level = "blazing"
    elif value >= 120 or (value >= 80 and days_ago <= 45):
        level = "hot"
    elif value >= 40:
        level = "warm"
    else:
        level = "cool"

    return {
        "heatLevel": level,
        "heatLabel": HEAT_LABELS[level],
        "rising": weekly_delta >= 3,
    }


def iso_date_cn(raw: str) -> str:
    if not raw:
        return ""
    try:
        parsed = dt.datetime.fromisoformat(raw.replace("Z", "+00:00"))
        return parsed.astimezone(TZ_CN).strftime("%Y-%m-%d")
    except ValueError:
        return str(raw)[:10]


def fetch_json(url: str, timeout: int = 15) -> dict:
    req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0 Hot100ACM/1.0"})
    with urllib.request.urlopen(req, timeout=timeout) as resp:
        return json.loads(resp.read().decode("utf-8"))


def fetch_codetop_data(tracked_ids: set[int], max_global_pages: int = 25, max_companies: int = 22) -> tuple[dict, int, list[int], list[dict]]:
    global_items: dict[int, dict] = {}
    top100_ids: list[int] = []
    global_count = 0

    for page in range(1, max_global_pages + 1):
        data = fetch_json(f"https://codetop.cc/api/questions/?page={page}&ordering=-frequency")
        if page == 1:
            global_count = int(data.get("count") or 0)
        rows = data.get("list") or []
        if not rows:
            break
        for offset, item in enumerate(rows, start=1):
            rank = (page - 1) * 20 + offset
            lc = item.get("leetcode") or {}
            cid = canonical_id_from_codetop(lc.get("frontend_question_id"))
            if rank <= 100 and cid is not None and cid not in top100_ids:
                top100_ids.append(cid)
            if cid is not None and cid in tracked_ids and cid not in global_items:
                global_items[cid] = {
                    "rank": rank,
                    "value": int(item.get("value") or 0),
                    "lastAsked": iso_date_cn(item.get("time") or ""),
                    "companies": [],
                }
        # Stop early once top100 collected and all tracked problems found (or beyond page 15)
        if page >= 5 and tracked_ids.issubset(global_items.keys()):
            break

    companies: list[dict] = []
    try:
        comp_resp = fetch_json("https://codetop.cc/api/companies/")
        comp_list = comp_resp if isinstance(comp_resp, list) else (comp_resp.get("list") or comp_resp.get("results") or [])
        companies = [c for c in comp_list if c.get("id") and c.get("name")][:max_companies]
    except Exception as exc:
        print(f"Warning: failed to fetch companies list: {exc}", file=sys.stderr)

    for comp in companies:
        comp_id = comp["id"]
        comp_name = str(comp["name"]).strip()
        try:
            for page in range(1, 4):
                url = f"https://codetop.cc/api/questions/?company={urllib.parse.quote(str(comp_id))}&page={page}&ordering=-frequency"
                data = fetch_json(url, timeout=10)
                rows = data.get("list") or []
                if not rows:
                    break
                for item in rows:
                    lc = item.get("leetcode") or {}
                    cid = canonical_id_from_codetop(lc.get("frontend_question_id"))
                    if cid in global_items:
                        existing = global_items[cid]["companies"]
                        if not any(c["name"] == comp_name for c in existing):
                            existing.append({
                                "name": comp_name,
                                "value": int(item.get("value") or 0),
                                "lastAsked": iso_date_cn(item.get("time") or ""),
                            })
        except Exception as exc:
            print(f"Warning: failed company {comp_name}: {exc}", file=sys.stderr)

    for entry in global_items.values():
        entry["companies"].sort(key=lambda c: (-c["value"], c["name"]))

    return global_items, global_count, top100_ids, companies


def build_snapshot(
    tracked_ids: set[int],
    previous_snapshot: dict | None = None,
    bootstrap_problems: list[dict] | None = None,
    max_global_pages: int = 25,
    max_companies: int = 22,
    fetched: tuple[dict, int, list[int], list[dict]] | None = None,
) -> dict:
    now_utc = dt.datetime.now(dt.timezone.utc).replace(microsecond=0)
    captured_at = now_utc.isoformat()
    week_dt = now_utc.astimezone(TZ_CN).isocalendar()
    week_key = f"{week_dt.year}-W{week_dt.week:02d}"

    if fetched is None:
        global_items, global_count, top100_ids, companies = fetch_codetop_data(
            tracked_ids, max_global_pages=max_global_pages, max_companies=max_companies
        )
    else:
        global_items, global_count, top100_ids, companies = fetched

    prev_map: dict[str, dict] = {}
    prev_top100: list[int] = []
    history: list[dict] = []
    if previous_snapshot:
        prev_map = previous_snapshot.get("problems") or {}
        prev_top100 = [int(x) for x in (previous_snapshot.get("top100Ids") or [])]
        history = list(previous_snapshot.get("weeklyHistory") or [])
    elif bootstrap_problems:
        for p in bootstrap_problems:
            freq = p.get("freq") or {}
            if freq.get("value"):
                prev_map[str(p["id"])] = {
                    "rank": freq.get("rank", 999),
                    "value": freq.get("value", 0),
                    "lastAsked": freq.get("lastAsked", ""),
                    "companies": freq.get("companies", []),
                }

    # Ensure every tracked problem exists in snapshot (preserving old company data if missing in deeper pages)
    problems_out: dict[str, dict] = {}
    same_week = bool(previous_snapshot and previous_snapshot.get("weekKey") == week_key)
    for pid in sorted(tracked_ids):
        key = str(pid)
        prev = prev_map.get(key) or {}
        cur = global_items.get(pid)
        if cur:
            rank = int(cur["rank"])
            value = int(cur["value"])
            last_asked = cur["lastAsked"] or prev.get("lastAsked", "")
            comp_rows = cur["companies"] or prev.get("companies", [])
        else:
            rank = int(prev.get("rank") or 999)
            value = int(prev.get("value") or 0)
            last_asked = prev.get("lastAsked", "")
            comp_rows = prev.get("companies", [])

        base_val = prev.get("prevValue") if same_week else prev.get("value")
        base_rank = prev.get("prevRank") if same_week else prev.get("rank")
        has_prev = base_val is not None and int(base_val or 0) > 0
        prev_value = int(base_val) if has_prev else value
        prev_rank = int(base_rank) if (has_prev and base_rank is not None) else rank
        weekly_delta = value - prev_value
        rank_delta = (prev_rank - rank) if (prev_rank < 999 and rank < 999) else 0
        heat = compute_heat(value, rank, last_asked, weekly_delta, captured_at)

        problems_out[key] = {
            "rank": rank,
            "prevRank": prev_rank,
            "rankDelta": rank_delta,
            "value": value,
            "prevValue": prev_value,
            "weeklyDelta": weekly_delta,
            "lastAsked": last_asked,
            "companies": comp_rows,
            "updatedAt": captured_at,
            **heat,
        }

    top_movers = sorted(
        [
            {
                "id": int(k),
                "weeklyDelta": v["weeklyDelta"],
                "rankDelta": v["rankDelta"],
                "value": v["value"],
                "rank": v["rank"],
                "heatLevel": v["heatLevel"],
            }
            for k, v in problems_out.items()
            if v["weeklyDelta"] > 0 or v["rankDelta"] > 0
        ],
        key=lambda x: (-x["weeklyDelta"], -x["rankDelta"], -x["value"]),
    )[:15]

    entered = [pid for pid in top100_ids if prev_top100 and pid not in prev_top100]
    dropped = [pid for pid in prev_top100 if top100_ids and pid not in top100_ids]

    week_record = {
        "weekKey": week_key,
        "capturedAt": captured_at,
        "topMovers": top_movers,
        "enteredTop100": entered,
        "droppedTop100": dropped,
    }
    history = [h for h in history if h.get("weekKey") != week_key]
    history.insert(0, week_record)
    history = history[:12]

    return {
        "schemaVersion": 1,
        "weekKey": week_key,
        "capturedAt": captured_at,
        "previousCapturedAt": (previous_snapshot or {}).get("capturedAt") or "2026-11-16T19:24:01+00:00",
        "source": "https://codetop.cc/api/questions/",
        "companiesSource": "https://codetop.cc/api/companies/",
        "globalCount": global_count,
        "companyCount": len(companies),
        "trackedCount": len(tracked_ids),
        "top100Ids": top100_ids,
        "problems": problems_out,
        "weeklyHistory": history,
    }


def apply_snapshot_to_bundled(snapshot: dict) -> None:
    snap_problems = snapshot["problems"]
    top100_set = set(snapshot.get("top100Ids") or [])

    for rel in ("vscode-extension/data/problems.json", "dist/training/data/problems.json"):
        path = ROOT / rel
        rows = json.loads(path.read_text("utf-8"))
        for row in rows:
            pid = int(row["id"])
            if str(pid) in snap_problems:
                row["freq"] = snap_problems[str(pid)]
            cols = []
            if pid in HOT100_IDS:
                cols.append("hot100")
            if pid in top100_set or pid not in HOT100_IDS:
                cols.append("codetop100")
            row["collections"] = cols
        indent = 1 if rel.startswith("dist/") else None
        path.write_text(json.dumps(rows, ensure_ascii=False, indent=indent), "utf-8")

    # Sync collections into dist/problems.json
    dist_path = ROOT / "dist/problems.json"
    dist_rows = json.loads(dist_path.read_text("utf-8"))
    for row in dist_rows:
        pid = int(row["id"])
        cols = []
        if pid in HOT100_IDS:
            cols.append("hot100")
        if pid in top100_set or pid not in HOT100_IDS:
            cols.append("codetop100")
        row["collections"] = cols
    dist_path.write_text(json.dumps(dist_rows, ensure_ascii=False), "utf-8")

    freq_src = {
        "capturedAt": snapshot["capturedAt"],
        "previousCapturedAt": snapshot.get("previousCapturedAt"),
        "weekKey": snapshot["weekKey"],
        "source": snapshot["source"],
        "ordering": "-frequency",
        "globalCount": snapshot["globalCount"],
        "companyCount": snapshot["companyCount"],
        "trackedCount": snapshot["trackedCount"],
        "hot100Count": len(HOT100_IDS),
        "codetop100Count": len(top100_set),
        "dateTimezone": "Asia/Shanghai",
        "rankingScope": "CodeTop 全部题目，按考察次数降序",
        "companiesSource": snapshot["companiesSource"],
    }
    (ROOT / "dist/training/data/frequency-source.json").write_text(
        json.dumps(freq_src, ensure_ascii=False, indent=2), "utf-8"
    )


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--sync-bundled", action="store_true", help="Also update bundled problems.json files")
    parser.add_argument("--max-companies", type=int, default=22)
    args = parser.parse_args()

    vs_problems = json.loads((ROOT / "vscode-extension/data/problems.json").read_text("utf-8"))
    tracked_ids = {int(p["id"]) for p in vs_problems}

    snapshot_path = ROOT / "data/codetop-frequency.json"
    previous = json.loads(snapshot_path.read_text("utf-8")) if snapshot_path.exists() else None
    snapshot = build_snapshot(
        tracked_ids,
        previous_snapshot=previous,
        bootstrap_problems=vs_problems if not previous else None,
        max_companies=args.max_companies,
    )

    text = json.dumps(snapshot, ensure_ascii=False, indent=1)
    for rel in (
        "data/codetop-frequency.json",
        "dist/training/data/codetop-frequency.json",
        "vscode-extension/data/codetop-frequency.json",
    ):
        dest = ROOT / rel
        dest.parent.mkdir(parents=True, exist_ok=True)
        dest.write_text(text, "utf-8")

    if args.sync_bundled:
        apply_snapshot_to_bundled(snapshot)

    top_movers = snapshot["weeklyHistory"][0]["topMovers"][:5]
    print(
        f"Updated CodeTop snapshot ({snapshot['weekKey']}): "
        f"{snapshot['trackedCount']} tracked, {snapshot['companyCount']} companies, "
        f"top100 overlap={len(set(snapshot['top100Ids']) & HOT100_IDS)}"
    )
    print("Top movers:", top_movers)


if __name__ == "__main__":
    main()
