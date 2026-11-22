"""Tests for live_seeker using made-up data only. No network, no .env, no real filings."""
import copy
import json
import tempfile
import unittest
from datetime import datetime
from pathlib import Path

from evidence_registry import build_registry
from live_seeker import (FINAL_LINE, INTEGRATION_GAPS, SeekerInputError, assemble_report,
                         generate_report, load_factors, main, run)
from registry import Candidate, Evidence, Fact

AS_OF = "2026-03-01"
NOW = datetime(2026, 3, 1, 9, 30, 15, 123456)
FACTORS = {"window_days": 90, "factors": {
    "selling_pressure": {"direction": "lower", "threshold": -0.1, "weight": 1},
    "relative_size": {"direction": "lower", "threshold": 0.2, "weight": 1},
    "analyst_count": {"direction": "lower", "threshold": 5, "weight": 1}}}


def candidate(cik, name, *, parent="Parent One Inc", dist="2026-01-02", trading=(), listing=(), errors=()):
    record = {"cik": cik, "name": name, "distribution_date": None, "listing_evidence": list(listing),
              "trading_evidence": list(trading), "date_evidence": [], "registrations": [],
              "errors": list(errors), "limitations": []}
    if dist:
        record["date_evidence"] = [{"status": "completed", "date": dist, "filing": f"https://example.test/8k-{cik}",
                                    "section": "Item 2.01", "text": "The distribution was completed.",
                                    "candidate_link_verified": True}]
    if parent:
        record["parent_evidence"] = [{"name": parent, "status": "verified", "filing": f"https://example.test/10-{cik}",
                                      "section": "Summary", "text": "Parent named."}]
    return record


def checkpoint(*records, **overrides):
    data = {"index_start": "2025-03-01", "index_end": "2026-02-20", "as_of": AS_OF,
            "processed": len(records), "total": len(records), "candidates": list(records), "limitations": []}
    data.update(overrides)
    return data


def entry(**changes):
    data = {"ticker": "ALPH",
            "regular_way_evidence": {"status": "confirmed", "date": "2026-01-10",
                                     "filing": "https://example.test/exch-cert", "section": "Notice"},
            "closes": [{"date": "2026-01-05", "close": 50.0, "when_issued": True},
                       {"date": "2026-01-12", "close": 100.0},
                       {"date": "2026-02-27", "close": 80.0}],
            "spinoff_market_value": {"date": "2026-02-27", "market_value": 1e9, "source": "made-up source"},
            "parent_market_value": {"date": "2026-02-27", "market_value": 10e9, "source": "made-up source",
                                    "parent_name": "Parent One Inc"},
            "analyst_count": {"date": "2026-02-27", "count": 3, "unique_analysts": True, "source": "made-up source"}}
    data.update(changes)
    return data


def report(cp, market=None, config=None, start="2025-12-01", as_of=AS_OF):
    return generate_report(cp, config or FACTORS, market, start, as_of, NOW)["text"]


def section(text, title):
    body = text.split("## " + title + "\n", 1)[1]
    return body.split("\n## ", 1)[0]


class FirstAndLastLineTests(unittest.TestCase):
    def test_first_line_has_run_index_and_price_dates(self):
        text = report(checkpoint(candidate("1", "Alpha Spin Co")), {"entries": {"1": entry()}})
        self.assertEqual(text.splitlines()[0], "Run date: 2026-03-01 | Price date: 2026-02-27 | Index date: 2026-02-20")

    def test_final_line_is_exact(self):
        text = report(checkpoint(candidate("1", "Alpha Spin Co")))
        self.assertEqual(text.splitlines()[-1], FINAL_LINE)
        self.assertTrue(text.endswith("screens, not recommendations"))

    def test_price_and_index_dates_unavailable_when_unknown(self):
        text = report(checkpoint(candidate("1", "Alpha Spin Co"), index_end=None, index_start=None))
        self.assertEqual(text.splitlines()[0], "Run date: 2026-03-01 | Price date: not available | Index date: not available")


