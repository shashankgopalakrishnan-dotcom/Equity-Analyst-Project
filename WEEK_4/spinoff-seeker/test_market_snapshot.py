"""Tests for market_snapshot using made-up rows. No network."""
import unittest

from market_snapshot import build_entry, latest_common_market_value

CHILD = [{"date": "2026-03-02", "close": 20.0, "volume": 1000, "market_cap": 2e9},
         {"date": "2026-03-03", "close": 21.0, "volume": 900, "market_cap": 2.1e9},
         {"date": "2026-03-04", "close": None, "volume": None, "market_cap": None}]
PARENT = [{"date": "2026-03-03", "close": 50.0, "volume": 5, "market_cap": 3e10},
          {"date": "2026-03-04", "close": None, "volume": None, "market_cap": None}]
EVIDENCE = {"status": "confirmed", "date": "2026-03-02", "filing": "https://example.test/8k", "section": "Item 8.01"}


class SnapshotTests(unittest.TestCase):
    def test_closes_keep_only_real_values(self):
        entry = build_entry("NEWC", CHILD, PARENT, "Oldco Inc.", EVIDENCE, "made-up source", "2026-03-05")
        self.assertEqual([r["date"] for r in entry["closes"]], ["2026-03-02", "2026-03-03"])
        self.assertTrue(all("volume" in r for r in entry["closes"]))

    def test_market_values_use_latest_common_date(self):
        entry = build_entry("NEWC", CHILD, PARENT, "Oldco Inc.", EVIDENCE, "made-up source", "2026-03-05")
        self.assertEqual(entry["spinoff_market_value"]["date"], "2026-03-03")
        self.assertEqual(entry["parent_market_value"]["parent_name"], "Oldco Inc.")
        self.assertEqual(entry["parent_market_value"]["market_value"], 3e10)

    def test_no_common_date_gives_no_market_values(self):
        self.assertIsNone(latest_common_market_value(CHILD[:1], PARENT, "2026-03-05"))
        entry = build_entry("NEWC", CHILD[:1], PARENT, "Oldco Inc.", EVIDENCE, "s", "2026-03-05")
        self.assertNotIn("spinoff_market_value", entry)

    def test_dates_after_as_of_are_ignored(self):
        self.assertEqual(latest_common_market_value(CHILD, PARENT, "2026-03-02"), None)

    def test_missing_evidence_leaves_it_out_and_analysts_never_added(self):
        entry = build_entry("NEWC", CHILD, PARENT, "Oldco Inc.", None, "s", "2026-03-05")
        self.assertNotIn("regular_way_evidence", entry)
        self.assertNotIn("analyst_count", entry)


if __name__ == "__main__":
    unittest.main()
