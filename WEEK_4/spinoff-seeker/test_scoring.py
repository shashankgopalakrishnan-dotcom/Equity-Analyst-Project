import unittest
from scoring import score_candidate, rank_candidates


class ScoringTests(unittest.TestCase):
    def setUp(self):
        self.rules = {"weakness": {"direction": "lower", "threshold": -0.10, "weight": 3},
                      "size": {"direction": "lower", "threshold": 0.2, "weight": 2}}

    def test_score_from_user_defined_rules(self):
        result = score_candidate(self.rules, {"weakness": -0.2, "size": 0.3})
        self.assertEqual(result, {"weakness": 3.0, "size": 0.0})

    def test_zero_weight_preserves_other_points(self):
        original = score_candidate(self.rules, {"weakness": -0.2, "size": 0.1})
        changed = dict(self.rules, weakness=dict(self.rules["weakness"], weight=0))
        rerun = score_candidate(changed, {"weakness": -0.2, "size": 0.1})
        self.assertEqual(rerun["weakness"], 0)
        self.assertEqual(rerun["size"], original["size"])

    def test_missing_nonzero_data_is_not_zero_or_ranked(self):
        records = [{"name": "Missing", "distribution_date": "2025-01-01", "window_end": "2025-04-01", "values": {"weakness": -0.2}},
                   {"name": "Known", "distribution_date": "2025-01-01", "window_end": "2025-04-01", "values": {"weakness": -0.2, "size": 0.1}}]
        ranked, unranked = rank_candidates(self.rules, records)
        self.assertEqual([r["name"] for r in ranked], ["Known"])
        self.assertEqual(unranked[0]["name"], "Missing")
        self.assertIn("size", unranked[0]["reason"])

    def test_missing_ranking_dates_are_unranked(self):
        records = [{"name": "No date", "values": {"weakness": -0.2, "size": 0.1}}]
        ranked, unranked = rank_candidates(self.rules, records)
        self.assertEqual(ranked, [])
        self.assertIn("distribution_date", unranked[0]["reason"])
        self.assertIn("window_end", unranked[0]["reason"])

    def test_zero_weight_does_not_require_data(self):
        rules = {"x": {"direction": "higher", "threshold": 1, "weight": 0}}
        self.assertEqual(score_candidate(rules, {}), {"x": 0})

    def test_bad_rules_are_rejected(self):
        for bad in ({"direction": "guess", "threshold": 1, "weight": 1},
                    {"direction": "higher", "threshold": float("nan"), "weight": 1},
                    {"direction": "higher", "threshold": 1, "weight": -1}):
            with self.subTest(bad=bad), self.assertRaises(ValueError):
                score_candidate({"x": bad}, {"x": 2})

    def test_empty_factor_file_does_not_create_zero_point_ranks(self):
        records = [{"name": "A", "distribution_date": "2025-01-01", "window_end": "2025-04-01", "values": {}}]
        with self.assertRaises(ValueError):
            rank_candidates({}, records)


if __name__ == "__main__": unittest.main()
