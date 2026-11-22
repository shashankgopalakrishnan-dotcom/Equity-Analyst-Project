"""Fail-closed orchestrator for the Lab 06 spinoff seeker (offline, snapshot-driven).

NOT A COMPLETE SEEKER. It joins existing components over files the caller
supplies; it performs no discovery, no network access and never reads .env:

  collected evidence checkpoint (evidence_scan output)
      -> evidence_registry.build_registry (filing-backed facts only)
  user-authored factors.json -> scoring rules + window
  optional market snapshot (closes, regular-way evidence, market values,
      analyst counts) -> price_adapter / measures
  -> snapshot_screen.screen -> report.make_report -> timestamped file

Fail-closed rules:
  * Bad dates, bad factors, bad/missing files raise SeekerInputError; no report.
  * A fact not established by filing evidence is shown as "not available".
    Nothing (parent, CIK, distribution date, ticker, regular-way date, price,
    market value, analyst count) is guessed or defaulted.
  * A name missing any weighted measurement is listed as unranked, never zero.
  * When-issued closes are never used; a first price needs filing-backed
    regular-way evidence.
  * Analyst counts count only when the observation says they are unique
    analysts (an I/B/E/S estimate count is not that).
  * The report always lists every known integration gap, and the result always
    carries complete=False.

Market snapshot format (JSON, keyed by registrant CIK string):
  {"entries": {"<cik>": {
      "ticker": "...",
      "regular_way_evidence": {"status": "confirmed", "date": "YYYY-MM-DD",
                               "filing": "...", "section": "..."},
      "closes": [{"date": "YYYY-MM-DD", "close": 12.3, "when_issued": false}],
      "spinoff_market_value": {"date": "...", "market_value": 1.0, "source": "..."},
      "parent_market_value": {"date": "...", "market_value": 1.0, "source": "...",
                              "parent_name": "..."},
      "analyst_count": {"date": "...", "count": 3, "unique_analysts": true,
                        "source": "...", "confirmed_zero": false}}}}
"""
from __future__ import annotations

import argparse
import json
import re
import sys
from datetime import date, datetime
from math import isfinite
from pathlib import Path

from evidence_registry import build_registry
from measures import price_change, relative_size
from price_adapter import first_post_distribution_close
from report import make_report
from scoring import score_candidate
from seeker_core import stage as seeker_stage
from snapshot_screen import screen

FINAL_LINE = "screens, not recommendations"
KNOWN_MEASURES = ("selling_pressure", "relative_size", "analyst_count")

# Every report lists these. They are real, current gaps, not boilerplate.
INTEGRATION_GAPS = (
    "Not done: live EDGAR discovery. This run reads only the supplied evidence checkpoint, so coverage equals that checkpoint.",
    "Not done: WRDS. No WRDS connection or entitlement is used; market values and analyst counts come only from the supplied market snapshot.",
    "Not done: live pricing. The LSEG closes reader is not called here; closes come only from the supplied snapshot, and no exchange official-close check was made.",
    "Not done: page integration. No start-date input or report output exists on the existing page.",
    "Not done: source verification. Parent names, regular-way evidence, market values and analyst counts in the supplied files were not checked against their sources here.",
    "Not done: exclusion review. No evidence reader finds funds, Forms 10 without information statements or re-registrations, so an empty dropped list does not mean none exist.",
    "Not established: parent CIK, distribution ratio and record date have no evidence reader and are always unavailable.",
    "Analyst coverage is accepted only when the observation states unique analysts; an estimate count alone is treated as unavailable.",
    "Zero-weight rerun and the full-rule live run are not performed by this module.",
)


class SeekerInputError(ValueError):
    """Raised instead of producing a report from unusable input."""


# ---------------------------------------------------------------- helpers
def _day(value):
    if not isinstance(value, str):
        return None
    try:
        return date.fromisoformat(value)
    except ValueError:
        return None


def _require_day(value, label):
    day = _day(value)
    if day is None:
        raise SeekerInputError(f"{label} must be an ISO date (YYYY-MM-DD)")
    return day


