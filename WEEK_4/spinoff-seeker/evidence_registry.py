"""Turn a collected evidence checkpoint into persisted Candidate registry records.

Input is the JSON written by evidence_scan.scan_evidence (or the same dict).
This module only routes evidence already in the checkpoint through
fact_resolution; it reads no filings, uses no network, and invents nothing.

Conservative rules:

* distribution_date / parent become facts only as fact_resolution allows
  (one unambiguous completed date; one verified parent name).
* Parent names found by the filing reader are "needs verification" and are
  never promoted here. Only items listed under a candidate's explicit
  "parent_evidence" key (supplied by a separate verification step) can be
  "verified". A "verified" claim inside registration results is downgraded.
* If the candidate has any collection errors, nothing is promoted: an unread
  document might contradict the evidence we do have.
* parent_cik, ratio, record_date always stay null. No exclusion is ever
  recorded (no evidence reader exists), so disposition is always "unresolved".
* The candidate name is the collector's registrant name, copied unchanged.
"""
from __future__ import annotations

import json
from pathlib import Path

try:  # package import, then flat import when run from this folder
    from .fact_resolution import apply_to_candidate, resolve_facts
    from .registry import Candidate, Evidence, Fact, FIELDS, save_registry
    from .exclusion_reader import read_exclusion
except ImportError:  # pragma: no cover - depends on how tests are launched
    from fact_resolution import apply_to_candidate, resolve_facts
    from registry import Candidate, Evidence, Fact, FIELDS, save_registry
    from exclusion_reader import read_exclusion

LIMITATIONS = (
    "Registry holds only facts resolved from collected filing evidence; null means not established.",
    "A name is dropped only on explicit exclusion evidence with a filing and section; absent evidence never drops a name, and no name is called complete.",
    "parent_cik, ratio and record_date have no evidence reader and are always null.",
)


def load_checkpoint(path):
    return json.loads(Path(path).read_text(encoding="utf-8"))


def _dedupe(items):
    seen, out = set(), []
    for item in items:
        key = json.dumps(item, sort_keys=True, default=str)
        if key not in seen:
            seen.add(key)
            out.append(item)
    return out


def _raw_parent_candidates(record):
    """Reader-found names; always downgraded to unverified."""
    found = []
    for registration in record.get("registrations") or []:
        result = registration.get("result") if isinstance(registration, dict) else None
        for item in (result or {}).get("parent_candidates") or []:
            if isinstance(item, dict):
                found.append({**item, "status": "needs verification"})
            else:
                found.append(item)
    return found


def _candidate_from_record(record):
    """Return (Candidate, report_entry) for one checkpoint candidate."""
    cik, name = str(record["cik"]).strip(), record.get("name")
    name = name.strip() if isinstance(name, str) and name.strip() else "not available"
    all_dates = _dedupe(record.get("date_evidence") or [])
    date_evidence = [item for item in all_dates if isinstance(item, dict) and item.get("candidate_link_verified") is True]
    explicit = record.get("parent_evidence")
    parent_evidence = list(explicit) if explicit else _dedupe(_raw_parent_candidates(record))
    resolution = resolve_facts(date_evidence, parent_evidence)
    if all_dates and not date_evidence:
        resolution["unresolved"]["distribution_date"] = {"reason": "candidate_link_unverified", "candidates": all_dates}
    errors = list(record.get("errors") or [])
    if errors:
        for field in list(resolution["facts"]):
            resolution["facts"].pop(field)
            resolution["notes"].pop(field, None)
            resolution["unresolved"][field] = {"reason": "incomplete_collection", "candidates": []}
    candidate = Candidate(cik=cik, name=name)
    decision = read_exclusion(record)
    if decision["dropped"]:
        candidate.exclusion = Fact(decision["reason"], Evidence(decision["filing"], decision["section"]))
    skipped = apply_to_candidate(candidate, resolution)
    entry = {"cik": cik, "resolved": sorted(candidate.facts),
             "unresolved": {f: resolution["unresolved"][f] for f in FIELDS if f in resolution["unresolved"]},
             "notes": resolution["notes"], "skipped": skipped, "collection_errors": errors,
             "information_statement_found": _statement_flag(record)}
    return candidate, entry


def _statement_flag(record):
    """True only if some registration reported one; otherwise None (unknown, not False)."""
    for registration in record.get("registrations") or []:
        result = registration.get("result") if isinstance(registration, dict) else None
        if isinstance(result, dict) and result.get("information_statement_found") is True:
            return True
    return None


def build_registry(checkpoint):
    """Return {"candidates": [Candidate], "report": {...}} without touching disk."""
    candidates, entries, rejected, seen = [], [], [], set()
    for position, record in enumerate(checkpoint.get("candidates") or []):
        cik = record.get("cik") if isinstance(record, dict) else None
        if not isinstance(cik, (str, int)) or not str(cik).strip():
            rejected.append({"position": position, "reason": "missing_cik"})
            continue
        if str(cik).strip() in seen:
            rejected.append({"position": position, "cik": str(cik).strip(), "reason": "duplicate_cik"})
            continue
        seen.add(str(cik).strip())
        candidate, entry = _candidate_from_record(record)
        candidates.append(candidate)
        entries.append(entry)
    report = {"index_start": checkpoint.get("index_start"), "index_end": checkpoint.get("index_end"),
              "as_of": checkpoint.get("as_of"), "checkpoint_total": checkpoint.get("total"),
              "checkpoint_processed": checkpoint.get("processed"),
              "complete": False,
              "entries": entries, "rejected": rejected,
              "limitations": list(LIMITATIONS) + list(checkpoint.get("limitations") or [])}
    return {"candidates": candidates, "report": report}


def write_registry(checkpoint, registry_path, report_path=None):
    """Persist registry records (save_registry schema) and optional sidecar report."""
    built = build_registry(checkpoint)
    save_registry(registry_path, built["candidates"])
    if report_path is not None:
        report_path = Path(report_path)
        report_path.parent.mkdir(parents=True, exist_ok=True)
        temporary = report_path.with_name(report_path.name + ".tmp")
        temporary.write_text(json.dumps(built["report"], indent=2) + "\n", encoding="utf-8")
        temporary.replace(report_path)
    return built
