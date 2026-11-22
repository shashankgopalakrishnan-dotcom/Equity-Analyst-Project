import unittest
from sec_identity import match_parent_cik


class ParentIdentityTests(unittest.TestCase):
    def test_unique_exact_name_is_cited(self):
        parent = {"name": "Example Parent Corporation", "filing": "form10", "section": "cover", "status": "needs verification"}
        entries = [{"title": "EXAMPLE PARENT CORPORATION", "cik_str": 10, "ticker": "XYZ"}]
        result = match_parent_cik(parent, entries, "https://www.sec.gov/files/company_tickers.json")
        self.assertEqual(result["cik"], "10")
        self.assertEqual(result["parent_evidence"]["filing"], "form10")
        self.assertEqual(result["lookup_source"], "https://www.sec.gov/files/company_tickers.json")
        self.assertEqual(result["status"], "needs verification")

    def test_ambiguous_names_are_not_guessed(self):
        parent = {"name": "Example Corporation", "filing": "f", "section": "s"}
        entries = [{"title": "EXAMPLE CORPORATION", "cik_str": 1}, {"title": "EXAMPLE CORPORATION", "cik_str": 2}]
        self.assertIsNone(match_parent_cik(parent, entries, "SEC lookup"))


if __name__ == "__main__": unittest.main()
