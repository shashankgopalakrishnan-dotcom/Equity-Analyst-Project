import json
import tempfile
import unittest
from pathlib import Path
from evidence_scan import scan_evidence


class EvidenceScanTests(unittest.TestCase):
    def test_resume_refreshes_old_incomplete_extraction_schema(self):
        rows = [{"cik": "1", "name": "A", "form": "10-12B", "filing_url": "f", "filed": "2025-01-01"}]
        index = {"index_start": "2025-01-01", "index_end": "2025-03-01", "rows": rows}
        calls = []
        def collect(client, grouped, as_of, folder, submissions):
            calls.append(grouped[0]["cik"])
            return [{"cik": "1", "errors": [], "registrations": [{"result": {"parent_candidates": []}}]}]
        with tempfile.TemporaryDirectory() as tmp:
            output = Path(tmp) / "evidence.json"
            output.write_text(json.dumps({"index_start":"2025-01-01", "index_end":"2025-03-01", "as_of":"2025-03-01", "processed":1, "total":1,
                "candidates":[{"cik":"1", "errors":[], "registrations":[{"result":{}}]}], "limitations":[]}))
            scan_evidence(None, index, "2025-03-01", output, collect=collect, progress=lambda *_: None, resume=True)
            self.assertEqual(calls, ["1"])
    def test_resume_retries_failures_and_keeps_good_results(self):
        rows = [{"cik": "1", "name": "A", "form": "10-12B", "filing_url": "f", "filed": "2025-01-01"},
                {"cik": "2", "name": "B", "form": "10-12G", "filing_url": "g", "filed": "2025-02-01"}]
        index = {"index_start": "2025-01-01", "index_end": "2025-03-01", "rows": rows}
        calls = []
        def collect(client, grouped, as_of, folder, submissions):
            calls.append(grouped[0]["cik"])
            return [{"cik": grouped[0]["cik"], "errors": []}]
        with tempfile.TemporaryDirectory() as tmp:
            output = Path(tmp) / "evidence.json"
            output.write_text(json.dumps({"index_start":"2025-01-01", "index_end":"2025-03-01", "as_of":"2025-03-01", "processed":1, "total":2,
                "candidates":[{"cik":"1", "errors":[{"error_type":"NotImplementedError"}]}], "limitations":[]}))
            result = scan_evidence(None, index, "2025-03-01", output, collect=collect, progress=lambda *_: None, resume=True)
            self.assertEqual(calls, ["1", "2"])
            self.assertEqual(result["processed"], 2)
            self.assertEqual([c["cik"] for c in result["candidates"]], ["1", "2"])

    def test_scans_candidates_and_persists_source_failures(self):
        rows = [{"cik": "1", "name": "A", "form": "10-12B", "filing_url": "f", "filed": "2025-01-01"},
                {"cik": "2", "name": "B", "form": "10-12G", "filing_url": "g", "filed": "2025-02-01"}]
        index = {"index_start": "2025-01-01", "index_end": "2025-03-01", "rows": rows}
        def collect(client, grouped, as_of, folder, submissions):
            return [{"cik": grouped[0]["cik"], "errors": [], "distribution_date": None}]
        with tempfile.TemporaryDirectory() as tmp:
            output = Path(tmp) / "evidence.json"
            result = scan_evidence(None, index, "2025-03-01", output, collect=collect, progress=lambda *_: None)
            self.assertEqual(result["processed"], 2)
            self.assertEqual(len(json.loads(output.read_text())["candidates"]), 2)
            with self.assertRaises(FileExistsError):
                scan_evidence(None, index, "2025-03-01", output, collect=collect, progress=lambda *_: None)


if __name__ == "__main__": unittest.main()