def _norm(name):
    return re.sub(r"\s+", " ", re.sub(r"[.,]", "", name)).strip().casefold()


def _text(value):
    return value.strip() if isinstance(value, str) else ""


def _load_json(path, label):
    try:
        return json.loads(Path(path).read_text(encoding="utf-8"))
    except (OSError, ValueError) as exc:
        raise SeekerInputError(f"{label} could not be read as JSON: {path}") from exc


def load_factors(config):
    """Validate the user-authored factors config. Returns (rules, window_days)."""
    if not isinstance(config, dict):
        raise SeekerInputError("factors file must contain a JSON object")
    window = config.get("window_days")
    if not isinstance(window, int) or isinstance(window, bool) or window < 0:
        raise SeekerInputError("window_days must be a nonnegative integer in the factors file")
    rules = config.get("factors")
    if not isinstance(rules, dict) or not rules:
        raise SeekerInputError("factors file needs a nonempty 'factors' object")
    unknown = [name for name in rules if name not in KNOWN_MEASURES]
    if unknown:
        raise SeekerInputError("no measurement exists for factor(s): " + ", ".join(sorted(unknown)))
    try:
        score_candidate(rules, {})  # validates direction, threshold, weight
    except ValueError as exc:
        raise SeekerInputError(str(exc)) from exc
    if all(float(rule["weight"]) == 0 for rule in rules.values()):
        raise SeekerInputError("at least one factor weight must be above zero")
    return rules, window


def _check_checkpoint(checkpoint, as_of):
    if not isinstance(checkpoint, dict) or not isinstance(checkpoint.get("candidates"), list):
        raise SeekerInputError("checkpoint must be an object with a 'candidates' list")
    start, end = checkpoint.get("index_start"), checkpoint.get("index_end")
    start_day = _require_day(start, "checkpoint index_start") if start is not None else None
    end_day = _require_day(end, "checkpoint index_end") if end is not None else None
    if end_day and end_day > as_of:
        raise SeekerInputError("checkpoint index_end is after the run date")
    if start_day and end_day and start_day > end_day:
        raise SeekerInputError("checkpoint index_start is after index_end")
    return start_day, end_day


# ------------------------------------------------------------ measurements
def _usable_closes(entry):
    rows = []
    raw_rows = entry.get("closes")
    for raw in raw_rows if isinstance(raw_rows, list) else []:
        if not isinstance(raw, dict) or raw.get("when_issued") is True:
            continue  # a when-issued close is never a usable price
        day = _day(raw.get("date"))
        try:
            close = float(raw.get("close"))
        except (TypeError, ValueError):
            continue
        if day is None or not isfinite(close) or close <= 0:
            continue
        rows.append({"date": day.isoformat(), "close": close})
    return rows


def _selling_pressure(entry, distribution, as_of):
    ticker = _text(entry.get("ticker"))
    if not ticker:
        return None, "ticker not supplied"
    rows = _usable_closes(entry)

    def reader(_ticker, start, end):
        return [dict(r) for r in rows if start <= date.fromisoformat(r["date"]) <= end]

    evidence = entry.get("regular_way_evidence")
    first = first_post_distribution_close(reader, ticker, distribution, as_of,
                                          evidence if isinstance(evidence, dict) else None)
    if first is None:
        return None, "no regular-way close after distribution (needs filing-backed regular-way evidence)"
    later = [r for r in rows if first["date"] <= r["date"] <= as_of.isoformat()]
    change = price_change(first, max(later, key=lambda r: r["date"]))
    if change is None:
        return None, "price change could not be computed from dated closes"
    change["regular_way_evidence"] = first["regular_way_evidence"]
    return change, None


