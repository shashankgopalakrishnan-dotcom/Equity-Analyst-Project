import unittest
from extract import extract_labeled_facts, filing_documents


class ExtractTests(unittest.TestCase):
    def test_labeled_facts_preserve_source_and_missing(self):
        text = "Information Statement\nParent: Parent Example Inc.\nRecord Date: January 6, 2025\nDistribution Date: January 10, 2025\nDistribution Ratio: 1 share for every 4 shares\n"
        result = extract_labeled_facts(text, "https://www.sec.gov/filing", "Cover")
        self.assertEqual(result["parent"]["value"], "Parent Example Inc.")
        self.assertEqual(result["distribution_date"]["value"], "2025-01-10")
        self.assertEqual(result["record_date"]["value"], "2025-01-06")
        self.assertEqual(result["ratio"]["section"], "Cover")
        self.assertIsNone(result["parent_cik"])

    def test_conflicting_dates_not_guessed(self):
        text = "Distribution Date: January 10, 2025\nDistribution Date: January 11, 2025"
        result = extract_labeled_facts(text, "filing", "Cover")
        self.assertIsNone(result["distribution_date"])

    def test_incomplete_invalid_dates_left_blank(self):
        text = "Record Date: [ ], 2025\nDistribution Date: February 30, 2025"
        result = extract_labeled_facts(text, "filing", "Cover")
        self.assertIsNone(result["record_date"])
        self.assertIsNone(result["distribution_date"])

    def test_filing_folder_urls_reject_paths(self):
        items = {"directory": {"item": [{"name": "d1.htm"}, {"name": "../bad.htm"}, {"name": "x.xml"}]}}
        result = filing_documents("https://www.sec.gov/Archives/edgar/data/1/abc/index.json", items)
        self.assertEqual(result, ["https://www.sec.gov/Archives/edgar/data/1/abc/d1.htm", "https://www.sec.gov/Archives/edgar/data/1/abc/x.xml"])


if __name__ == "__main__": unittest.main()
