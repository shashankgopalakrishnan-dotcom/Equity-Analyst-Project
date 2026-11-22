import unittest
from filing_links import group_candidate_filings, parent_filings


class FilingLinkTests(unittest.TestCase):
    def setUp(self):
        self.rows = [
            {"cik": "100", "form": "10-12B", "filing_url": "f1", "filed": "2024-11-01"},
            {"cik": "100", "form": "10-12B/A", "filing_url": "f2", "filed": "2025-01-01"},
            {"cik": "100", "form": "CERTNAS", "filing_url": "c1", "filed": "2025-01-02"},
            {"cik": "200", "form": "8-K", "filing_url": "p1", "filed": "2025-01-03"},
            {"cik": "300", "form": "8-K", "filing_url": "other", "filed": "2025-01-03"},
        ]

    def test_group_by_company_and_include_amendment_and_cert(self):
        groups = group_candidate_filings(self.rows)
        self.assertEqual([r["filing_url"] for r in groups["100"]], ["f1", "f2", "c1"])
        self.assertNotIn("200", groups)

    def test_parent_filings_require_parent_cik_evidence(self):
        self.assertEqual(parent_filings(self.rows, None), [])
        self.assertEqual([r["filing_url"] for r in parent_filings(self.rows, "0000000200")], ["p1"])
        self.assertEqual(parent_filings(self.rows, "bad"), [])

    def test_cert_only_filer_is_surfaced_for_review_not_discarded(self):
        rows = [{"cik": "400", "form": "CERTNAS", "filing_url": "c", "filed": "2025-01-02"}]
        groups = group_candidate_filings(rows, include_cert_only=True)
        self.assertEqual(groups["400"][0]["filing_url"], "c")


if __name__ == "__main__": unittest.main()
