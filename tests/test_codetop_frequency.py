import sys
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
sys.path.insert(0, str(ROOT))

import update_codetop_frequency as updater
import local_server


class CodeTopFrequencyTests(unittest.TestCase):
    def test_canonical_id_and_heat(self):
        self.assertEqual(updater.canonical_id_from_codetop("补充题4"), 912)
        self.assertEqual(updater.canonical_id_from_codetop("剑指 Offer 22"), 100294)
        self.assertEqual(updater.canonical_id_from_codetop("88"), 88)
        self.assertIsNone(updater.canonical_id_from_codetop("未知题"))

        blazing = updater.compute_heat(350, 10, "2026-12-20", 5, "2026-12-26T00:00:00+00:00")
        self.assertEqual(blazing["heatLevel"], "blazing")
        self.assertTrue(blazing["rising"])

        hot_recent = updater.compute_heat(85, 80, "2026-12-10", 0, "2026-12-26T00:00:00+00:00")
        self.assertEqual(hot_recent["heatLevel"], "hot")
        self.assertFalse(hot_recent["rising"])

        cool = updater.compute_heat(10, 500, "2024-01-01", 0, "2026-12-26T00:00:00+00:00")
        self.assertEqual(cool["heatLevel"], "cool")

    def test_build_snapshot_deltas_and_history(self):
        prev = {
            "capturedAt": "2026-12-19T00:00:00+00:00",
            "top100Ids": [1, 2],
            "problems": {
                "1": {"rank": 15, "value": 300, "lastAsked": "2026-12-10", "companies": [{"name": "字节跳动", "value": 100, "lastAsked": "2026-12-10"}]},
                "2": {"rank": 50, "value": 120, "lastAsked": "2026-12-01", "companies": []},
            },
            "weeklyHistory": [],
        }
        fetched = (
            {
                1: {"rank": 12, "value": 306, "lastAsked": "2026-12-24", "companies": []},
                912: {"rank": 9, "value": 361, "lastAsked": "2026-12-20", "companies": []},
            },
            1160,
            [1, 912],
            [],
        )
        snap = updater.build_snapshot({1, 2, 912}, previous_snapshot=prev, fetched=fetched)
        self.assertEqual(snap["problems"]["1"]["weeklyDelta"], 6)
        self.assertEqual(snap["problems"]["1"]["rankDelta"], 3)
        self.assertTrue(snap["problems"]["1"]["rising"])
        self.assertEqual(snap["problems"]["912"]["weeklyDelta"], 0)
        self.assertEqual(snap["weeklyHistory"][0]["enteredTop100"], [912])
        self.assertEqual(snap["weeklyHistory"][0]["droppedTop100"], [2])

        # Same-week refresh preserves weekly baseline and updates heat dynamically
        fetched_same_week = (
            {
                1: {"rank": 10, "value": 309, "lastAsked": "2026-12-26", "companies": []},
                912: {"rank": 9, "value": 365, "lastAsked": "2026-12-26", "companies": []},
            },
            1160,
            [1, 912],
            [],
        )
        snap2 = updater.build_snapshot({1, 2, 912}, previous_snapshot=snap, fetched=fetched_same_week)
        self.assertEqual(snap2["problems"]["1"]["prevValue"], 300)
        self.assertEqual(snap2["problems"]["1"]["weeklyDelta"], 9)
        self.assertTrue(snap2["problems"]["1"]["rising"])
        self.assertEqual(snap2["problems"]["912"]["weeklyDelta"], 4)
        self.assertTrue(snap2["problems"]["912"]["rising"])

    def test_local_server_frequency_and_refresh(self):
        with tempfile.TemporaryDirectory() as tmp:
            loaded = local_server.load_codetop_frequency(tmp)
            self.assertEqual(loaded["sourceType"], "bundled")
            self.assertIsNotNone(loaded["snapshot"])
            fake_snap = {
                "schemaVersion": 1,
                "weekKey": "2099-W01",
                "capturedAt": "2099-01-01T00:00:00+00:00",
                "top100Ids": [1],
                "problems": {"1": {"value": 999, "rank": 1, "weeklyDelta": 10, "lastAsked": "2099-01-01", "companies": []}},
                "weeklyHistory": [],
            }
            with patch.object(local_server, "_fetch_json_url", return_value=fake_snap):
                refreshed = local_server.refresh_codetop_frequency(tmp, mode="snapshot")
            self.assertEqual(refreshed["sourceType"], "cache")
            self.assertFalse(refreshed["stale"])
            reloaded = local_server.load_codetop_frequency(tmp)
            self.assertEqual(reloaded["sourceType"], "cache")
            self.assertEqual(reloaded["snapshot"]["weekKey"], "2099-W01")


if __name__ == "__main__":
    unittest.main()
