"""Tests for distribution_pass using made-up data and a fake client. No network."""
import copy
import unittest

from distribution_pass import run_distribution_pass

URL = "https://www.sec.gov/Archives/edgar/data/500/000050026000001/new8k.txt"
URL2 = "https://www.sec.gov/Archives/edgar/data/500/000050026000002/new8k2.txt"
TEXT = ("Item 1.01 Entry into a Material Definitive Agreement. Completion of Separation of Newco Inc. from Oldco Inc. "
        "On March 2, 2026 (the “Distribution Date”), the previously-announced separation of Newco Inc. from Oldco Inc. "
        "was completed. Item 9.01 Financial Statements and Exhibits.")


class FakeClient:
    def __init__(self, pages):
        self.pages, self.calls = pages, []

    def get(self, url):
        self.calls.append(url)
        page = self.pages[url]
        if isinstance(page, Exception):
            raise page
        return page.encode("utf-8")


def row(url, filed, form="8-K", cik="500"):
    return {"cik": cik, "name": "Newco Inc.", "form": form, "filed": filed, "filing_url": url}


def record(cik="500", name="Newco Inc.", parents=(), errors=()):
    return {"cik": cik, "name": name, "distribution_date": None, "listing_evidence": [], "trading_evidence": [],
            "date_evidence": [], "errors": list(errors), "limitations": [],
            "registrations": [{"index_filing": "https://example.test/f10", "result": {
                "information_statement_found": True, "date_evidence": [], "errors": [],
                "parent_candidates": list(parents)}}]}


def checkpoint(*records):
    return {"index_start": "2025-11-22", "index_end": "2026-11-22", "as_of": "2026-11-22",
            "processed": len(records), "total": len(records), "candidates": list(records), "limitations": []}


class DistributionPassTests(unittest.TestCase):
    def test_own_8k_adds_linked_completed_evidence_and_verified_parent(self):
        client = FakeClient({URL: TEXT})
        out = run_distribution_pass(client, checkpoint(record()), [row(URL, "2026-03-04")])
        item = out["candidates"][0]["date_evidence"][0]
        self.assertEqual((item["date"], item["status"], item["candidate_link_verified"]), ("2026-03-02", "completed", True))
        self.assertEqual(item["filing"], URL)
        self.assertEqual(item["section"], "Item 1.01")
        parent = out["candidates"][0]["parent_evidence"]
        self.assertEqual(len(parent), 1)
        self.assertEqual((parent[0]["name"], parent[0]["status"]), ("Oldco Inc.", "verified"))
        self.assertEqual(parent[0]["filing"], URL)

    def test_input_checkpoint_is_not_changed(self):
        original = checkpoint(record())
        snapshot = copy.deepcopy(original)
        run_distribution_pass(FakeClient({URL: TEXT}), original, [row(URL, "2026-03-04")])
        self.assertEqual(original, snapshot)

    def test_candidate_without_8k_rows_is_unchanged_and_not_fetched(self):
        client = FakeClient({})
        out = run_distribution_pass(client, checkpoint(record()), [row(URL, "2026-03-04", cik="999")])
        self.assertEqual(out["candidates"][0]["date_evidence"], [])
        self.assertNotIn("parent_evidence", out["candidates"][0])
        self.assertEqual(client.calls, [])

    def test_fetch_error_is_recorded_and_other_filings_still_read(self):
        client = FakeClient({URL: OSError("boom"), URL2: TEXT})
        out = run_distribution_pass(client, checkpoint(record()), [row(URL, "2026-03-03"), row(URL2, "2026-03-04")])
        cand = out["candidates"][0]
        self.assertEqual(len(cand["date_evidence"]), 1)
        self.assertEqual(cand["errors"], [{"filing": URL, "error_type": "OSError"}])

    def test_form_10_parent_that_disagrees_blocks_verified_parent(self):
        parents = [{"name": "Different Holdings Inc.", "filing": "https://example.test/f10", "section": "filing text",
                    "text": "x", "status": "needs verification"}]
        out = run_distribution_pass(FakeClient({URL: TEXT}), checkpoint(record(parents=parents)), [row(URL, "2026-03-04")])
        self.assertNotIn("parent_evidence", out["candidates"][0])
        self.assertEqual(len(out["candidates"][0]["date_evidence"]), 1)

    def test_form_10_parent_that_agrees_with_short_name_is_accepted(self):
        parents = [{"name": "Oldco Corporation", "filing": "https://example.test/f10", "section": "filing text",
                    "text": "x", "status": "needs verification"}]
        out = run_distribution_pass(FakeClient({URL: TEXT}), checkpoint(record(parents=parents)), [row(URL, "2026-03-04")])
        self.assertEqual(out["candidates"][0]["parent_evidence"][0]["name"], "Oldco Inc.")

    def test_two_parent_names_in_filings_are_not_verified(self):
        other = TEXT.replace("Oldco Inc.", "Another Corp.")
        out = run_distribution_pass(FakeClient({URL: TEXT, URL2: other}), checkpoint(record()),
                                    [row(URL, "2026-03-04"), row(URL2, "2026-03-04")])
        self.assertNotIn("parent_evidence", out["candidates"][0])

    def test_running_twice_does_not_duplicate_evidence(self):
        once = run_distribution_pass(FakeClient({URL: TEXT}), checkpoint(record()), [row(URL, "2026-03-04")])
        twice = run_distribution_pass(FakeClient({URL: TEXT}), once, [row(URL, "2026-03-04")])
        self.assertEqual(len(twice["candidates"][0]["date_evidence"]), len(once["candidates"][0]["date_evidence"]))

    def test_only_8k_forms_are_read(self):
        client = FakeClient({URL: TEXT})
        run_distribution_pass(client, checkpoint(record()), [row(URL, "2026-03-04", form="10-Q")])
        self.assertEqual(client.calls, [])

    def test_metadata_counts(self):
        out = run_distribution_pass(FakeClient({URL: TEXT}), checkpoint(record(), record(cik="600")),
                                    [row(URL, "2026-03-04")])
        meta = out["distribution_pass"]
        self.assertEqual((meta["candidates_checked"], meta["filings_read"], meta["filings_failed"]), (2, 1, 0))


if __name__ == "__main__":
    unittest.main()
