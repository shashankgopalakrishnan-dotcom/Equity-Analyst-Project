"""Find completed-distribution statements in a filing's text, and a parent name beside them.

Narrow and fail-closed. A sentence counts only when it has exactly one date, the
date is not after the filing date, the wording states the distribution happened,
and no expectation or negation word appears. A parent name is a candidate name
only. It is not a verified parent and not a CIK.
"""
import re
from datetime import date, datetime

MONTHS = "January|February|March|April|May|June|July|August|September|October|November|December"
DATE = re.compile(rf"\b(?:{MONTHS})\s+\d{{1,2}},\s+\d{{4}}\b", re.I)
SENTENCE_END = re.compile(
    r"(?<!\ba\.m\.)(?<!\bp\.m\.)(?<!\bInc\.)(?<!\bCorp\.)(?<!\bCo\.)(?<!\bLtd\.)(?<!\bU\.S\.)"
    r"(?<=[.!?])\s+(?=[A-Z])")
EXPECTATION = re.compile(
    r"\b(expected|anticipat\w*|intend\w*|plan(?:s|ned|ning)?|will|may|could|would|should|proposed|subject to|conditioned|if)\b",
    re.I)
NEGATION = re.compile(r"\b(not|never|cancel(?:l)?ed|terminated|abandon\w*|withdrawn)\b", re.I)
RECORD = re.compile(r"\b(?:record date|holders of record|of record|as of the close of business)\b", re.I)
LABEL = re.compile(r"\(the\s+[“\"]Distribution Date[”\"]\)", re.I)
HAPPENED = re.compile(
    r"\b(?:completed|consummated|effected)\b.{0,80}?\b(?:spin-?off|separation|distribution)\b"
    r"|\b(?:spin-?off|separation|distribution)\b.{0,200}?\b(?:was|were|has been|had been|became)\s+"
    r"(?:successfully\s+)?(?:completed|consummated|effected|effective)\b",
    re.I | re.S)
TOPIC = re.compile(r"\b(?:spin-?off|separation|distribution)\b", re.I)

MAX_DAYS_BEFORE_FILING = 10
MAX_SENTENCE_CHARS = 700
SUFFIXES = r"(?:Inc\.|Inc|Corporation|Corp\.|Corp|Company|Co\.|Ltd\.|Ltd|plc|PLC|LLC)"
STARTERS = r"(?:On|At|In|As|The|Following|Effective|After|Prior|Upon|Pursuant|Item)"
TOKEN = rf"(?!(?:{SUFFIXES}|{STARTERS})\b)[A-Z][A-Za-z0-9&'’-]*"
NAME = rf"{TOKEN}(?:\s+(?:{TOKEN}|&)){{0,4}}(?:,?\s+{SUFFIXES})?"
PARENT_PATTERNS = (
    re.compile(rf"\b(?i:separation)\s+of\s+.{{1,120}}?\s+from\s+(?P<n>{NAME})", re.S),
    re.compile(rf"\b(?i:spin-?off|separation|distribution)\s+from\s+(?P<n>{NAME})"),
    re.compile(rf"(?P<n>{NAME})\s*(?:\([^)]{{0,60}}\))?\s+(?:completed|effected|consummated)\s+(?:its|the)\s+(?:previously[- ]announced\s+)?"
               r"(?:separation|spin-?off|distribution)"),
)


def _cik(value):
    text = str(value).strip()
    return str(int(text)) if text.isdigit() else text


def _one_date(sentence):
    found = DATE.findall(sentence)
    if len(found) != 1:
        return None
    try:
        return datetime.strptime(re.sub(r"\s+", " ", found[0]).title(), "%B %d, %Y").date()
    except ValueError:
        return None


def completed_distribution_evidence(text, filing, section, *, candidate_cik, filer_cik, filed):
    if not filing or not section:
        raise ValueError("Filing and section are required")
    filed_day = date.fromisoformat(filed)
    linked = _cik(candidate_cik) == _cik(filer_cik)
    normalized = re.sub(r"\s+", " ", text or "").strip()
    found, seen = [], set()
    for sentence in SENTENCE_END.split(normalized):
        if len(sentence) > MAX_SENTENCE_CHARS or not TOPIC.search(sentence) or EXPECTATION.search(sentence) or NEGATION.search(sentence) or RECORD.search(sentence):
            continue
        if not (LABEL.search(sentence) or HAPPENED.search(sentence)):
            continue
        day = _one_date(sentence)
        if day is None or not 0 <= (filed_day - day).days <= MAX_DAYS_BEFORE_FILING:
            continue
        key = (day.isoformat(), sentence.strip())
        if key in seen:
            continue
        seen.add(key)
        found.append({"date": day.isoformat(), "status": "completed", "filing": filing, "section": section,
                      "text": sentence.strip(), "candidate_link_verified": linked})
    return found


def parent_from_completion(text):
    normalized = re.sub(r"\s+", " ", text or "").strip()
    for pattern in PARENT_PATTERNS:
        match = pattern.search(normalized)
        if match:
            return match.group("n").strip()
    return None
