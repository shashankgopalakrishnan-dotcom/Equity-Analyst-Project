"""Unit tests for exclusion_reader using made-up data only.

Tests every exclusion rule, the later-filing exception, missing evidence,
and pure function guarantees. Never names a real company.
"""
from __future__ import annotations

import copy
import sys
import unittest
from pathlib import Path

_PKG_DIR = Path(__file__).resolve().parent
if str(_PKG_DIR) not in sys.path:
    sys.path.insert(0, str(_PKG_DIR))

try:
    from .exclusion_reader import (
        ExclusionDecision,
        check_exclusion,
        evaluate_exclusion,
        read_exclusion,
    )
except ImportError:
    from exclusion_reader import (
        ExclusionDecision,
        check_exclusion,
        evaluate_exclusion,
        read_exclusion,
    )


def _make_candidate(
    cik="0000000001",
    name="Entity Alpha",
    registrations=None,
    date_evidence=None,
    information_statement_found=False,
    fund_evidence=None,
    re_registration_evidence=None,
    later_distribution_evidence=None,
):
    record = {
        "cik": cik,
        "name": name,
        "registrations": list(registrations or []),
        "date_evidence": list(date_evidence or []),
    }
    if information_statement_found is not None:
        record["information_statement_found"] = information_statement_found
    if fund_evidence is not None:
        record["fund_evidence"] = fund_evidence
    if re_registration_evidence is not None:
        record["re_registration_evidence"] = re_registration_evidence
    if later_distribution_evidence is not None:
        record["later_distribution_evidence"] = later_distribution_evidence
    return record