class RankingTests(unittest.TestCase):
    def test_full_data_ranks_with_points_and_dates(self):
        text = report(checkpoint(candidate("1", "Alpha Spin Co")), {"entries": {"1": entry()}})
        ranked = section(text, "Ranked names")
        self.assertIn("Alpha Spin Co | Parent One Inc", ranked)
        for expected in ("selling_pressure: 1.0", "relative_size: 1.0", "analyst_count: 1.0",
                         "total: 3.0", "80.0 on 2026-02-27", "window ends 2026-04-02"):
            self.assertIn(expected, ranked)

    def test_when_issued_close_is_never_the_first_price(self):
        text = report(checkpoint(candidate("1", "Alpha Spin Co")), {"entries": {"1": entry()}})
        evidence = section(text, "Evidence and measurement dates")
        self.assertIn("first close 2026-01-12 at 100.0", evidence)
        self.assertNotIn("2026-01-05", text)

    def test_only_when_issued_or_pre_regular_way_closes_leaves_unranked(self):
        market = {"entries": {"1": entry(closes=[{"date": "2026-01-05", "close": 50.0, "when_issued": True},
                                                 {"date": "2026-01-08", "close": 55.0}])}}
        text = report(checkpoint(candidate("1", "Alpha Spin Co")), market)
        self.assertNotIn("Alpha Spin Co", section(text, "Ranked names"))
        self.assertIn("selling_pressure", section(text, "Unranked"))

    def test_regular_way_evidence_without_filing_is_rejected(self):
        bad = entry(regular_way_evidence={"status": "confirmed", "date": "2026-01-10", "filing": "", "section": "Notice"})
        text = report(checkpoint(candidate("1", "Alpha Spin Co")), {"entries": {"1": bad}})
        self.assertNotIn("Alpha Spin Co", section(text, "Ranked names"))

    def test_missing_analyst_count_is_unranked_not_zero(self):
        item = entry()
        del item["analyst_count"]
        text = report(checkpoint(candidate("1", "Alpha Spin Co")), {"entries": {"1": item}})
        self.assertNotIn("Alpha Spin Co", section(text, "Ranked names"))
        unranked = section(text, "Unranked")
        self.assertIn("analyst_count: not available", unranked)
        self.assertIn("Missing factor data: analyst_count", unranked)

    def test_estimate_count_not_proven_unique_is_unavailable(self):
        item = entry(analyst_count={"date": "2026-02-27", "count": 3, "source": "made-up source"})
        text = report(checkpoint(candidate("1", "Alpha Spin Co")), {"entries": {"1": item}})
        self.assertIn("count not established as unique analysts", text)
        self.assertNotIn("Alpha Spin Co", section(text, "Ranked names"))

    def test_zero_analysts_needs_confirmation(self):
        item = entry(analyst_count={"date": "2026-02-27", "count": 0, "unique_analysts": True, "source": "s"})
        text = report(checkpoint(candidate("1", "Alpha Spin Co")), {"entries": {"1": item}})
        self.assertIn("zero count not confirmed", text)
        confirmed = entry(analyst_count={"date": "2026-02-27", "count": 0, "unique_analysts": True,
                                         "source": "s", "confirmed_zero": True})
        text = report(checkpoint(candidate("1", "Alpha Spin Co")), {"entries": {"1": confirmed}})
        self.assertIn("analyst_count: 1.0", section(text, "Ranked names"))

    def test_analyst_observation_after_run_date_unavailable(self):
        item = entry(analyst_count={"date": "2026-03-05", "count": 2, "unique_analysts": True, "source": "s"})
        text = report(checkpoint(candidate("1", "Alpha Spin Co")), {"entries": {"1": item}})
        self.assertIn("after the run date", text)

    def test_parent_market_value_must_match_registry_parent(self):
        item = entry()
        item["parent_market_value"]["parent_name"] = "Some Other Parent"
        text = report(checkpoint(candidate("1", "Alpha Spin Co")), {"entries": {"1": item}})
        self.assertIn("not tied to the registry parent name", text)
        self.assertNotIn("Alpha Spin Co", section(text, "Ranked names"))

    def test_market_values_on_different_dates_unavailable(self):
        item = entry()
        item["parent_market_value"]["date"] = "2026-02-26"
        text = report(checkpoint(candidate("1", "Alpha Spin Co")), {"entries": {"1": item}})
        self.assertIn("not observed on the same date", text)

    def test_no_market_snapshot_means_unranked_and_no_price_date(self):
        text = report(checkpoint(candidate("1", "Alpha Spin Co")))
        self.assertEqual(section(text, "Ranked names").strip(), "")
        self.assertIn("no market data supplied", text)
        self.assertIn("Price date: not available", text.splitlines()[0])

    def test_ranking_order_by_total_then_name(self):
        weak = entry(analyst_count={"date": "2026-02-27", "count": 9, "unique_analysts": True, "source": "s"})
        text = report(checkpoint(candidate("1", "Zeta Spin Co"), candidate("2", "Beta Spin Co")),
                      {"entries": {"1": entry(), "2": weak}})
        lines = [l for l in section(text, "Ranked names").splitlines() if l]
        self.assertTrue(lines[0].startswith("1. Zeta Spin Co"))
        self.assertTrue(lines[1].startswith("2. Beta Spin Co"))

    def test_zero_weight_removes_points_and_leaves_others(self):
        base = report(checkpoint(candidate("1", "Alpha Spin Co")), {"entries": {"1": entry()}})
        zeroed = copy.deepcopy(FACTORS)
        zeroed["factors"]["analyst_count"]["weight"] = 0
        changed = report(checkpoint(candidate("1", "Alpha Spin Co")), {"entries": {"1": entry()}}, zeroed)
        self.assertIn("analyst_count: 0.0", changed)
        self.assertIn("total: 2.0", changed)
        for same in ("selling_pressure: 1.0", "relative_size: 1.0"):
            self.assertIn(same, base)
            self.assertIn(same, changed)


