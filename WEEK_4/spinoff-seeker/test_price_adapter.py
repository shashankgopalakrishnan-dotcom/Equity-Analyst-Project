import unittest
import tempfile
from pathlib import Path
from datetime import date
from price_adapter import first_post_distribution_close, load_close_reader


class PriceAdapterTests(unittest.TestCase):
    def test_loads_the_supplied_existing_reader(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "reader.py"
            path.write_text('def get_official_daily_closes(ticker, start, end):\n    return [{"date": "2025-01-03", "close": 12}]\n')
            reader = load_close_reader(path)
            self.assertEqual(reader("X", date(2025, 1, 2), date(2025, 1, 4))[0]["close"], 12)
    def test_uses_supplied_reader_and_regular_way_evidence(self):
        calls = []
        def reader(ticker, start, end):
            calls.append((ticker, start, end))
            return [{"date": "2025-01-02", "close": 10}, {"date": "2025-01-03", "close": 11},
                    {"date": "2025-01-06", "close": 12}]
        evidence = {"date": "2025-01-06", "filing": "f", "section": "listing", "status": "confirmed"}
        result = first_post_distribution_close(reader, "X", date(2025, 1, 2), date(2025, 1, 9), evidence)
        self.assertEqual(result["date"], "2025-01-06")
        self.assertEqual(result["close"], 12)
        self.assertEqual(result["regular_way_evidence"], evidence)
        self.assertEqual(calls[0][0], "X")

    def test_unverified_regular_way_or_unavailable_reader_returns_none(self):
        rows = lambda *args: [{"date": "2025-01-03", "close": 11}]
        self.assertIsNone(first_post_distribution_close(rows, "X", date(2025, 1, 2), date(2025, 1, 9), None))
        self.assertIsNone(first_post_distribution_close(rows, "X", date(2025, 1, 2), date(2025, 1, 9), {"date": "2025-01-03"}))
        self.assertIsNone(first_post_distribution_close(rows, "X", date(2025, 1, 2), date(2025, 1, 9), {"date": "2025-01-03", "filing": "f", "section": "s", "status": "expected"}))
        self.assertIsNone(first_post_distribution_close(lambda *args: "not available", "X", date(2025, 1, 2), date(2025, 1, 9), {"date": "2025-01-03", "filing": "f", "section": "s", "status": "confirmed"}))


if __name__ == "__main__": unittest.main()
