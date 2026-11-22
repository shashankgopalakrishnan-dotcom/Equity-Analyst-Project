import copy
import unittest
from zero_weight import compare_zero_weight


class ZeroWeightTests(unittest.TestCase):
    def test_same_inputs_and_other_factor_points_unchanged(self):
        snapshot = [{"name": "A", "distribution_date": "2025-01-01", "values": {"x": 1, "y": 1}},
                    {"name": "B", "distribution_date": "2025-01-02", "values": {"x": 3, "y": 1}}]
        original = copy.deepcopy(snapshot)
        rules = {"x": {"direction": "lower", "threshold": 2, "weight": 1},
                 "y": {"direction": "lower", "threshold": 2, "weight": 1}}
        result = compare_zero_weight(snapshot, rules, "x", "2025-02-01", 90, "2024-12-01")
        self.assertTrue(result["comparison_performed"])
        self.assertEqual(len(result["snapshot_sha256"]), 64)
        self.assertTrue(result["disabled_points_zero"])
        self.assertTrue(result["other_points_unchanged"])
        self.assertEqual(snapshot, original)
        self.assertEqual(rules["x"]["weight"], 1)

    def test_reject_unknown_factor(self):
        with self.assertRaises(ValueError): compare_zero_weight([], {}, "x", "2025-02-01", 90, "2025-01-01")

    def test_empty_universe_is_not_reported_as_verified(self):
        rules = {"x": {"direction": "lower", "threshold": 2, "weight": 1}}
        result = compare_zero_weight([], rules, "x", "2025-02-01", 90, "2025-01-01")
        self.assertFalse(result["comparison_performed"])


if __name__ == "__main__": unittest.main()
