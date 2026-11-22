"""Tests for fund_pass using made-up text and a fake client. No network."""
import copy
import unittest

from fund_pass import fund_evidence_from_text, run_fund_pass

URL = "https://www.sec.gov/Archives/edgar/data/700/000070026000001/f10.txt"
FUND_TEXT = "The Company has elected to be regulated as a business development company under the Investment Company Act of 1940. It is otherwise a plain sentence."
CLOSED = "Newco is a non-diversified, closed-end management investment company."
SPIN_TEXT = "We will not be required to register under the Investment Company Act of 1940. Our competitors include many firms."


class FakeClient:
    def __init__(self, pages):
        self.pages, self.calls = pages, []

    def get(self, url):
        self.calls.append(url)
        page = self.pages[url]
        if isinstance(page, Exception):
            raise page
        return page.encode("utf-8")


def record(cik="700", dates=(), urls=(URL,)):
    return {"cik": cik, "name": "Newco", "date_evidence": list(dates), "errors": [],
            "registrations": [{"index_filing": u, "result": {"information_statement_found": None}} for u in urls]}


def cp(*records):
    return {"candidates": list(records)}


class TextTests(unittest.TestCase):
    def test_bdc_election_sentence_is_evidence(self):
        found = fund_evidence_from_text(FUND_TEXT, URL)
        self.assertEqual(len(found), 1)
        self.assertEqual((found[0]["filing"], found[0]["fund"]), (URL, True))
        self.assertIn("business development company", found[0]["text"])

    def test_closed_end_investment_company_is_evidence(self):
        self.assertEqual(len(fund_evidence_from_text(CLOSED, URL)), 1)

    def test_investment_company_act_mention_alone_is_not_evidence(self):
        self.assertEqual(fund_evidence_from_text(SPIN_TEXT, URL), [])

    def test_name_alone_is_not_evidence(self):
        self.assertEqual(fund_evidence_from_text("Lending Fund LLC files this form.", URL), [])

    def test_requires_filing(self):
        with self.assertRaises(ValueError):
            fund_evidence_from_text(FUND_TEXT, "")

    def test_hypothetical_sentences_are_not_evidence(self):
        for text in ("In the future, the General Partner may register the Fund as a closed-end investment company.",
                     "If we do not remain a BDC, we might be regulated as a closed-end investment company.",
                     "Affiliates manage investment companies that are registered closed-end investment companies.",
                     "The adviser has received an exemptive order permitting closed-end investment company co-investment."):
            self.assertEqual(fund_evidence_from_text(text, URL), [], text)

    def test_intends_to_elect_is_still_evidence(self):
        self.assertEqual(len(fund_evidence_from_text(
            "We are a newly-organized, non-diversified, closed-end management investment company that intends to elect to be regulated as a business development company.", URL)), 1)


class PassTests(unittest.TestCase):
    def test_adds_fund_evidence(self):
        out = run_fund_pass(FakeClient({URL: FUND_TEXT}), cp(record()))
        self.assertEqual(len(out["candidates"][0]["fund_evidence"]), 1)
        self.assertEqual(out["fund_pass"]["filings_read"], 1)

    def test_plain_spinoff_gets_no_evidence(self):
        out = run_fund_pass(FakeClient({URL: SPIN_TEXT}), cp(record()))
        self.assertNotIn("fund_evidence", out["candidates"][0])

    def test_input_not_mutated(self):
        original = cp(record()); snap = copy.deepcopy(original)
        run_fund_pass(FakeClient({URL: FUND_TEXT}), original)
        self.assertEqual(original, snap)

    def test_candidate_with_completed_distribution_is_not_read(self):
        done = [{"date": "2026-01-02", "status": "completed", "candidate_link_verified": True, "filing": "f", "section": "s", "text": "t"}]
        client = FakeClient({})
        run_fund_pass(client, cp(record(dates=done)))
        self.assertEqual(client.calls, [])

    def test_fetch_error_recorded_not_guessed(self):
        out = run_fund_pass(FakeClient({URL: OSError("x")}), cp(record()))
        self.assertNotIn("fund_evidence", out["candidates"][0])
        self.assertEqual(out["candidates"][0]["errors"], [{"filing": URL, "error_type": "OSError"}])
        self.assertEqual(out["fund_pass"]["filings_failed"], 1)

    def test_rerun_does_not_duplicate(self):
        once = run_fund_pass(FakeClient({URL: FUND_TEXT}), cp(record()))
        twice = run_fund_pass(FakeClient({URL: FUND_TEXT}), once)
        self.assertEqual(len(twice["candidates"][0]["fund_evidence"]), 1)
        self.assertEqual(twice["candidates"][0]["errors"], [])


if __name__ == "__main__":
    unittest.main()
