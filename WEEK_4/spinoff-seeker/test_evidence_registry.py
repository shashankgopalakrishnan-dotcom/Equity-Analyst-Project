"""Tests for evidence_registry using made-up data only."""
import json
import tempfile
import unittest
from pathlib import Path

from evidence_registry import build_registry, write_registry
from registry import FIELDS


def date_item(day="2031-03-05", status="completed", filing="https://x.test/a.htm", section="filing text", text=None):
    default = "The distribution was completed on March 5, 2031." if status == "completed" else "The distribution is expected to be completed."
    return {"date": day, "status": status, "filing": filing, "section": section, "text": text or default, "candidate_link_verified": True}


def parent_item(name="Alpha Widgets Inc.", status="needs verification"):
    return {"name": name, "filing": "https://x.test/f10.htm", "section": "filing text", "status": status, "text": "x"}


def record(cik="0000000001", name="Newco Inc.", dates=(), parents=(), errors=(), explicit=None, statement=None):
    rec = {"cik": cik, "name": name, "date_evidence": list(dates), "errors": list(errors),
           "registrations": [{"index_filing": "idx", "result": {
               "date_evidence": list(dates), "parent_candidates": list(parents),
               "information_statement_found": statement, "errors": []}}]}
    if explicit is not None:
        rec["parent_evidence"] = explicit
    return rec


def build(*records):
    return build_registry({"as_of": "2031-04-01", "candidates": list(records)})


def only(built):
    return built["candidates"][0], built["report"]["entries"][0]


