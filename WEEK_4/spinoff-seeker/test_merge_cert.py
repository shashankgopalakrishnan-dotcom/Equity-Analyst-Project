import unittest
from merge_cert import merge_registration_rows


class MergeCertTests(unittest.TestCase):
    def test_historical_registration_is_converted_to_index_row(self):
        base = []
        cert = {"candidates": [{"cik": "12", "certificates": [{"cik": "12", "name": "Example", "form": "CERT", "filing_url": "c", "filed": "2025-01-01"}],
                                "registrations": [{"form": "10-12B", "filed": "2024-01-01", "filing": "https://www.sec.gov/Archives/edgar/data/12/000000001224000001/form.htm"}]}]}
        rows = merge_registration_rows(base, cert)
        self.assertEqual(rows[-1]["filing_url"], "https://www.sec.gov/Archives/edgar/data/12/0000000012-24-000001.txt")
        self.assertEqual(rows[-1]["filed"], "2024-01-01")

    def test_invalid_external_or_mismatched_cik_not_included(self):
        cert = {"candidates": [{"cik": "12", "certificates": [], "registrations": [{"form": "10-12B", "filed": "2024-01-01", "filing": "https://evil.example/Archives/edgar/data/12/000000001224000001/a.htm"}]}]}
        self.assertEqual(merge_registration_rows([], cert), [])


if __name__ == "__main__": unittest.main()
