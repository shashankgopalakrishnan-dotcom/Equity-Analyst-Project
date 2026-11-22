"""Exclusion evidence reader for preliminary spinoff candidates.

Pure function that reads one evidence-checkpoint candidate record and returns
an exclusion decision: dropped or not dropped.

Conservative rules:
1. Drop reasons:
   - A fund, found only from explicit filing evidence such as an
     investment-company registration or fund text in the filing.
   - A Form 10 with no information statement, when
     information_statement_found is not True.
   - A company registering shares it already has, only from explicit
     filing text.
2. Every drop needs a reason, a filing URL, and a section.
3. Exception: keep the name if a later filing shows a parent distributing
   the business; the later-filing evidence must have candidate_link_verified True.
4. Never guess. If evidence is missing, return not dropped with the reason
   'unestablished, not dropped'.
5. Never name a company in code.
"""
from __future__ import annotations

import re
from typing import Any

INVESTMENT_COMPANY_FORMS = {
    "N-1A", "N-1A/A", "N-2", "N-2/A", "N-3", "N-4", "N-5", "N-6",
    "N-8A", "N-8B-2", "N-14", "N-14AE", "N-MFP", "N-CEN", "N-CSR",
    "N-CSRS", "N-Q", "N-PORT", "40-33", "40-APP", "40-17G",
}

FUND_TEXT_PATTERN = re.compile(
    r"\b(?:"
    r"investment company act of 1940|"
    r"registered investment company|"
    r"business development company|"
    r"closed-end (?:management )?investment company|"
    r"open-end (?:management )?investment company|"
    r"mutual fund|"
    r"investment fund|"
    r"private equity fund|"
    r"credit fund|"
    r"capital income fund"
    r")\b",
    re.I,
)

FUND_WORD_PATTERN = re.compile(r"\bfund\b", re.I)

RE_REGISTRATION_PATTERN = re.compile(
    r"\b(?:"
    r"registering shares (?:it )?already (?:has|issued|held|outstanding)|"
    r"already[- ]existing shares|"
    r"shares already (?:issued and )?outstanding|"
    r"shares it already has|"
    r"re-registering (?:its )?shares"
    r")\b",
    re.I,
)


class ExclusionDecision(dict):
    """Exclusion decision dictionary with attribute and mapping access."""

    def __init__(
        self,
        decision: str,
        dropped: bool,
        reason: str,
        filing: str | None = None,
        section: str | None = None,
        exception_applied: bool = False,
        exception_evidence: dict[str, Any] | None = None,
    ):
        super().__init__(
            decision=decision,
            dropped=dropped,
            reason=reason,
            filing=filing,
            section=section,
            exception_applied=exception_applied,
            exception_evidence=exception_evidence,
        )

    @property
    def decision(self) -> str:
        return self["decision"]

    @property
    def dropped(self) -> bool:
        return self["dropped"]

    @property
    def reason(self) -> str:
        return self["reason"]

    @property
    def filing(self) -> str | None:
        return self["filing"]

    @property
    def section(self) -> str | None:
        return self["section"]

    @property
    def exception_applied(self) -> bool:
        return self["exception_applied"]

    @property
    def exception_evidence(self) -> dict[str, Any] | None:
        return self["exception_evidence"]


def _clean_str(value: Any) -> str:
    return str(value).strip() if value is not None else ""