class RegistryIntegrationTests(unittest.TestCase):
    def test_unlinked_completed_event_does_not_become_distribution_fact(self):
        evidence = date_item()
        evidence.pop("candidate_link_verified")
        cand, entry = only(build(record(dates=[evidence])))
        self.assertIsNone(cand.as_record()["facts"]["distribution_date"])
        self.assertEqual(entry["unresolved"]["distribution_date"]["reason"], "candidate_link_unverified")

    def test_verified_facts_have_exact_provenance(self):
        cand, entry = only(build(record(dates=[date_item()],
                                        explicit=[parent_item(status="verified")])))
        rec = cand.as_record()
        self.assertEqual(rec["facts"]["distribution_date"],
                         {"value": "2031-03-05", "filing": "https://x.test/a.htm", "section": "filing text"})
        self.assertEqual(rec["facts"]["parent"]["value"], "Alpha Widgets Inc.")
        self.assertEqual(rec["facts"]["parent"]["filing"], "https://x.test/f10.htm")
        self.assertEqual(set(entry["resolved"]), {"parent", "distribution_date"})

    def test_duplicate_evidence_in_top_level_and_registration_is_not_a_conflict(self):
        cand, _ = only(build(record(dates=[date_item()])))
        self.assertEqual(cand.as_record()["facts"]["distribution_date"]["value"], "2031-03-05")

    def test_always_null_fields_and_no_exclusion(self):
        cand, entry = only(build(record(dates=[date_item()], explicit=[parent_item(status="verified")])))
        rec = cand.as_record()
        for field in ("parent_cik", "ratio", "record_date"):
            self.assertIsNone(rec["facts"][field])
            self.assertIn(field, entry["unresolved"])
        self.assertEqual(rec["disposition"], "unresolved")
        self.assertIsNone(rec["drop_reason"])

    def test_planned_only_date_stays_null(self):
        cand, entry = only(build(record(dates=[date_item(status="expected", day="2031-06-01")])))
        self.assertIsNone(cand.as_record()["facts"]["distribution_date"])
        self.assertEqual(entry["unresolved"]["distribution_date"]["reason"], "expected_only")

    def test_planned_date_ignored_beside_completed(self):
        cand, _ = only(build(record(dates=[date_item(status="expected", day="2031-06-01"), date_item()])))
        self.assertEqual(cand.as_record()["facts"]["distribution_date"]["value"], "2031-03-05")

    def test_conflicting_completed_dates_stay_null(self):
        cand, entry = only(build(record(dates=[date_item(), date_item(day="2031-03-06", filing="https://x.test/b.htm")])))
        self.assertIsNone(cand.as_record()["facts"]["distribution_date"])
        self.assertEqual(entry["unresolved"]["distribution_date"]["reason"], "conflicting_dates")

    def test_missing_evidence_stays_null_and_unresolved(self):
        cand, entry = only(build(record()))
        rec = cand.as_record()
        self.assertTrue(all(rec["facts"][f] is None for f in FIELDS))
        self.assertEqual(rec["disposition"], "unresolved")
        self.assertEqual(entry["unresolved"]["distribution_date"]["reason"], "no_evidence")
        self.assertEqual(entry["resolved"], [])
        self.assertIsNone(entry["information_statement_found"])

    def test_reader_parent_names_are_never_promoted(self):
        cand, entry = only(build(record(parents=[parent_item(status="verified")])))
        self.assertIsNone(cand.as_record()["facts"]["parent"])
        self.assertEqual(entry["unresolved"]["parent"]["reason"], "needs_verification")

    def test_conflicting_verified_parents_stay_null(self):
        cand, entry = only(build(record(explicit=[parent_item(status="verified"),
                                                  parent_item(name="Beta Corp", status="verified")])))
        self.assertIsNone(cand.as_record()["facts"]["parent"])
        self.assertEqual(entry["unresolved"]["parent"]["reason"], "conflicting_names")

    def test_collection_errors_withhold_all_facts(self):
        cand, entry = only(build(record(dates=[date_item()], explicit=[parent_item(status="verified")],
                                        errors=[{"filing": "u", "error_type": "OSError"}])))
        self.assertTrue(all(v is None for v in cand.as_record()["facts"].values()))
        self.assertEqual(entry["unresolved"]["distribution_date"]["reason"], "incomplete_collection")
        self.assertEqual(entry["collection_errors"][0]["error_type"], "OSError")

    def test_missing_name_is_not_invented(self):
        cand, _ = only(build(record(name=None)))
        self.assertEqual(cand.name, "not available")

    def test_bad_and_duplicate_records_are_reported_not_registered(self):
        built = build({"name": "No Cik"}, record(cik="1"), record(cik="1"))
        self.assertEqual(len(built["candidates"]), 1)
        self.assertEqual([r["reason"] for r in built["report"]["rejected"]], ["missing_cik", "duplicate_cik"])

    def test_report_never_claims_complete(self):
        report = build(record())["report"]
        self.assertIs(report["complete"], False)
        self.assertTrue(report["limitations"])

    def test_write_registry_persists_records_and_report(self):
        with tempfile.TemporaryDirectory() as tmp:
            reg, rep = Path(tmp) / "r" / "registry.json", Path(tmp) / "r" / "report.json"
            write_registry({"candidates": [record(dates=[date_item()])]}, reg, rep)
            saved = json.loads(reg.read_text(encoding="utf-8"))
            self.assertEqual(saved[0]["facts"]["distribution_date"]["value"], "2031-03-05")
            self.assertIsNone(saved[0]["facts"]["ratio"])
            self.assertIn("entries", json.loads(rep.read_text(encoding="utf-8")))


class ExclusionWiringTests(unittest.TestCase):
    FUND = {"filing": "https://x.test/f10.htm", "section": "Cover", "text": "elected to be regulated as a business development company"}

    def test_explicit_fund_evidence_drops_with_reason_and_filing(self):
        rec = record(); rec["fund_evidence"] = [self.FUND]
        cand, _ = only(build(rec))
        out = cand.as_record()
        self.assertEqual(out["disposition"], "dropped")
        self.assertEqual((out["drop_reason"]["value"], out["drop_reason"]["filing"], out["drop_reason"]["section"]),
                         ("fund", "https://x.test/f10.htm", "Cover"))

    def test_no_fund_evidence_means_not_dropped(self):
        cand, _ = only(build(record()))
        self.assertEqual(cand.as_record()["disposition"], "unresolved")

    def test_later_distribution_keeps_a_fund_flagged_name(self):
        rec = record(dates=[date_item()]); rec["fund_evidence"] = [self.FUND]
        cand, _ = only(build(rec))
        self.assertNotEqual(cand.as_record()["disposition"], "dropped")


if __name__ == "__main__":
    unittest.main()
