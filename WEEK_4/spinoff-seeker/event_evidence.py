"""Find narrow date evidence; never equate an expectation with completion."""
import re
from datetime import datetime


DATE = re.compile(r"\b(?:January|February|March|April|May|June|July|August|September|October|November|December)\s+\d{1,2},\s+\d{4}\b", re.I)
SENTENCE_END = re.compile(r"(?<=[.!?])\s+(?=[A-Z])")


def distribution_date_evidence(text, filing, section):
    if not filing or not section:
        raise ValueError("Filing and section are required")
    found = []
    normalized = re.sub(r"\s+", " ", text).strip()
    for sentence in SENTENCE_END.split(normalized):
        lower = sentence.casefold()
        if "distribution" not in lower or "complet" not in lower:
            continue
        if re.search(r"\b(?:not|never|cancelled|canceled|terminated)\b", lower):
            continue
        dates = DATE.findall(sentence)
        if len(dates) != 1:
            continue
        try:
            day = datetime.strptime(dates[0].title(), "%B %d, %Y").date().isoformat()
        except ValueError:
            continue
        if re.search(r"\b(was|were|has been|had been)\s+(?:successfully\s+)?completed\b", lower):
            status = "completed"
        elif re.search(r"\b(expected|anticipat\w*|intend\w*|planned?|may|could|will)\b", lower):
            status = "expected"
        else:
            continue
        found.append({"date": day, "status": status, "filing": filing, "section": section, "text": sentence.strip()})
    return found


def parent_name_evidence(text, filing, section):
    """Return candidate names, not a verified parent or CIK."""
    if not filing or not section:
        raise ValueError("Filing and section are required")
    normalized = re.sub(r"\s+", " ", text).strip()
    pattern = re.compile(r'\b((?:[A-Z][A-Za-z0-9&-]*\s+){1,5}(?:Corporation|Corp\.?|Inc\.?|Company|Co\.?|Holdings|PLC|LLC))\s*(?:\([^)]{0,80}\))?\s+(?i:is furnishing this information statement)')
    results = []
    for match in pattern.finditer(normalized):
        results.append({"name": match.group(1).strip(), "filing": filing, "section": section,
                        "text": match.group(0), "status": "needs verification"})
    return results
