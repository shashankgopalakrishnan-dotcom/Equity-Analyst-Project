"""Conservative extraction helpers; missing and conflicting facts stay blank."""
import re
from datetime import datetime
from urllib.parse import urlparse


FIELDS = ("parent", "parent_cik", "ratio", "record_date", "distribution_date")
LABELS = {"parent": "parent", "parent cik": "parent_cik", "distribution ratio": "ratio",
          "record date": "record_date", "distribution date": "distribution_date"}


def extract_labeled_facts(text, filing, section):
    """Read explicit single-line labels only; leave other formats unresolved.

    Filing HTML requires conversion into meaningful lines by the caller. This
    deliberately narrow parser is not a general spinoff fact extractor.
    """
    if not filing or not section:
        raise ValueError("A filing and section are required")
    values = {field: set() for field in FIELDS}
    pattern = re.compile(r"^\s*(parent|parent cik|distribution ratio|record date|distribution date)\s*:\s*(.+?)\s*$", re.I)
    for line in text.splitlines():
        match = pattern.match(line)
        if not match:
            continue
        field = LABELS[match.group(1).lower()]
        value = match.group(2).strip()
        if field in {"record_date", "distribution_date"}:
            try:
                value = datetime.strptime(value, "%B %d, %Y").date().isoformat()
            except ValueError:
                continue
        elif field == "parent_cik" and not value.isdigit():
            continue
        if value and not any(marker in value for marker in ("[", "]")):
            values[field].add(value)
    return {key: {"value": next(iter(vals)), "filing": filing, "section": section}
            if len(vals) == 1 else None for key, vals in values.items()}


def filing_documents(index_url, index):
    parsed = urlparse(index_url)
    if parsed.scheme != "https" or parsed.hostname != "www.sec.gov" or not parsed.path.startswith("/Archives/edgar/data/") or not parsed.path.endswith("/index.json"):
        raise ValueError("Invalid SEC filing folder URL")
    base = index_url[:-len("index.json")]
    names = []
    for item in index.get("directory", {}).get("item", []):
        name = item.get("name", "")
        if re.fullmatch(r"[A-Za-z0-9_.-]+\.(?:htm|html|xml|txt)", name, re.I) and ".." not in name:
            names.append(base + name)
    return names