class FactAvailabilityTests(unittest.TestCase):
    def test_unverified_parent_is_not_available(self):
        record = candidate("1", "Alpha Spin Co", parent=None)
        record["registrations"] = [{"index_filing": "x", "result": {"parent_candidates": [
            {"name": "Guess Parent Inc", "filing": "https://example.test/f", "section": "Cover", "status": "verified"}]}}]
        text = report(checkpoint(record), {"entries": {"1": entry()}})
        self.assertNotIn("Guess Parent Inc", text)
        self.assertIn("parent: not available", text)
        self.assertIn("relative_size: unavailable (parent not established", text)

    def test_expected_only_distribution_is_not_used(self):
        record = candidate("1", "Alpha Spin Co", dist=None)
        record["date_evidence"] = [{"status": "expected", "date": "2026-01-02", "filing": "f", "section": "s",
                                    "text": "Distribution is expected."}]
        text = report(checkpoint(record), {"entries": {"1": entry()}})
        self.assertIn("Alpha Spin Co", section(text, "Watch list"))
        self.assertNotIn("Alpha Spin Co", section(text, "Ranked names"))

    def test_registered_name_without_date_is_on_watch_list(self):
        text = report(checkpoint(candidate("1", "Waiting Co", dist=None, parent=None)))
        self.assertIn("Waiting Co | registered", section(text, "Watch list"))

    def test_trading_evidence_without_date_is_unranked_not_watch(self):
        trading = [{"form": "10-Q", "filed": "2026-02-10", "filing": "https://example.test/10q"}]
        text = report(checkpoint(candidate("1", "Trading Co", dist=None, parent=None, trading=trading)))
        self.assertNotIn("Trading Co", section(text, "Watch list"))
        self.assertIn("Trading Co", section(text, "Unranked"))
        self.assertIn("Distribution date not found", section(text, "Unranked"))

    def test_collection_errors_withhold_facts(self):
        text = report(checkpoint(candidate("1", "Alpha Spin Co", errors=["timeout"])), {"entries": {"1": entry()}})
        self.assertNotIn("Alpha Spin Co", section(text, "Ranked names"))
        self.assertIn("Alpha Spin Co", section(text, "Watch list"))

    def test_future_distribution_is_unranked_with_reason(self):
        text = report(checkpoint(candidate("1", "Future Co", dist="2026-03-01")), {"entries": {"1": entry()}})
        self.assertNotIn("Future Co", section(text, "Ranked names"))
        self.assertIn("on or after the run date", section(text, "Unranked"))

    def test_no_market_entry_for_cik_does_not_borrow_another(self):
        text = report(checkpoint(candidate("1", "Alpha Spin Co"), candidate("2", "Beta Spin Co")), {"entries": {"1": entry()}})
        ranked = section(text, "Ranked names")
        self.assertIn("Alpha Spin Co", ranked)
        self.assertNotIn("Beta Spin Co", ranked)


class WindowAndStartTests(unittest.TestCase):
    def test_distribution_before_start_not_ranked(self):
        text = report(checkpoint(candidate("1", "Old Co", dist="2025-06-01")), {"entries": {"1": entry()}}, start="2025-12-01")
        self.assertNotIn("Old Co", section(text, "Ranked names"))
        self.assertIn("1 name(s) distributed before the start date", text)

    def test_past_window_not_ranked(self):
        text = report(checkpoint(candidate("1", "Late Co", dist="2025-11-15")), {"entries": {"1": entry()}}, start="2025-11-01")
        self.assertNotIn("Late Co", section(text, "Ranked names"))
        self.assertIn("1 are past the 90-day window", text)

    def test_start_after_run_date_refused(self):
        with self.assertRaises(SeekerInputError):
            report(checkpoint(candidate("1", "A")), start="2026-03-02")

    def test_invalid_dates_refused(self):
        for start, as_of in (("2026/01/01", AS_OF), ("2026-01-01", "not-a-date"), ("", AS_OF)):
            with self.assertRaises(SeekerInputError):
                report(checkpoint(candidate("1", "A")), start=start, as_of=as_of)


