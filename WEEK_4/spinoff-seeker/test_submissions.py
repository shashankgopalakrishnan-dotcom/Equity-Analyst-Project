import json
import unittest
from submissions import event_filings, registration_filings, trading_filings


class SubmissionsTests(unittest.TestCase):
    def test_parent_event_history_includes_amendments(self):
        class Client:
            def get(self, url):
                return json.dumps({"filings":{"recent":{"form":["8-K", "8-K/A", "4"],
                    "filingDate":["2025-01-01"]*3,
                    "accessionNumber":["0000000001-25-000001", "0000000001-25-000002", "0000000001-25-000003"],
                    "primaryDocument":["a.htm", "b.htm", "c.xml"]},"files":[]}}).encode()
        self.assertEqual([x["form"] for x in event_filings(Client(), "1", "2025-02-01")], ["8-K", "8-K/A"])
    def test_older_registration_is_found_for_cert_filer(self):
        class Client:
            def get(self, url):
                return json.dumps({"filings": {"recent": {"form": ["10-12B", "4"],
                    "filingDate": ["2023-01-01", "2025-01-01"],
                    "accessionNumber": ["0000000001-23-000001", "0000000001-25-000002"],
                    "primaryDocument": ["registration.htm", "form4.xml"]}, "files": []}}).encode()
        records = registration_filings(Client(), "1", "2025-02-01")
        self.assertEqual(len(records), 1)
        self.assertEqual(records[0]["filed"], "2023-01-01")
    def test_reads_recent_and_archived_submissions(self):
        recent = {"form": ["4", "8-K"], "filingDate": ["2025-02-01", "2025-01-31"],
                  "accessionNumber": ["0000000001-25-000001", "0000000001-25-000002"],
                  "primaryDocument": ["doc.xml", "doc.htm"]}
        old = {"form": ["10-Q"], "filingDate": ["2024-11-01"],
               "accessionNumber": ["0000000001-24-000003"], "primaryDocument": ["q.htm"]}
        class Client:
            def __init__(self): self.urls = []
            def get(self, url):
                self.urls.append(url)
                data = {"filings": {"recent": recent, "files": [{"name": "CIK0000000001-submissions-001.json"}]}} if url.endswith("CIK0000000001.json") else old
                return json.dumps(data).encode()
        client = Client()
        rows = trading_filings(client, "1", "2025-02-02")
        self.assertEqual([r["form"] for r in rows], ["4", "10-Q"])
        self.assertIn("/000000000125000001/doc.xml", rows[0]["filing"])
        self.assertEqual(len(client.urls), 2)

    def test_ignores_future_filing_and_malformed_archived_name(self):
        class Client:
            def get(self, url):
                return json.dumps({"filings": {"recent": {"form": ["4"], "filingDate": ["2025-03-01"],
                    "accessionNumber": ["0000000001-25-000001"], "primaryDocument": ["doc.xml"]},
                    "files": [{"name": "../../external"}]}}).encode()
        self.assertEqual(trading_filings(Client(), "1", "2025-02-01"), [])


if __name__ == "__main__": unittest.main()
