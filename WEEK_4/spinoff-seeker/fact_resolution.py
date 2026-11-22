"""Turn explicitly sourced filing evidence into registry facts, only when safe.

Input is the output of event_evidence (lists of dicts). Rules, all deterministic:

* distribution_date: only evidence with status "completed" can become a fact.
  Expected/planned dates never do. Two different completed dates conflict, so
  the field stays unresolved. Malformed or ambiguous evidence stays unresolved.
* parent: one distinct, verified name (ignoring case, punctuation, spacing)
  becomes a fact. Unverified or conflicting names stay unresolved.
* parent_cik, ratio, record_date: no evidence reader exists for these, so they
  are always unresolved (null). Nothing here chooses factor or ranking rules.

No network, file, or environment access.
"""
from __future__ import annotations

from datetime import date
import re

try:  # package import, then flat import when run from this folder
    from .registry import Candidate, Evidence, FIELDS, Fact
except ImportError:  # pragma: no cover - depends on how tests are launched
    from registry import Candidate, Evidence, FIELDS, Fact


_EXPECTATION = re.compile(r"\b(expected|anticipat\w*|intend\w*|planned?|may|could|will)\b", re.I)
_ACCEPTED_NAME_STATUS = {"needs verification", "verified"}


def _text(value):
    return value.strip() if isinstance(value, str) else ""


def _source(item):
    """Return (filing, section) or None when either is missing."""
    filing, section = _text(item.get("filing")), _text(item.get("section"))
    return (filing, section) if filing and section else None


def _normalize_name(name):
    return re.sub(r"\s+", " ", re.sub(r"[.,]", "", name)).strip().casefold()


def _unresolved(reason, candidates=()):
    return {"reason": reason, "candidates": [dict(c) for c in candidates]}


def _sources(items):
    return sorted({(filing, section) for filing, section in (_source(i) for i in items) if filing})


def resolve_distribution_date(evidence):
    """Return ('fact', Fact, extra) or ('unresolved', info, None)."""
    evidence = list(evidence or [])
    if not evidence:
        return "unresolved", _unresolved("no_evidence"), None
    completed, expected = [], []
    for item in evidence:
        if not isinstance(item, dict):
            return "unresolved", _unresolved("incomplete_evidence", []), None
        status = item.get("status")
        if status == "expected":
            expected.append(item)
        elif status == "completed":
            completed.append(item)
        else:
            return "unresolved", _unresolved("unrecognized_status", [item]), None
    if not completed:
        return "unresolved", _unresolved("expected_only", expected), None
    for item in completed:
        try:
            date.fromisoformat(_text(item.get("date")))
        except ValueError:
            return "unresolved", _unresolved("incomplete_evidence", [item]), None
        if _source(item) is None:
            return "unresolved", _unresolved("missing_source", [item]), None
        if _EXPECTATION.search(_text(item.get("text"))):
            return "unresolved", _unresolved("ambiguous_wording", [item]), None
    dates = {_text(item["date"]) for item in completed}
    if len(dates) > 1:
        return "unresolved", _unresolved("conflicting_dates", completed), None
    ordered = sorted(completed, key=lambda i: _source(i))
    filing, section = _source(ordered[0])
    fact = Fact(next(iter(dates)), Evidence(filing, section))
    extra = {"other_sources": [s for s in _sources(ordered) if s != (filing, section)],
             "ignored_expected": expected}
    return "fact", fact, extra


def resolve_parent(evidence):
    evidence = list(evidence or [])
    if not evidence:
        return "unresolved", _unresolved("no_evidence"), None
    for item in evidence:
        if not isinstance(item, dict) or not _text(item.get("name")):
            return "unresolved", _unresolved("incomplete_evidence", [item] if isinstance(item, dict) else []), None
        if _source(item) is None:
            return "unresolved", _unresolved("missing_source", [item]), None
        if item.get("status") not in _ACCEPTED_NAME_STATUS:
            return "unresolved", _unresolved("unrecognized_status", [item]), None
        if item.get("status") != "verified":
            return "unresolved", _unresolved("needs_verification", [item]), None
    names = {_normalize_name(item["name"]) for item in evidence}
    if len(names) > 1:
        return "unresolved", _unresolved("conflicting_names", evidence), None
    ordered = sorted(evidence, key=lambda i: (_source(i), _text(i["name"])))
    first = ordered[0]
    filing, section = _source(first)
    fact = Fact(_text(first["name"]), Evidence(filing, section))
    return "fact", fact, {"other_sources": [s for s in _sources(ordered) if s != (filing, section)]}


def resolve_facts(date_evidence=None, parent_evidence=None):
    """Resolve every registry field.

    Returns {"facts": {field: Fact}, "unresolved": {field: info},
    "notes": {field: extra}}. Each of the registry FIELDS appears in exactly one
    of "facts" or "unresolved".
    """
    facts, unresolved, notes = {}, {}, {}
    for name, resolver, evidence in (("distribution_date", resolve_distribution_date, date_evidence),
                                     ("parent", resolve_parent, parent_evidence)):
        kind, value, extra = resolver(evidence)
        if kind == "fact":
            facts[name], notes[name] = value, extra
        else:
            unresolved[name] = value
    for name in FIELDS:
        if name not in facts and name not in unresolved:
            unresolved[name] = _unresolved("no_evidence_reader")
    return {"facts": facts, "unresolved": unresolved, "notes": notes}


def apply_to_candidate(candidate: Candidate, resolution):
    """Add resolved facts to a candidate. Never overwrite a different value.

    Returns a dict of fields skipped because the candidate already holds a
    different value; those stay as they were.
    """
    skipped = {}
    for name, fact in resolution["facts"].items():
        existing = candidate.facts.get(name)
        if existing is not None and existing.value != fact.value:
            skipped[name] = {"existing": existing.value, "proposed": fact.value}
            continue
        if existing is None:
            candidate.add_fact(name, fact)
    return skipped