def _extract_later_distribution(record: dict[str, Any]) -> dict[str, Any] | None:
    """Find later filing distribution evidence with candidate_link_verified True."""
    candidates: list[dict[str, Any]] = []

    for key in ("later_distribution_evidence", "later_distribution"):
        val = record.get(key)
        if isinstance(val, dict):
            candidates.append(val)
        elif isinstance(val, list):
            candidates.extend(item for item in val if isinstance(item, dict))

    for item in record.get("date_evidence") or []:
        if isinstance(item, dict):
            candidates.append(item)

    for item in candidates:
        if item.get("candidate_link_verified") is True:
            status = _clean_str(item.get("status")).casefold()
            text = _clean_str(item.get("text")).casefold()
            filing = _clean_str(item.get("filing") or item.get("filing_url"))
            section = _clean_str(item.get("section")) or "Item 2.01"
            if not filing:
                continue
            if (
                status == "completed"
                or "distribut" in text
                or item.get("later_distribution") is True
                or item.get("distribution") is True
            ):
                return {
                    "filing": filing,
                    "section": section,
                    "date": item.get("date"),
                    "status": item.get("status", "completed"),
                    "text": item.get("text", "distribution completed"),
                    "candidate_link_verified": True,
                }
    return None


def _extract_fund_evidence(record: dict[str, Any]) -> tuple[str, str, str] | None:
    """Find explicit fund evidence with filing and section. Never guess from name."""
    for key in ("fund_evidence", "exclusion_evidence"):
        val = record.get(key)
        items = [val] if isinstance(val, dict) else (val if isinstance(val, list) else [])
        for item in items:
            if isinstance(item, dict):
                text = _clean_str(item.get("text") or item.get("reason")).casefold()
                filing = _clean_str(item.get("filing") or item.get("filing_url"))
                section = _clean_str(item.get("section")) or "Cover"
                if filing and (
                    FUND_TEXT_PATTERN.search(text)
                    or FUND_WORD_PATTERN.search(text)
                    or item.get("fund") is True
                    or item.get("reason") == "fund"
                ):
                    return ("fund", filing, section)

    for reg in record.get("registrations") or []:
        if not isinstance(reg, dict):
            continue
        filing = _clean_str(reg.get("index_filing") or reg.get("filing_url") or reg.get("filing"))
        section = _clean_str(reg.get("section")) or "Cover"
        form = _clean_str(reg.get("form")).upper()

        if form in INVESTMENT_COMPANY_FORMS or form.startswith("N-") or form.startswith("40-33"):
            if filing:
                return ("fund", filing, section)

        result = reg.get("result")
        if isinstance(result, dict):
            res_filing = _clean_str(result.get("filing") or filing)
            res_section = _clean_str(result.get("section") or section)
            for res_key in ("fund_evidence", "exclusion_evidence"):
                res_val = result.get(res_key)
                res_items = [res_val] if isinstance(res_val, dict) else (res_val if isinstance(res_val, list) else [])
                for item in res_items:
                    if isinstance(item, dict):
                        text = _clean_str(item.get("text") or item.get("reason")).casefold()
                        f = _clean_str(item.get("filing") or res_filing)
                        s = _clean_str(item.get("section") or res_section)
                        if f and (FUND_TEXT_PATTERN.search(text) or FUND_WORD_PATTERN.search(text) or item.get("fund") is True):
                            return ("fund", f, s)
            text = _clean_str(result.get("text"))
            if text and res_filing and FUND_TEXT_PATTERN.search(text):
                return ("fund", res_filing, res_section)

    return None


def _extract_no_info_statement_evidence(record: dict[str, Any]) -> tuple[str, str, str] | None:
    """Find a registration the reader explicitly marked as having no information statement.

    The filing reader returns None when it did not find a statement. None does
    not prove absence (an unsupported attachment may hold it), so only an
    explicit False counts. True anywhere means the name is kept.
    """
    registrations = record.get("registrations") or []
    if not isinstance(registrations, list) or not registrations:
        return None

    flags = [record.get("information_statement_found")]
    for reg in registrations:
        if isinstance(reg, dict):
            flags.append(reg.get("information_statement_found"))
            result = reg.get("result")
            if isinstance(result, dict):
                flags.append(result.get("information_statement_found"))
    if any(flag is True for flag in flags) or not any(flag is False for flag in flags):
        return None

    for reg in registrations:
        if not isinstance(reg, dict):
            continue
        result = reg.get("result")
        filing = _clean_str(reg.get("index_filing") or reg.get("filing_url") or reg.get("filing"))
        section = (
            _clean_str(reg.get("section") or (result.get("section") if isinstance(result, dict) else None))
            or "Exhibits"
        )
        if filing:
            return ("no information statement", filing, section)
    return None