def _relative_size(entry, parent_name, as_of):
    if not parent_name:
        return None, "parent not established from filings"
    child, owner = entry.get("spinoff_market_value"), entry.get("parent_market_value")
    if not isinstance(child, dict) or not isinstance(owner, dict):
        return None, "spinoff and parent market values not both supplied"
    for item in (child, owner):
        day = _day(item.get("date"))
        if not _text(item.get("source")):
            return None, "market value has no source"
        if day is None or day > as_of:
            return None, "market value observation missing or after the run date"
    if _norm(_text(owner.get("parent_name"))) != _norm(parent_name):
        return None, "parent market value is not tied to the registry parent name"
    result = relative_size(child, owner)
    if result is None:
        return None, "market values missing, nonpositive, or not observed on the same date"
    return result, None


def _analyst_count(entry, as_of):
    obs = entry.get("analyst_count")
    if not isinstance(obs, dict):
        return None, "analyst coverage not supplied"
    day = _day(obs.get("date"))
    count = obs.get("count")
    if not _text(obs.get("source")):
        return None, "analyst observation has no source"
    if day is None or day > as_of:
        return None, "analyst observation date missing or after the run date"
    if obs.get("unique_analysts") is not True:
        return None, "count not established as unique analysts"
    if not isinstance(count, int) or isinstance(count, bool) or count < 0:
        return None, "analyst count invalid"
    if count == 0 and obs.get("confirmed_zero") is not True:
        return None, "zero count not confirmed (missing coverage is not zero)"
    return {"value": count, "date": day.isoformat(), "source": obs["source"].strip()}, None


def _measure(entry, parent_name, distribution, as_of):
    """Return (values, details, unavailable) for one candidate."""
    values, details, unavailable = {}, {}, {}
    if not isinstance(entry, dict):
        reason = "no market data supplied for this registrant"
        return values, details, {name: reason for name in KNOWN_MEASURES}
    for name, call in (("selling_pressure", lambda: _selling_pressure(entry, distribution, as_of)),
                       ("relative_size", lambda: _relative_size(entry, parent_name, as_of)),
                       ("analyst_count", lambda: _analyst_count(entry, as_of))):
        result, reason = call()
        if result is None:
            unavailable[name] = reason
        else:
            values[name], details[name] = result["value"], result
    return values, details, unavailable


# --------------------------------------------------------------- assembly
def _has_trading_evidence(raw, index_start, as_of):
    """Filing in the index window that implies trading. Not proof of a new spinoff."""
    if index_start is None:
        return False
    for item in raw.get("trading_evidence") or []:
        filed = _day(item.get("filed")) if isinstance(item, dict) else None
        if filed and index_start <= filed <= as_of:
            return True
    return False


def _fact(record, name):
    fact = record["facts"].get(name)
    return fact if fact else None


def _note_lines(row):
    lines = []
    for name in ("parent", "distribution_date"):
        fact = row["sources"].get(name)
        shown = f"{fact['value']} [{fact['filing']}; {fact['section']}]" if fact else "not available"
        lines.append(f"  - {name}: {shown}")
    for name, detail in row.get("details", {}).items():
        if name == "selling_pressure":
            ev = detail["regular_way_evidence"]
            lines.append(f"  - selling_pressure: first close {detail['from_date']} at {detail['first_close']} -> "
                         f"latest close {detail['to_date']} at {detail['last_close']} "
                         f"(change {detail['value']:.2%}); regular-way from {ev['date']} per {ev['filing']}; {ev['section']}")
        elif name == "relative_size":
            lines.append(f"  - relative_size: {detail['value']:.4f} on {detail['date']} "
                         f"(spinoff {detail['spinoff_market_value']}, parent {detail['parent_market_value']})")
        elif name == "analyst_count":
            lines.append(f"  - analyst_count: {detail['value']} unique analysts on {detail['date']} (source: {detail['source']})")
    for name, reason in row.get("unavailable", {}).items():
        lines.append(f"  - {name}: unavailable ({reason})")
    return lines


