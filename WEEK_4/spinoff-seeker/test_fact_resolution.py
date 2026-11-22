"""Tests for fact_resolution using made-up data only."""
import unittest

from fact_resolution import apply_to_candidate, resolve_facts
from registry import Candidate, Evidence, FIELDS, Fact


def date_item(day="2031-03-05", status="completed", filing="8-K-A", section="Item 2.01", text=None):
    return {"date": day, "status": status, "filing": filing, "section": section,
            "text": text if text is not None else "The distribution was completed."}


def name_item(name="Alpha Widgets Inc.", filing="EX-99.1", section="Summary", status="verified"):
    return {"name": name, "filing": filing, "section": section, "status": status, "text": "x"}


class DistributionDateTests(unittest.TestCase):
    def test_single_completed_date_becomes_fact_with_source(self):
        r = resolve_facts([date_item()])
        fact = r["facts"]["distribution_date"]
        self.assertEqual(fact.value, "2031-03-05")
        self.assertEqual((fact.evidence.filing, fact.evidence.section), ("8-K-A", "Item 2.01"))

    def test_expected_date_never_becomes_fact(self):
        r = resolve_facts([date_item(status="expected", text="The distribution is expected to be completed.")])
        self.assertNotIn("distribution_date", r["facts"])
        self.assertEqual(r["unresolved"]["distribution_date"]["reason"], "expected_only")

    def test_expected_is_ignored_beside_completed(self):
        r = resolve_facts([date_item(day="2031-02-01", status="expected", text="planned"), date_item()])
        self.assertEqual(r["facts"]["distribution_date"].value, "2031-03-05")
        self.assertEqual(len(r["notes"]["distribution_date"]["ignored_expected"]), 1)

    def test_conflicting_completed_dates_stay_unresolved(self):
        r = resolve_facts([date_item(), date_item(day="2031-03-06", filing="10-Q")])
        self.assertNotIn("distribution_date", r["facts"])
        info = r["unresolved"]["distribution_date"]
        self.assertEqual(info["reason"], "conflicting_dates")
        self.assertEqual(len(info["candidates"]), 2)

    def test_same_date_in_two_filings_resolves_and_keeps_both_sources(self):
        r = resolve_facts([date_item(filing="10-Q", section="Note 1"), date_item()])
        fact = r["facts"]["distribution_date"]
        self.assertEqual((fact.evidence.filing, fact.evidence.section), ("10-Q", "Note 1"))
        self.assertEqual(r["notes"]["distribution_date"]["other_sources"], [("8-K-A", "Item 2.01")])

    def test_missing_source_or_bad_date_stays_unresolved(self):
        self.assertEqual(resolve_facts([date_item(section="  ")])["unresolved"]["distribution_date"]["reason"], "missing_source")
        self.assertEqual(resolve_facts([date_item(day="2031-13-40")])["unresolved"]["distribution_date"]["reason"], "incomplete_evidence")
        self.assertEqual(resolve_facts([date_item(day=None)])["unresolved"]["distribution_date"]["reason"], "incomplete_evidence")

    def test_completed_status_with_expectation_wording_is_ambiguous(self):
        r = resolve_facts([date_item(text="The distribution is completed once approval is expected.")])
        self.assertEqual(r["unresolved"]["distribution_date"]["reason"], "ambiguous_wording")

    def test_unknown_status_and_no_evidence(self):
        self.assertEqual(resolve_facts([date_item(status="maybe")])["unresolved"]["distribution_date"]["reason"], "unrecognized_status")
        self.assertEqual(resolve_facts(None)["unresolved"]["distribution_date"]["reason"], "no_evidence")
        self.assertEqual(resolve_facts([])["unresolved"]["distribution_date"]["reason"], "no_evidence")


class ParentTests(unittest.TestCase):
    def test_unverified_parent_remains_unresolved(self):
        result = resolve_facts(parent_evidence=[name_item(status="needs verification")])
        self.assertNotIn("parent", result["facts"])
        self.assertEqual(result["unresolved"]["parent"]["reason"], "needs_verification")

    def test_single_name_becomes_fact_with_source(self):
        fact = resolve_facts(parent_evidence=[name_item()])["facts"]["parent"]
        self.assertEqual(fact.value, "Alpha Widgets Inc.")
        self.assertEqual((fact.evidence.filing, fact.evidence.section), ("EX-99.1", "Summary"))

    def test_formatting_variants_are_the_same_name(self):
        r = resolve_facts(parent_evidence=[name_item("Alpha Widgets Inc."), name_item("ALPHA  WIDGETS INC", filing="10-K")])
        self.assertIn("parent", r["facts"])

    def test_conflicting_names_stay_unresolved(self):
        r = resolve_facts(parent_evidence=[name_item(), name_item("Beta Gadgets Corp.", filing="10-K")])
        self.assertNotIn("parent", r["facts"])
        self.assertEqual(r["unresolved"]["parent"]["reason"], "conflicting_names")

    def test_blank_name_missing_source_and_bad_status(self):
        self.assertEqual(resolve_facts(parent_evidence=[name_item(name=" ")])["unresolved"]["parent"]["reason"], "incomplete_evidence")
        self.assertEqual(resolve_facts(parent_evidence=[name_item(filing="")])["unresolved"]["parent"]["reason"], "missing_source")
        self.assertEqual(resolve_facts(parent_evidence=[name_item(status="rumor")])["unresolved"]["parent"]["reason"], "unrecognized_status")


class RegistryIntegrationTests(unittest.TestCase):
    def test_every_field_is_fact_or_unresolved_never_both(self):
        r = resolve_facts([date_item()], [name_item()])
        for name in FIELDS:
            self.assertNotEqual(name in r["facts"], name in r["unresolved"], name)
        for name in ("parent_cik", "ratio", "record_date"):
            self.assertEqual(r["unresolved"][name]["reason"], "no_evidence_reader")

    def test_missing_fields_stay_null_in_record(self):
        c = Candidate("0000000001", "Made Up Spinco")
        apply_to_candidate(c, resolve_facts([date_item()], [name_item()]))
        rec = c.as_record()["facts"]
        self.assertEqual(rec["distribution_date"], {"value": "2031-03-05", "filing": "8-K-A", "section": "Item 2.01"})
        for name in ("parent_cik", "ratio", "record_date"):
            self.assertIsNone(rec[name])

    def test_unresolved_adds_nothing_to_candidate(self):
        c = Candidate("0000000001", "Made Up Spinco")
        apply_to_candidate(c, resolve_facts([date_item(status="expected", text="expected")]))
        self.assertEqual(c.facts, {})

    def test_existing_different_value_is_not_overwritten(self):
        c = Candidate("0000000001", "Made Up Spinco")
        c.add_fact("distribution_date", Fact("2030-01-01", Evidence("F", "S")))
        skipped = apply_to_candidate(c, resolve_facts([date_item()]))
        self.assertEqual(c.facts["distribution_date"].value, "2030-01-01")
        self.assertEqual(skipped["distribution_date"], {"existing": "2030-01-01", "proposed": "2031-03-05"})


if __name__ == "__main__":
    unittest.main()
