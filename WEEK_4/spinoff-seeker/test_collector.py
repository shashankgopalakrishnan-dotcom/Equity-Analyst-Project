import unittest
from collector import collect_candidate_evidence


class CollectorTests(unittest.TestCase):
    def test_collector_preserves_planned_date_without_guessing_distribution(self):
        rows = [{"cik": "100", "name": "Example", "form": "10-12B", "filing_url": "f", "filed": "2024-11-01"},
                {"cik": "100", "name": "Example", "form": "CERT", "filing_url": "c", "filed": "2025-01-01"}]
        planned = {"date": "2025-01-05", "status": "expected", "filing": "f", "section": "cover", "text": "expected"}
        def read_folder(client, row):
            return {"information_statement_found": True, "date_evidence": [planned], "errors": []}
        def read_submissions(client, cik, as_of):
            return [{"form": "4", "filed": "2025-01-03", "filing": "f4"}]
        result = collect_candidate_evidence(None, rows, "2025-02-01", read_folder, read_submissions)
        self.assertEqual(len(result), 1)
        self.assertEqual(result[0]["cik"], "100")
        self.assertTrue(result[0]["listing_evidence"])
        self.assertTrue(result[0]["trading_evidence"])
        self.assertIsNone(result[0]["distribution_date"])
        self.assertEqual(result[0]["date_evidence"][0]["status"], "expected")

    def test_unavailable_source_is_explicit(self):
        rows = [{"cik": "100", "name": "Example", "form": "10-12B", "filing_url": "f", "filed": "2025-01-01"}]
        def fail(*args): raise OSError("private details")
        result = collect_candidate_evidence(None, rows, "2025-02-01", fail, fail)
        self.assertEqual(len(result[0]["errors"]), 2)
        self.assertNotIn("private details", str(result))


if __name__ == "__main__": unittest.main()
