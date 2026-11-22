import unittest
from datetime import date
from seeker_core import first_regular_close, points, stage


class SeekerCoreTests(unittest.TestCase):
    def test_window_dates_and_future_distribution(self):
        d = date(2025, 1, 2)
        self.assertEqual(stage(date(2025, 1, 12), d, 10), ("in its window", date(2025, 1, 12)))
        self.assertEqual(stage(date(2025, 1, 13), d, 10)[0], "past it")
        self.assertEqual(stage(date(2025, 1, 1), d, 10, listing=True)[0], "listing approved")

    def test_trading_and_listing_evidence(self):
        self.assertEqual(stage(date(2025, 1, 1), None, 5, trading=True)[0], "trading")
        self.assertEqual(stage(date(2025, 1, 1), None, 5)[0], "registered")
        with self.assertRaises(ValueError):
            stage(date(2025, 1, 1), None, -1)

    def test_distribution_day_is_not_yet_in_post_distribution_window(self):
        d = date(2025, 1, 2)
        self.assertNotEqual(stage(d, d, 90, trading=True)[0], "in its window")

    def test_first_close_excludes_when_issued_and_same_day(self):
        rows = [{"date": "2025-01-02", "close": 10, "regular_way": True},
                {"date": "2025-01-03", "close": 11, "regular_way": False},
                {"date": "2025-01-04", "close": 12},
                {"date": "2025-01-05", "close": 13, "regular_way": True}]
        self.assertEqual(first_regular_close(rows, date(2025, 1, 2)), {"date": "2025-01-05", "close": 13.0})
        self.assertIsNone(first_regular_close(rows[:-1], date(2025, 1, 2)))

    def test_zero_weight_preserves_other_points_and_missing(self):
        original = points({"a": 3, "b": 2, "c": 1}, {"a": True, "b": True})
        changed = points({"a": 0, "b": 2, "c": 1}, {"a": True, "b": True})
        self.assertEqual(changed["a"], 0)
        self.assertEqual(changed["b"], original["b"])
        self.assertIsNone(changed["c"])

    def test_invalid_factors_fail(self):
        with self.assertRaises(ValueError):
            points({"a": -1}, {"a": True})
        with self.assertRaises(ValueError):
            points({"a": 1}, {"a": "yes"})


if __name__ == "__main__":
    unittest.main()
