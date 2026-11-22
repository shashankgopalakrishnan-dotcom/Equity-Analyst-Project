"""Propose parent identifiers from exact matches without asserting identity."""
import re


def _normalized(name):
    return re.sub(r"\s+", " ", name.strip()).casefold()


def match_parent_cik(parent, entries, lookup_source):
    if not parent or not parent.get("name") or not parent.get("filing") or not parent.get("section") or not lookup_source:
        return None
    target = _normalized(parent["name"])
    candidates = {str(row["cik_str"]) for row in entries
                  if isinstance(row.get("title"), str) and _normalized(row["title"]) == target
                  and str(row.get("cik_str", "")).isdigit()}
    if len(candidates) != 1:
        return None
    return {"cik": next(iter(candidates)), "parent_evidence": dict(parent),
            "lookup_source": lookup_source, "status": "needs verification"}