def assemble_report(candidates, raw_records, rules, window_days, as_of, start, market, meta, now):
    """Pure assembly over registry Candidate objects. Returns a result dict."""
    entries = market.get("entries") if isinstance(market, dict) else None
    entries = entries if isinstance(entries, dict) else {}
    index_start = _day(meta.get("index_start"))
    dropped, watch, early_unranked, to_screen = [], [], [], []
    no_date = 0
    for candidate in candidates:
        record = candidate.as_record()
        if record["disposition"] == "dropped":
            reason = record["drop_reason"] or {}
            if reason.get("value") and reason.get("filing"):
                dropped.append({"name": record["name"], "reason": reason["value"],
                                "filing": f"{reason['filing']} ({reason.get('section', '')})"})
            else:
                early_unranked.append({"name": record["name"], "reason": "missing exclusion evidence"})
            continue
        raw = raw_records.get(record["cik"], {})
        parent_fact, dist_fact = _fact(record, "parent"), _fact(record, "distribution_date")
        parent = parent_fact["value"] if parent_fact else None
        dist = dist_fact["value"] if dist_fact else None
        stage_name, _ = seeker_stage(as_of, _day(dist), window_days,
                                     trading=_has_trading_evidence(raw, index_start, as_of),
                                     listing=bool(raw.get("listing_evidence")))
        row = {"cik": record["cik"], "name": record["name"], "parent": parent,
               "distribution_date": dist, "stage": stage_name,
               "sources": {"parent": parent_fact, "distribution_date": dist_fact},
               "values": {}, "details": {}, "unavailable": {}}
        if dist is None:
            no_date += 1
            if stage_name in ("registered", "listing approved"):
                watch.append(row)
            else:
                row["reason"] = "Distribution date not found; only trading evidence exists"
                early_unranked.append(row)
            continue
        values, details, unavailable = _measure(entries.get(record["cik"]), parent, _day(dist), as_of)
        row.update(values=values, details=details, unavailable=unavailable)
        if "selling_pressure" in details:
            row["price"], row["price_date"] = details["selling_pressure"]["last_close"], details["selling_pressure"]["to_date"]
        to_screen.append(row)

    result = screen(to_screen, rules, as_of.isoformat(), window_days, start_date=start.isoformat())
    unranked = list(early_unranked)
    for row in result["unranked"]:
        if row.get("unavailable"):
            row["reason"] = f"{row.get('reason', '')} ({'; '.join(f'{k}: {v}' for k, v in row['unavailable'].items())})"
        unranked.append(row)
    for row in result["future"]:
        row["reason"] = "Distribution date is on or after the run date; completed status needs review"
        unranked.append(row)

    priced = [r["price_date"] for r in result["ranked"] + unranked if r.get("price_date")]
    price_date = max(priced) if priced else None
    index_end = meta.get("index_end")

    limitations = list(INTEGRATION_GAPS)
    limitations.append("Index coverage: filing dates " + f"{meta.get('index_start') or 'not available'} to {index_end or 'not available'}. "
                       "Registrations filed before the index start can distribute later and are not seen; no complete universe is claimed.")
    if index_start is None or start < index_start:
        limitations.append(f"Start date {start.isoformat()} is before the index start; distributions "
                           "from the gap before the index start cannot be found.")
    if meta.get("checkpoint_as_of") and meta["checkpoint_as_of"] != as_of.isoformat():
        limitations.append(f"Evidence checkpoint was collected as of {meta['checkpoint_as_of']}, not the run date.")
    if meta.get("processed") != meta.get("total") or meta.get("total") is None:
        limitations.append(f"Evidence collection incomplete or unknown: processed {meta.get('processed')} of {meta.get('total')} index registrants.")
    if meta.get("rejected"):
        limitations.append(f"{meta['rejected']} checkpoint record(s) rejected (missing or duplicate CIK).")
    limitations.append(f"{no_date} registry name(s) have no established completed distribution date and cannot be checked against the start date or ranked.")
    limitations.append(f"{len(result['before_start'])} name(s) distributed before the start date; {len(result['past_window'])} are past the {window_days}-day window; neither group is ranked.")
    limitations.extend(meta.get("limitations") or [])

    evidence = [f"Report generated: {now.isoformat(timespec='seconds')}",
                f"Screen: start {start.isoformat()}, window {window_days} days after distribution, run date {as_of.isoformat()}"]
    for row in result["ranked"] + unranked:
        if row.get("distribution_date"):
            evidence.append(f"- {row['name']} (CIK {row['cik']}), stage: {row['stage']}")
            evidence.extend(_note_lines(row))
    text = make_report(as_of.isoformat(), price_date, index_end, result["ranked"], watch, dropped, unranked, limitations)
    marker = "\n\n## Limitations\n"
    at = text.index(marker)
    text = text[:at] + "\n\n## Evidence and measurement dates\n" + "\n".join(evidence) + text[at:]
    return {"text": text, "complete": False, "gaps": list(INTEGRATION_GAPS),
            "counts": {"ranked": len(result["ranked"]), "unranked": len(unranked), "watch": len(watch),
                       "dropped": len(dropped), "past_window": len(result["past_window"]),
                       "before_start": len(result["before_start"])}}


