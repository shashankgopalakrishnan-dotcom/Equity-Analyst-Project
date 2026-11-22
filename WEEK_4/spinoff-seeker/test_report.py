import unittest
from report import make_report


class ReportTests(unittest.TestCase):
    def test_report_contains_dates_ranked_factors_watch_drops_and_footer(self):
        ranked = [{"name": "Example", "parent": "Parent", "distribution_date": "2025-01-02",
                   "window_end": "2025-04-02", "price": 12, "price_date": "2025-01-03",
                   "points": {"size": 2, "attention": 1}}]
        watch = [{"name": "Waiting", "stage": "registered"}]
        dropped = [{"name": "Excluded", "reason": "fund", "filing": "filing-1"}]
        output = make_report("2025-02-01", "2025-01-31", "2025-01-31", ranked, watch, dropped, [], ["coverage incomplete"])
        self.assertEqual(output.splitlines()[0], "Run date: 2025-02-01 | Price date: 2025-01-31 | Index date: 2025-01-31")
        for part in ("Example", "Parent", "2025-01-02", "2025-04-02", "12", "2025-01-03", "size: 2", "attention: 1", "Waiting", "Excluded", "fund", "filing-1", "coverage incomplete"):
            self.assertIn(part, output)
        self.assertEqual(output.splitlines()[-1], "screens, not recommendations")

    def test_ranked_rows_include_rank_and_total(self):
        row = {"name": "Example", "total": 3, "points": {"size": 1, "weakness": 1, "coverage": 1}}
        output = make_report("2025-02-01", None, None, [row], [], [], [], [])
        self.assertIn("1. Example", output)
        self.assertIn("total: 3", output)

    def test_missing_values_are_not_invented(self):
        row = {"name": "Example", "parent": None, "distribution_date": None,
               "window_end": None, "price": None, "price_date": None, "points": {"x": None}}
        result = make_report("2025-01-01", None, None, [], [], [], [row], [])
        self.assertIn("not available", result)
        self.assertNotIn("$0", result)


if __name__ == "__main__": unittest.main()