class LimitationTests(unittest.TestCase):
    def test_every_integration_gap_is_listed(self):
        text = report(checkpoint(candidate("1", "Alpha Spin Co")), {"entries": {"1": entry()}})
        limits = section(text, "Limitations")
        for gap in INTEGRATION_GAPS:
            self.assertIn(gap, limits)
        for phrase in ("live EDGAR discovery", "WRDS", "live pricing", "page integration", "source verification"):
            self.assertIn(phrase, limits)

    def test_result_is_never_marked_complete(self):
        result = generate_report(checkpoint(candidate("1", "A")), FACTORS, None, "2025-12-01", AS_OF, NOW)
        self.assertIs(result["complete"], False)
        self.assertTrue(result["gaps"])

    def test_index_coverage_and_start_before_index_are_explicit(self):
        text = report(checkpoint(candidate("1", "A")), start="2025-01-01")
        limits = section(text, "Limitations")
        self.assertIn("Index coverage: filing dates 2025-03-01 to 2026-02-20", limits)
        self.assertIn("is before the index start", limits)

    def test_incomplete_collection_is_stated(self):
        text = report(checkpoint(candidate("1", "A"), total=110, processed=62))
        self.assertIn("processed 62 of 110", text)

    def test_stale_checkpoint_noted(self):
        text = report(checkpoint(candidate("1", "A"), as_of="2026-02-01"))
        self.assertIn("collected as of 2026-02-01", text)

    def test_registry_limitations_are_carried_over(self):
        text = report(checkpoint(candidate("1", "A"), limitations=["Made-up checkpoint caveat"]))
        self.assertIn("Made-up checkpoint caveat", text)
        self.assertIn("absent evidence never drops a name", text)

    def test_duplicate_and_missing_cik_are_counted(self):
        text = report(checkpoint(candidate("1", "A"), candidate("1", "A again"), {"name": "no cik"}))
        self.assertIn("2 checkpoint record(s) rejected", text)


class DroppedTests(unittest.TestCase):
    def _assemble(self, candidates):
        meta = {"index_start": "2025-03-01", "index_end": "2026-02-20", "processed": 1, "total": 1}
        rules = FACTORS["factors"]
        from datetime import date
        return assemble_report(candidates, {}, rules, 90, date(2026, 3, 1), date(2025, 12, 1), {}, meta, NOW)["text"]

    def test_exclusion_with_filing_is_listed_with_reason_and_filing(self):
        dropped = Candidate("9", "Fund Co")
        dropped.exclusion = Fact("registered investment company", Evidence("https://example.test/form10", "Cover"))
        text = self._assemble([dropped])
        row = section(text, "Dropped")
        self.assertIn("Fund Co | registered investment company | filing: https://example.test/form10 (Cover)", row)

    def test_later_distribution_evidence_overrides_exclusion(self):
        both = Candidate("9", "Revived Co")
        both.exclusion = Fact("no information statement", Evidence("f1", "s1"))
        both.later_distribution = Fact("2026-01-02", Evidence("f2", "s2"))
        text = self._assemble([both])
        self.assertNotIn("Revived Co", section(text, "Dropped"))


class FactorFileTests(unittest.TestCase):
    def test_valid_factors_load(self):
        rules, window = load_factors(FACTORS)
        self.assertEqual(window, 90)
        self.assertEqual(set(rules), {"selling_pressure", "relative_size", "analyst_count"})

    def test_invalid_factor_files_refused(self):
        def with_factors(**fields):
            config = copy.deepcopy(FACTORS)
            config.update(fields)
            return config
        bad = [[], {"factors": FACTORS["factors"]}, with_factors(window_days=-1), with_factors(window_days=True),
               with_factors(factors={}), with_factors(factors={"made_up": {"direction": "lower", "threshold": 1, "weight": 1}}),
               with_factors(factors={"analyst_count": {"direction": "sideways", "threshold": 1, "weight": 1}}),
               with_factors(factors={"analyst_count": {"direction": "lower", "threshold": 1, "weight": -1}}),
               with_factors(factors={"analyst_count": {"direction": "lower", "weight": 1}}),
               with_factors(factors={"analyst_count": {"direction": "lower", "threshold": 1, "weight": 0}})]
        for config in bad:
            with self.assertRaises(SeekerInputError, msg=str(config)):
                load_factors(config)

    def test_bad_checkpoint_refused(self):
        for bad in ({}, {"candidates": "x"}, checkpoint(index_end="2026-04-01"),
                    checkpoint(index_start="2026-02-21"), checkpoint(index_end="bad")):
            with self.assertRaises(SeekerInputError, msg=str(bad)):
                report(bad)

    def test_bad_market_snapshot_refused(self):
        with self.assertRaises(SeekerInputError):
            report(checkpoint(candidate("1", "A")), market=["not", "an", "object"])

    def test_malformed_market_entries_are_unavailable_not_crashes(self):
        for bad in ("text", None, {"closes": "x", "ticker": 5}, {"analyst_count": "3"}):
            text = report(checkpoint(candidate("1", "A")), {"entries": {"1": bad}})
            self.assertNotIn("1. A ", text)