def _extract_re_registration_evidence(record: dict[str, Any]) -> tuple[str, str, str] | None:
    """Find explicit filing text for registering shares already held/issued."""
    for key in ("re_registration_evidence", "shares_evidence", "exclusion_evidence"):
        val = record.get(key)
        items = [val] if isinstance(val, dict) else (val if isinstance(val, list) else [])
        for item in items:
            if isinstance(item, dict):
                text = _clean_str(item.get("text") or item.get("reason"))
                filing = _clean_str(item.get("filing") or item.get("filing_url"))
                section = _clean_str(item.get("section")) or "filing text"
                if filing and (
                    RE_REGISTRATION_PATTERN.search(text)
                    or item.get("already_existing_shares") is True
                    or item.get("reason") == "already-existing shares"
                ):
                    return ("already-existing shares", filing, section)

    for reg in record.get("registrations") or []:
        if not isinstance(reg, dict):
            continue
        filing = _clean_str(reg.get("index_filing") or reg.get("filing_url") or reg.get("filing"))
        section = _clean_str(reg.get("section")) or "filing text"
        result = reg.get("result")
        if isinstance(result, dict):
            res_filing = _clean_str(result.get("filing") or filing)
            res_section = _clean_str(result.get("section") or section)
            for res_key in ("re_registration_evidence", "shares_evidence", "exclusion_evidence"):
                res_val = result.get(res_key)
                res_items = [res_val] if isinstance(res_val, dict) else (res_val if isinstance(res_val, list) else [])
                for item in res_items:
                    if isinstance(item, dict):
                        text = _clean_str(item.get("text") or item.get("reason"))
                        f = _clean_str(item.get("filing") or res_filing)
                        s = _clean_str(item.get("section") or res_section)
                        if f and (
                            RE_REGISTRATION_PATTERN.search(text)
                            or item.get("already_existing_shares") is True
                            or item.get("reason") == "already-existing shares"
                        ):
                            return ("already-existing shares", f, s)
            text = _clean_str(result.get("text"))
            if text and res_filing and RE_REGISTRATION_PATTERN.search(text):
                return ("already-existing shares", res_filing, res_section)

    return None


def read_exclusion(record: dict[str, Any] | None) -> ExclusionDecision:
    """Read one candidate record and return an exclusion decision: dropped or not dropped."""
    if not isinstance(record, dict):
        return ExclusionDecision(
            decision="not dropped",
            dropped=False,
            reason="unestablished, not dropped",
            filing=None,
            section=None,
            exception_applied=False,
        )

    drop_candidate = _extract_fund_evidence(record)
    if drop_candidate is None:
        drop_candidate = _extract_no_info_statement_evidence(record)
    if drop_candidate is None:
        drop_candidate = _extract_re_registration_evidence(record)

    if drop_candidate is None:
        return ExclusionDecision(
            decision="not dropped",
            dropped=False,
            reason="unestablished, not dropped",
            filing=None,
            section=None,
            exception_applied=False,
        )

    reason, filing, section = drop_candidate

    later_dist = _extract_later_distribution(record)
    if later_dist is not None:
        return ExclusionDecision(
            decision="not dropped",
            dropped=False,
            reason="retained by later filing distribution exception",
            filing=later_dist.get("filing"),
            section=later_dist.get("section", "Item 2.01"),
            exception_applied=True,
            exception_evidence=later_dist,
        )

    return ExclusionDecision(
        decision="dropped",
        dropped=True,
        reason=reason,
        filing=filing,
        section=section,
        exception_applied=False,
    )


evaluate_exclusion = read_exclusion
exclusion_reader = read_exclusion
check_exclusion = read_exclusion
