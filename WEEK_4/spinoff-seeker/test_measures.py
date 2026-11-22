import unittest
from measures import price_change, relative_size


class MeasuresTests(unittest.TestCase):
    def test_price_change_and_dates(self):
        result = price_change({"close": 10, "date": "2025-01-02"}, {"close": 8, "date": "2025-02-02"})
        self.assertAlmostEqual(result["value"], -0.2)
        self.assertEqual(result["from_date"], "2025-01-02")
        self.assertEqual(result["to_date"], "2025-02-02")

    def test_no_price_guessing(self):
        self.assertIsNone(price_change(None, {"close": 8, "date": "2025-02-02"}))
        self.assertIsNone(price_change({"close": 0, "date": "2025-01-02"}, {"close": 8, "date": "2025-02-02"}))
        self.assertIsNone(price_change({"close": 10, "date": "2025-03-02"}, {"close": 8, "date": "2025-02-02"}))

    def test_relative_size_requires_matching_dates(self):
        result = relative_size({"market_value": 20, "date": "2025-02-02"}, {"market_value": 100, "date": "2025-02-02"})
        self.assertAlmostEqual(result["value"], 0.2)
        self.assertIsNone(relative_size({"market_value": 20, "date": "2025-02-01"}, {"market_value": 100, "date": "2025-02-02"}))
        self.assertIsNone(relative_size({"market_value": 20, "date": "2025-02-02"}, {"market_value": 0, "date": "2025-02-02"}))


if __name__ == "__main__": unittest.main()
