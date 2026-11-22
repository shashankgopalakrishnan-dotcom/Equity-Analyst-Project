import tempfile
import unittest
from pathlib import Path
from sec_scan import run_index_scan


class IndexScanTests(unittest.TestCase):
    def test_cert_only_filers_are_visible_for_review(self):
        rows = [{"cik": "1", "name": "A", "form": "CERTNAS", "filed": "2025-01-01", "filing_url": "f"}]
        with tempfile.TemporaryDirectory() as tmp:
            data = run_index_scan(None, "2025-01-01", "2025-02-01", Path(tmp)/"index.json", discover=lambda *_: rows)
            self.assertEqual(data["cert_only_ciks"], ["1"])
    def test_index_scan_saves_window_and_warns_it_is_not_complete_universe(self):
        rows = [{"cik": "1", "name": "A", "form": "10-12G", "filed": "2025-01-01", "filing_url": "f"}]
        class Client:
            def get(self, url): return b"unused"
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "index.json"
            data = run_index_scan(Client(), "2025-01-01", "2025-02-01", path, discover=lambda c,s,e: rows)
            self.assertTrue(path.exists())
            self.assertEqual(data["candidate_ciks"], ["1"])
            self.assertIn("older", data["limitations"][0])


if __name__ == "__main__": unittest.main()