def generate_report(checkpoint, config, market, start_date, as_of_date, now=None):
    """Validate everything, then assemble. Raises SeekerInputError on bad input."""
    now = now or datetime.now()
    as_of = _require_day(as_of_date, "run date")
    start = _require_day(start_date, "start date")
    if start > as_of:
        raise SeekerInputError("start date must not be after the run date")
    rules, window_days = load_factors(config)
    index_start, index_end = _check_checkpoint(checkpoint, as_of)
    if market is not None and not isinstance(market, dict):
        raise SeekerInputError("market snapshot must be a JSON object")
    built = build_registry(checkpoint)
    raw = {}
    for record in checkpoint["candidates"]:
        if isinstance(record, dict) and isinstance(record.get("cik"), (str, int)) and str(record["cik"]).strip():
            raw.setdefault(str(record["cik"]).strip(), record)
    meta = {"index_start": checkpoint.get("index_start"), "index_end": checkpoint.get("index_end"),
            "checkpoint_as_of": checkpoint.get("as_of"), "processed": checkpoint.get("processed"),
            "total": checkpoint.get("total"), "rejected": len(built["report"]["rejected"]),
            "limitations": built["report"]["limitations"]}
    return assemble_report(built["candidates"], raw, rules, window_days, as_of, start, market or {}, meta, now)


def run(checkpoint_path, factors_path, start_date, output_dir, *, market_path=None, as_of=None, now=None):
    """Read supplied files, save the timestamped report, return the result dict."""
    now = now or datetime.now()
    checkpoint = _load_json(checkpoint_path, "checkpoint")
    config = _load_json(factors_path, "factors file")
    market = _load_json(market_path, "market snapshot") if market_path else None
    result = generate_report(checkpoint, config, market, start_date, as_of or date.today().isoformat(), now)
    out = Path(output_dir)
    out.mkdir(parents=True, exist_ok=True)
    path = out / f"seeker_report_{now.strftime('%Y%m%d_%H%M%S_%f')}.md"
    temporary = path.with_name(path.name + ".tmp")
    temporary.write_text(result["text"], encoding="utf-8")  # no trailing newline: final line is exact
    temporary.replace(path)
    result["report_path"] = str(path)
    return result


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    parser.add_argument("--checkpoint", required=True, help="evidence_scan checkpoint JSON")
    parser.add_argument("--factors", required=True, help="user-authored factors.json")
    parser.add_argument("--market", help="optional market snapshot JSON (closes, market values, analyst counts)")
    parser.add_argument("--start", required=True, help="start date YYYY-MM-DD")
    parser.add_argument("--as-of", default=None, help="run date YYYY-MM-DD (default: today)")
    parser.add_argument("--output-dir", required=True)
    args = parser.parse_args(argv)
    try:
        result = run(args.checkpoint, args.factors, args.start, args.output_dir,
                     market_path=args.market, as_of=args.as_of)
    except SeekerInputError as exc:
        print(f"refused: {exc}", file=sys.stderr)
        return 2
    print(result["report_path"])
    print("INCOMPLETE: " + str(len(result["gaps"])) + " integration gaps listed in the report")
    return 0


if __name__ == "__main__":
    sys.exit(main())