class RunAndFileTests(unittest.TestCase):
    def setUp(self):
        self.dir = tempfile.TemporaryDirectory()
        self.root = Path(self.dir.name)
        self.cp = self.root / "checkpoint.json"
        self.factors = self.root / "factors.json"
        self.market = self.root / "market.json"
        self.cp.write_text(json.dumps(checkpoint(candidate("1", "Alpha Spin Co"))))
        self.factors.write_text(json.dumps(FACTORS))
        self.market.write_text(json.dumps({"entries": {"1": entry()}}))

    def tearDown(self):
        self.dir.cleanup()

    def test_saves_timestamped_report_with_correct_lines(self):
        result = run(self.cp, self.factors, "2025-12-01", self.root / "out", market_path=self.market, as_of=AS_OF, now=NOW)
        path = Path(result["report_path"])
        self.assertEqual(path.name, "seeker_report_20260301_093015_123456.md")
        text = path.read_text(encoding="utf-8")
        self.assertEqual(text.splitlines()[0], "Run date: 2026-03-01 | Price date: 2026-02-27 | Index date: 2026-02-20")
        self.assertEqual(text.splitlines()[-1], FINAL_LINE)
        self.assertFalse(list((self.root / "out").glob("*.tmp")))
        self.assertIn("Report generated: 2026-03-01T09:30:15", text)

    def test_two_runs_do_not_overwrite_each_other(self):
        first = run(self.cp, self.factors, "2025-12-01", self.root / "out", as_of=AS_OF, now=NOW)
        later = datetime(2026, 3, 1, 9, 30, 16)
        second = run(self.cp, self.factors, "2025-12-01", self.root / "out", as_of=AS_OF, now=later)
        self.assertNotEqual(first["report_path"], second["report_path"])

    def test_missing_or_invalid_files_refused_and_no_report_written(self):
        out = self.root / "out"
        with self.assertRaises(SeekerInputError):
            run(self.root / "nope.json", self.factors, "2025-12-01", out, as_of=AS_OF, now=NOW)
        self.factors.write_text("{not json")
        with self.assertRaises(SeekerInputError):
            run(self.cp, self.factors, "2025-12-01", out, as_of=AS_OF, now=NOW)
        self.assertFalse(out.exists() and list(out.glob("*.md")))

    def test_inputs_are_not_mutated(self):
        cp, market = checkpoint(candidate("1", "Alpha Spin Co")), {"entries": {"1": entry()}}
        before = copy.deepcopy((cp, market, FACTORS))
        generate_report(cp, FACTORS, market, "2025-12-01", AS_OF, NOW)
        self.assertEqual((cp, market, FACTORS), before)

    def test_cli_returns_zero_and_reports_incomplete(self):
        code = main(["--checkpoint", str(self.cp), "--factors", str(self.factors), "--market", str(self.market),
                     "--start", "2025-12-01", "--as-of", AS_OF, "--output-dir", str(self.root / "cli")])
        self.assertEqual(code, 0)
        self.assertEqual(len(list((self.root / "cli").glob("seeker_report_*.md"))), 1)

    def test_cli_refuses_bad_start(self):
        code = main(["--checkpoint", str(self.cp), "--factors", str(self.factors),
                     "--start", "2027-01-01", "--as-of", AS_OF, "--output-dir", str(self.root / "cli")])
        self.assertEqual(code, 2)

    def test_registry_is_built_from_checkpoint_only(self):
        built = build_registry(checkpoint(candidate("1", "Alpha Spin Co")))
        facts = built["candidates"][0].as_record()["facts"]
        self.assertIsNone(facts["parent_cik"])
        self.assertIsNone(facts["ratio"])
        self.assertIsNone(facts["record_date"])


if __name__ == "__main__":
    unittest.main()
