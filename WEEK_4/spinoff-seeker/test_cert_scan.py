import tempfile
import unittest
from pathlib import Path
from cert_scan import scan_cert_filers


class CertScanTests(unittest.TestCase):
    def test_reviews_cert_only_filers_and_records_failures(self):
        rows = [{"cik": "1", "form": "CERTNAS", "filing_url": "c1"},
                {"cik": "2", "form": "CERT", "filing_url": "c2"},
                {"cik": "2", "form": "10-12B", "filing_url": "f2"}]
        def find(client, cik, as_of):
            if cik == "1": return [{"form": "10-12B", "filed": "2024-01-01", "filing": "f1"}]
            raise AssertionError("Do not scan Form 10 candidate twice")
        with tempfile.TemporaryDirectory() as tmp:
            result = scan_cert_filers(None, {"rows": rows}, "2025-01-01", Path(tmp)/"result.json", find=find, progress=lambda *_: None)
            self.assertEqual(result["processed"], 1)
            self.assertEqual(result["candidates"][0]["registrations"][0]["filing"], "f1")


if __name__ == "__main__": unittest.main()
