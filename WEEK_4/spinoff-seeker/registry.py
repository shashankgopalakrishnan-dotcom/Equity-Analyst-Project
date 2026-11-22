"""Filing-backed registry and explicit candidate decisions.

This module stores evidence supplied by a filing reader; it does not discover
or interpret filings on its own.
"""
from __future__ import annotations

from dataclasses import dataclass, field
import json
from pathlib import Path
from typing import Any


@dataclass(frozen=True)
class Evidence:
    filing: str
    section: str

    def __post_init__(self):
        if not self.filing.strip() or not self.section.strip():
            raise ValueError("Every established fact needs a filing and section")


@dataclass(frozen=True)
class Fact:
    value: Any
    evidence: Evidence

    def __post_init__(self):
        if self.value is None or self.value == "":
            raise ValueError("An unknown fact must remain empty, not a sourced fact")


FIELDS = ("parent", "parent_cik", "ratio", "record_date", "distribution_date")


@dataclass
class Candidate:
    cik: str
    name: str
    facts: dict = field(default_factory=dict)
    exclusion: Fact | None = None
    later_distribution: Fact | None = None

    def add_fact(self, name: str, fact: Fact):
        if name not in FIELDS:
            raise ValueError("Unknown registry field")
        if not isinstance(fact, Fact):
            raise TypeError("Facts must have filing evidence")
        self.facts[name] = fact

    def disposition(self):
        """Do not drop a candidate when later evidence proves a distribution."""
        if self.later_distribution is not None:
            return "retained", None
        if self.exclusion is not None:
            return "dropped", self.exclusion
        return "unresolved", None

    def as_record(self):
        facts = {}
        for name in FIELDS:
            fact = self.facts.get(name)
            facts[name] = None if fact is None else {
                "value": fact.value,
                "filing": fact.evidence.filing,
                "section": fact.evidence.section,
            }
        disposition, reason = self.disposition()
        return {"cik": self.cik, "name": self.name, "facts": facts,
                "disposition": disposition,
                "later_distribution_evidence": None if self.later_distribution is None else {
                    "value": self.later_distribution.value, "filing": self.later_distribution.evidence.filing,
                    "section": self.later_distribution.evidence.section},
                "drop_reason": None if reason is None else {
                    "value": reason.value, "filing": reason.evidence.filing,
                    "section": reason.evidence.section}}


def save_registry(path, candidates):
    """Persist only supplied evidence and nulls; avoid partial file writes."""
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    temporary = path.with_name(path.name + ".tmp")
    temporary.write_text(json.dumps([candidate.as_record() for candidate in candidates], indent=2) + "\n", encoding="utf-8")
    temporary.replace(path)
