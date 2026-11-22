import copy
import unittest
from pipeline import run_snapshot


class PipelineTests(unittest.TestCase):
    def test_unranked_dropped_and_watch_with_evidence(self):
        snapshot = {
            "index_date": "2025-02-01", "price_date": "2025-01-31",
            "candidates": [
                {"name": "A", "parent": "P", "distribution_date": "2025-01-01", "values": {"weakness": -0.2}},
                {"name": "B", "parent": "Q", "distribution_date": None, "stage": "registered"},
                {"name": "C", "disposition": "dropped", "reason": "fund", "filing": "form-c"},
            ],
            "limitations": ["fixture only"],
        }
        rules = {"weakness": {"direction": "lower", "threshold": -0.1, "weight": 2}}
        output = run_snapshot(snapshot, rules, "2025-02-01", 90)
        for value in ("A", "weakness: 2.0", "B", "C", "fund", "form-c", "fixture only"):
            self.assertIn(value, output)
        self.assertTrue(output.endswith("screens, not recommendations"))

    def test_missing_exclusion_filing_is_not_called_dropped(self):
        snapshot = {"candidates": [{"name": "A", "disposition": "dropped", "reason": "fund"}]}
        report = run_snapshot(snapshot, {}, "2025-02-01", 90)
        self.assertIn("A", report)
        self.assertIn("missing exclusion evidence", report)

    def test_snapshot_not_mutated(self):
        snapshot = {"candidates": [{"name": "A", "distribution_date": "2025-01-01", "values": {"x": 1}}]}
        original = copy.deepcopy(snapshot)
        rules = {"x": {"direction": "lower", "threshold": 2, "weight": 1}}
        run_snapshot(snapshot, rules, "2025-02-01", 90)
        self.assertEqual(snapshot, original)

    def test_future_distribution_appears_on_watch_list(self):
        snapshot = {"candidates": [{"name": "Waiting", "distribution_date": "2025-04-01", "stage": "listing approved", "values": {}}]}
        rules = {"x": {"direction": "lower", "threshold": 2, "weight": 1}}
        output = run_snapshot(snapshot, rules, "2025-02-01", 90)
        self.assertIn("Waiting", output.split("## Watch list")[1].split("## Dropped")[0])


if __name__ == "__main__": unittest.main()