class TestExclusionReader(unittest.TestCase):
    def test_fund_dropped_from_investment_company_registration_form(self):
        reg = {
            "form": "N-2",
            "index_filing": "https://example.test/edgar/data/1/n2.htm",
            "section": "Cover",
        }
        candidate = _make_candidate(registrations=[reg])
        decision = read_exclusion(candidate)
        self.assertEqual(decision["decision"], "dropped")
        self.assertTrue(decision["dropped"])
        self.assertEqual(decision["reason"], "fund")
        self.assertEqual(decision["filing"], "https://example.test/edgar/data/1/n2.htm")
        self.assertEqual(decision["section"], "Cover")
        self.assertFalse(decision["exception_applied"])

    def test_fund_dropped_from_explicit_fund_evidence_key(self):
        evidence = {
            "filing": "https://example.test/edgar/data/2/f10.htm",
            "section": "Item 1",
            "text": "The issuer is a registered investment company under the Investment Company Act of 1940.",
        }
        candidate = _make_candidate(fund_evidence=evidence)
        decision = read_exclusion(candidate)
        self.assertEqual(decision.decision, "dropped")
        self.assertTrue(decision.dropped)
        self.assertEqual(decision.reason, "fund")
        self.assertEqual(decision.filing, "https://example.test/edgar/data/2/f10.htm")
        self.assertEqual(decision.section, "Item 1")

    def test_fund_dropped_from_registration_result_text(self):
        reg = {
            "index_filing": "https://example.test/edgar/data/3/f10.htm",
            "result": {
                "text": "The registrant operates as a business development company.",
                "section": "General Description",
            },
        }
        candidate = _make_candidate(registrations=[reg], information_statement_found=True)
        decision = read_exclusion(candidate)
        self.assertEqual(decision["decision"], "dropped")
        self.assertEqual(decision["reason"], "fund")
        self.assertEqual(decision["filing"], "https://example.test/edgar/data/3/f10.htm")
        self.assertEqual(decision["section"], "General Description")

    def test_fund_not_dropped_from_name_alone_without_filing_evidence(self):
        # Name contains 'Fund', but no explicit filing evidence exists
        candidate = _make_candidate(
            name="Alpha Capital Credit Solutions Fund",
            registrations=[],
        )
        decision = read_exclusion(candidate)
        self.assertEqual(decision["decision"], "not dropped")
        self.assertFalse(decision["dropped"])
        self.assertEqual(decision["reason"], "unestablished, not dropped")
        self.assertIsNone(decision["filing"])
        self.assertIsNone(decision["section"])

    def test_form_10_not_dropped_when_information_statement_found_is_none(self):
        # None means "not found by the reader", which does not prove absence.
        reg = {
            "index_filing": "https://example.test/edgar/data/4/form10.htm",
            "section": "Exhibits",
            "result": {"information_statement_found": None},
        }
        candidate = _make_candidate(registrations=[reg], information_statement_found=None)
        decision = read_exclusion(candidate)
        self.assertEqual(decision["decision"], "not dropped")
        self.assertFalse(decision["dropped"])
        self.assertEqual(decision["reason"], "unestablished, not dropped")
        self.assertIsNone(decision["filing"])

    def test_fund_text_match_needs_whole_word_fund(self):
        evidence = {"filing": "https://example.test/edgar/data/4/f10.htm", "section": "Risk Factors",
                    "text": "Customers may request a refund. Fundamental analysis is not used."}
        decision = read_exclusion(_make_candidate(fund_evidence=evidence))
        self.assertEqual(decision["decision"], "not dropped")
        whole = dict(evidence, text="The registrant is a private credit fund.")
        self.assertEqual(read_exclusion(_make_candidate(fund_evidence=whole))["reason"], "fund")

    def test_form_10_dropped_when_information_statement_found_is_false(self):
        reg = {
            "index_filing": "https://example.test/edgar/data/5/form10.htm",
            "section": "Exhibits",
            "result": {"information_statement_found": False},
        }
        candidate = _make_candidate(registrations=[reg], information_statement_found=False)
        decision = read_exclusion(candidate)
        self.assertEqual(decision["decision"], "dropped")
        self.assertEqual(decision["reason"], "no information statement")
        self.assertEqual(decision["filing"], "https://example.test/edgar/data/5/form10.htm")
        self.assertEqual(decision["section"], "Exhibits")

    def test_form_10_not_dropped_when_information_statement_found_is_true(self):
        reg = {
            "index_filing": "https://example.test/edgar/data/6/form10.htm",
            "section": "Exhibits",
            "result": {"information_statement_found": True},
        }
        candidate = _make_candidate(registrations=[reg], information_statement_found=True)
        decision = read_exclusion(candidate)
        self.assertEqual(decision["decision"], "not dropped")
        self.assertFalse(decision["dropped"])
        self.assertEqual(decision["reason"], "unestablished, not dropped")

    def test_candidate_without_form_10_not_dropped_for_missing_information_statement(self):
        # Candidate has no registration filings at all
        candidate = _make_candidate(registrations=[])
        decision = read_exclusion(candidate)
        self.assertEqual(decision["decision"], "not dropped")
        self.assertFalse(decision["dropped"])
        self.assertEqual(decision["reason"], "unestablished, not dropped")

    def test_re_registration_dropped_from_explicit_filing_text(self):
        evidence = {
            "filing": "https://example.test/edgar/data/7/f10.htm",
            "section": "Plan of Distribution",
            "text": "The company is registering shares it already has issued and outstanding.",
        }
        candidate = _make_candidate(
            information_statement_found=True,
            re_registration_evidence=evidence,
        )
        decision = read_exclusion(candidate)
        self.assertEqual(decision["decision"], "dropped")
        self.assertTrue(decision["dropped"])
        self.assertEqual(decision["reason"], "already-existing shares")
        self.assertEqual(decision["filing"], "https://example.test/edgar/data/7/f10.htm")
        self.assertEqual(decision["section"], "Plan of Distribution")

    def test_later_filing_exception_overrides_form_10_exclusion_when_verified(self):
        reg = {
            "index_filing": "https://example.test/edgar/data/8/form10.htm",
            "section": "Exhibits",
        }
        later_dist = {
            "filing": "https://example.test/edgar/data/8/form8k.htm",
            "section": "Item 2.01",
            "status": "completed",
            "text": "The parent completed the distribution of the business on March 5, 2026.",
            "candidate_link_verified": True,
        }
        candidate = _make_candidate(
            registrations=[reg],
            information_statement_found=False,
            later_distribution_evidence=later_dist,
        )
        decision = read_exclusion(candidate)
        self.assertEqual(decision["decision"], "not dropped")
        self.assertFalse(decision["dropped"])
        self.assertTrue(decision["exception_applied"])
        self.assertEqual(decision["filing"], "https://example.test/edgar/data/8/form8k.htm")
        self.assertEqual(decision["section"], "Item 2.01")
        self.assertIn("exception", decision["reason"])

    def test_later_filing_exception_overrides_fund_exclusion_when_verified(self):
        reg = {
            "form": "N-2",
            "index_filing": "https://example.test/edgar/data/9/n2.htm",
            "section": "Cover",
        }
        date_item = {
            "filing": "https://example.test/edgar/data/9/parent8k.htm",
            "section": "Item 2.01",
            "status": "completed",
            "text": "The parent completed the spin-off distribution.",
            "candidate_link_verified": True,
        }
        candidate = _make_candidate(
            registrations=[reg],
            date_evidence=[date_item],
        )
        decision = read_exclusion(candidate)
        self.assertEqual(decision["decision"], "not dropped")
        self.assertFalse(decision["dropped"])
        self.assertTrue(decision["exception_applied"])
        self.assertEqual(decision["filing"], "https://example.test/edgar/data/9/parent8k.htm")

    def test_later_filing_exception_fails_when_candidate_link_unverified(self):
        reg = {
            "index_filing": "https://example.test/edgar/data/10/form10.htm",
            "section": "Exhibits",
        }
        later_dist = {
            "filing": "https://example.test/edgar/data/10/form8k.htm",
            "section": "Item 2.01",
            "status": "completed",
            "text": "The distribution was completed.",
            "candidate_link_verified": False,
        }
        candidate = _make_candidate(
            registrations=[reg],
            information_statement_found=False,
            later_distribution_evidence=later_dist,
        )
        decision = read_exclusion(candidate)
        self.assertEqual(decision["decision"], "dropped")
        self.assertTrue(decision["dropped"])
        self.assertEqual(decision["reason"], "no information statement")
        self.assertFalse(decision["exception_applied"])

    def test_later_filing_exception_fails_when_candidate_link_flag_missing(self):
        reg = {
            "index_filing": "https://example.test/edgar/data/11/form10.htm",
            "section": "Exhibits",
        }
        later_dist = {
            "filing": "https://example.test/edgar/data/11/form8k.htm",
            "section": "Item 2.01",
            "status": "completed",
            "text": "The distribution was completed.",
        }
        candidate = _make_candidate(
            registrations=[reg],
            information_statement_found=False,
            later_distribution_evidence=later_dist,
        )
        decision = read_exclusion(candidate)
        self.assertEqual(decision["decision"], "dropped")
        self.assertTrue(decision["dropped"])
        self.assertFalse(decision["exception_applied"])

    def test_missing_evidence_returns_unestablished_not_dropped(self):
        candidate = _make_candidate()
        decision = read_exclusion(candidate)
        self.assertEqual(decision["decision"], "not dropped")
        self.assertFalse(decision["dropped"])
        self.assertEqual(decision["reason"], "unestablished, not dropped")
        self.assertIsNone(decision["filing"])
        self.assertIsNone(decision["section"])
        self.assertFalse(decision["exception_applied"])

    def test_pure_function_does_not_mutate_input_record(self):
        candidate = _make_candidate(
            registrations=[{"index_filing": "https://example.test/f10.htm", "section": "Cover"}],
            information_statement_found=False,
        )
        original = copy.deepcopy(candidate)
        decision = read_exclusion(candidate)
        self.assertEqual(candidate, original)
        self.assertEqual(decision["decision"], "dropped")

    def test_aliases_return_identical_decision(self):
        candidate = _make_candidate(
            registrations=[{"index_filing": "https://example.test/f10.htm", "section": "Cover"}],
            information_statement_found=False,
        )
        d1 = read_exclusion(candidate)
        d2 = evaluate_exclusion(candidate)
        d3 = check_exclusion(candidate)
        self.assertEqual(d1, d2)
        self.assertEqual(d2, d3)


if __name__ == "__main__":
    unittest.main()
