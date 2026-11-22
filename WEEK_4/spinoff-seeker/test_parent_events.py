import unittest
from parent_events import collect_parent_events


class ParentEventsTests(unittest.TestCase):
    def test_reads_parent_8k_folder_but_keeps_unlinked_evidence_unverified(self):
        parent = {"value": "12", "filing": "form10", "section": "cover"}
        rows = [{"form": "8-K", "filed": "2025-01-03", "filing": "https://www.sec.gov/Archives/edgar/data/12/000000001225000001/event.htm"}]
        calls = []
        def reader(client, url):
            calls.append(url)
            return {"date_evidence": [{"date": "2025-01-02", "status": "completed"}]}
        result = collect_parent_events(None, parent, "2025-02-01", list_events=lambda *_: rows, read_folder=reader)
        self.assertEqual(calls, ["https://www.sec.gov/Archives/edgar/data/12/000000001225000001/index.json"])
        self.assertEqual(result[0]["status"], "needs candidate linkage")

    def test_unsourced_parent_cik_is_not_used(self):
        with self.assertRaises(ValueError):
            collect_parent_events(None, {"value": "12"}, "2025-02-01")


if __name__ == "__main__": unittest.main()
