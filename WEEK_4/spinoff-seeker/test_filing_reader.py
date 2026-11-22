import json
import unittest
from unittest.mock import patch
from filing_reader import read_filing_folder


class FilingReaderTests(unittest.TestCase):
    def test_skip_redundant_complete_submission_when_individual_html_exists(self):
        folder = "https://www.sec.gov/Archives/edgar/data/1/abc/"
        class Client:
            def __init__(self): self.urls = []
            def get(self, url):
                self.urls.append(url)
                if url.endswith("/index.json"):
                    return b'{"directory":{"item":[{"name":"0000000001-25-000001.txt"},{"name":"statement.htm"}]}}'
                return b"<html>Information Statement</html>"
        client = Client()
        result = read_filing_folder(client, folder + "index.json")
        self.assertFalse(any(url.endswith(".txt") for url in client.urls))
        self.assertEqual(len(result["skipped_documents"]), 1)
        self.assertTrue(result["information_statement_found"])

    def test_text_only_folder_is_not_skipped(self):
        folder = "https://www.sec.gov/Archives/edgar/data/1/abc/"
        class Client:
            def __init__(self): self.urls = []
            def get(self, url):
                self.urls.append(url)
                if url.endswith("/index.json"):
                    return b'{"directory":{"item":[{"name":"0000000001-25-000001.txt"}]}}'
                return b"Information Statement"
        client = Client()
        result = read_filing_folder(client, folder + "index.json")
        self.assertTrue(any(url.endswith(".txt") for url in client.urls))
        self.assertEqual(result["skipped_documents"], [])
    def test_nonstandard_html_declarations_do_not_stop_filing_read(self):
        folder = "https://www.sec.gov/Archives/edgar/data/1/abc/"
        class Client:
            def get(self, url):
                if url.endswith("/index.json"): return b'{"directory":{"item":[{"name":"statement.htm"}]}}'
                return b'<![if some-vendor-tag]>Information Statement<![endif]><p>Text</p>'
        result = read_filing_folder(Client(), folder + "index.json")
        self.assertTrue(result["information_statement_found"])
        self.assertEqual(result["errors"], [])
    def test_reads_folder_and_keeps_planned_date_as_evidence(self):
        folder = "https://www.sec.gov/Archives/edgar/data/1/000000000125123456/"
        index = {"directory": {"item": [{"name": "statement.htm"}]}}
        class Client:
            def get(self, url):
                if url.endswith("/index.json"): return json.dumps(index).encode()
                if url.endswith("/statement.htm"):
                    return b"<html><title>Information Statement</title><p>The distribution is expected to be completed on January 2, 2025.</p></html>"
                raise ValueError("Unexpected URL")
        result = read_filing_folder(Client(), folder + "index.json")
        self.assertTrue(result["information_statement_found"])
        self.assertEqual(result["date_evidence"][0]["status"], "expected")
        self.assertEqual(result["date_evidence"][0]["filing"], folder + "statement.htm")
        self.assertEqual(result["errors"], [])

    def test_failed_document_does_not_prove_no_statement(self):
        class Client:
            def get(self, url):
                if url.endswith("/index.json"):
                    return b'{"directory":{"item":[{"name":"missing.htm"}]}}'
                raise OSError("unavailable")
        result = read_filing_folder(Client(), "https://www.sec.gov/Archives/edgar/data/1/abc/index.json")
        self.assertIsNone(result["information_statement_found"])
        self.assertEqual(len(result["errors"]), 1)

    def test_no_documents_is_unresolved(self):
        class Client:
            def get(self, url): return b'{"directory":{"item":[]}}'
        result = read_filing_folder(Client(), "https://www.sec.gov/Archives/edgar/data/1/abc/index.json")
        self.assertIsNone(result["information_statement_found"])

    def test_malformed_html_is_recorded_without_aborting_folder(self):
        class Client:
            def get(self, url):
                if url.endswith("/index.json"): return b'{"directory":{"item":[{"name":"bad.htm"}]}}'
                return b"malformed"
        with patch("filing_reader.TextParser.feed", side_effect=NotImplementedError("parser detail")):
            result = read_filing_folder(Client(), "https://www.sec.gov/Archives/edgar/data/1/abc/index.json")
        self.assertEqual(result["errors"][0]["error_type"], "NotImplementedError")
        self.assertIsNone(result["information_statement_found"])


if __name__ == "__main__": unittest.main()
