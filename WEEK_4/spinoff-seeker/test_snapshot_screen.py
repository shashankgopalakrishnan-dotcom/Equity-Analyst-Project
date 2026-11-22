import unittest
from snapshot_screen import screen


class SnapshotScreenTests(unittest.TestCase):
    def test_ranks_only_in_window_and_leaves_missing_dates_unranked(self):
        rules = {"x": {"direction": "lower", "threshold": 2, "weight": 3}}
        rows = [{"name": "A", "distribution_date": "2025-01-01", "values": {"x": 1}},
                {"name": "B", "distribution_date": None, "values": {"x": 1}},
                {"name": "C", "distribution_date": "2024-01-01", "values": {"x": 1}}]
        result = screen(rows, rules, "2025-02-01", 90)
        self.assertEqual([r["name"] for r in result["ranked"]], ["A"])
        self.assertEqual([r["name"] for r in result["unranked"]], ["B"])
        self.assertEqual([r["name"] for r in result["past_window"]], ["C"])

    def test_same_snapshot_zero_weight_keeps_other_points(self):
        rules = {"x": {"direction": "lower", "threshold": 2, "weight": 3},
                 "y": {"direction": "higher", "threshold": 4, "weight": 2}}
        rows = [{"name": "A", "distribution_date": "2025-01-01", "values": {"x": 1, "y": 5}}]
        before = screen(rows, rules, "2025-02-01", 90)["ranked"][0]["points"]
        changed = dict(rules, x=dict(rules["x"], weight=0))
        after = screen(rows, changed, "2025-02-01", 90)["ranked"][0]["points"]
        self.assertEqual(after["x"], 0)
        self.assertEqual(after["y"], before["y"])

    def test_start_date_filters_by_distribution_not_registration(self):
        rows = [{"name": "Before", "distribution_date": "2024-12-31", "values": {"x": 1}},
                {"name": "On start", "distribution_date": "2025-01-01", "values": {"x": 1}}]
        rules = {"x": {"direction": "lower", "threshold": 2, "weight": 1}}
        result = screen(rows, rules, "2025-02-01", 90, start_date="2025-01-01")
        self.assertEqual([r["name"] for r in result["ranked"]], ["On start"])
        self.assertEqual([r["name"] for r in result["before_start"]], ["Before"])

    def test_window_starts_day_after_distribution(self):
        row = {"name": "A", "distribution_date": "2025-01-01", "values": {"x": 1}}
        rules = {"x": {"direction": "lower", "threshold": 2, "weight": 1}}
        result = screen([row], rules, "2025-01-01", 90)
        self.assertEqual(result["ranked"], [])
        self.assertEqual([r["name"] for r in result["future"]], ["A"])


if __name__ == "__main__": unittest.main()
