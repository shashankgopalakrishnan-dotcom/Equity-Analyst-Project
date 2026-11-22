import tempfile
import unittest
from datetime import date
from pathlib import Path
from urllib.error import HTTPError
from sec_index import SecClient, discover_indexes, filing_folder_index, load_user_agent, parse_master_index, quarters


class SecIndexTests(unittest.TestCase):
    def test_filing_folder_index_uses_accession_and_cik(self):
        row = {"cik": "123", "filing_url": "https://www.sec.gov/Archives/edgar/data/123/0000000123-25-123456.txt"}
        self.assertEqual(filing_folder_index(row), "https://www.sec.gov/Archives/edgar/data/123/000000012325123456/index.json")
        with self.assertRaises(ValueError):
            filing_folder_index({"cik": "123", "filing_url": "https://example.org/bad.txt"})

    def test_discovery_fetches_quarters_and_deduplicates(self):
        class FakeClient:
            def __init__(self): self.urls = []
            def get(self, url):
                self.urls.append(url)
                return (b"101|Example|10-12B|2025-01-03|edgar/data/101/a.txt\n"
                        b"101|Example|CERT|2025-02-05|edgar/data/101/b.txt\n")
        client = FakeClient()
        result = discover_indexes(client, date(2025, 1, 1), date(2025, 5, 1))
        self.assertEqual(len(client.urls), 2)
        self.assertEqual(len(result), 2)
        self.assertIn("/2025/QTR1/master.idx", client.urls[0])
        self.assertIn("/2025/QTR2/master.idx", client.urls[1])

    def test_quarters_across_year(self):
        self.assertEqual(list(quarters(date(2024, 12, 1), date(2025, 4, 1))), [(2024, 4), (2025, 1), (2025, 2)])
        with self.assertRaises(ValueError):
            list(quarters(date(2025, 1, 1), date(2024, 1, 1)))

    def test_index_filters_and_preserves_source(self):
        data = "CIK|Company Name|Form Type|Date Filed|Filename\n123|Example|10-12B/A|2025-01-03|edgar/data/123/x.txt\n123|Example|4|2025-01-03|edgar/data/123/y.txt\n"
        rows = parse_master_index(data)
        self.assertEqual(len(rows), 1)
        self.assertEqual(rows[0]["form"], "10-12B/A")
        self.assertEqual(rows[0]["filing_url"], "https://www.sec.gov/Archives/edgar/data/123/x.txt")

    def test_exchange_specific_certifications_and_general_form_ten(self):
        data = ("1|Example|CERTNAS|2025-01-03|edgar/data/1/a.txt\n"
                "1|Example|CERTNYS|2025-01-03|edgar/data/1/b.txt\n"
                "1|Example|10|2025-01-03|edgar/data/1/c.txt\n"
                "1|Example|10/A|2025-01-03|edgar/data/1/d.txt\n"
                "1|Example|CERTBOGUS|2025-01-03|edgar/data/1/e.txt\n")
        self.assertEqual([r["form"] for r in parse_master_index(data)], ["CERTNAS", "CERTNYS", "10", "10/A"])

    def test_agent_and_throttle_on_every_request(self):
        requests, waits = [], []
        class Response:
            def __enter__(self): return self
            def __exit__(self, *args): pass
            def read(self): return b"ok"
        def opener(request, timeout):
            requests.append(request)
            return Response()
        client = SecClient("Example contact@example.org", opener=opener, clock=lambda: 10, wait=waits.append)
        client.get("https://www.sec.gov/Archives/test")
        client.get("https://data.sec.gov/test")
        self.assertEqual(len(requests), 2)
        self.assertTrue(all(r.get_header("User-agent") == "Example contact@example.org" for r in requests))
        self.assertEqual(waits, [0.2])
        with self.assertRaises(ValueError): client.get("https://example.org/test")

    def test_429_retries_with_backoff_and_same_user_agent(self):
        requests, waits = [], []
        class Response:
            def __enter__(self): return self
            def __exit__(self, *args): pass
            def read(self): return b"ok"
        def opener(request, timeout):
            requests.append(request)
            if len(requests) == 1:
                raise HTTPError(request.full_url, 429, "rate limited", {}, None)
            return Response()
        client = SecClient("Example contact@example.org", opener=opener, clock=lambda: 10, wait=waits.append)
        self.assertEqual(client.get("https://www.sec.gov/Archives/test"), b"ok")
        self.assertEqual(len(requests), 2)
        self.assertGreaterEqual(max(waits), 1.0)
        self.assertTrue(all(r.get_header("User-agent") == "Example contact@example.org" for r in requests))

    def test_reads_only_named_env_value(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / ".env"
            path.write_text('OTHER=private\nSEC_USER_AGENT="Example contact@example.org"\n')
            self.assertEqual(load_user_agent(path), "Example contact@example.org")


if __name__ == "__main__": unittest.main()
