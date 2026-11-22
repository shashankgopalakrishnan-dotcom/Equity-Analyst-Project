"""Read each candidate's own 8-Ks for completed-distribution statements.

Adds sourced evidence to a copy of an evidence checkpoint. It never writes a
fact. The registry decides what becomes a fact. A fetch error is recorded on the
candidate, so the registry blocks that candidate until the filing is read again.
"""
import argparse
import copy
import html
import json
import re
from pathlib import Path

from completion_evidence import MAX_DAYS_BEFORE_FILING, completed_distribution_evidence, parent_from_completion

EVENT_FORMS = {"8-K", "8-K/A"}
ITEM = re.compile(r"Item\s+\d\.\d\d")
SUFFIX_WORDS = {"inc", "corp", "corporation", "co", "company", "ltd", "plc", "llc", "holdings"}


def _plain(raw):
    text = re.sub(r"(?is)<(script|style).*?</\1>", " ", raw)
    text = html.unescape(re.sub(r"<[^>]+>", " ", text))
    return re.sub(r"\s+", " ", text).strip()


def _cik(value):
    text = str(value).strip()
    return str(int(text)) if text.isdigit() else text


def _filer_cik(url, fallback):
    match = re.search(r"/edgar/data/(\d+)/", url or "")
    return match.group(1) if match else fallback


def _section(text, snippet):
    position = text.find(snippet[:80])
    heading = "8-K text"
    for match in ITEM.finditer(text):
        if position >= 0 and match.start() <= position:
            heading = re.sub(r"\s+", " ", match.group(0))
    return heading


def _core(name):
    words = re.sub(r"[.,’'()]", "", str(name)).casefold().split()
    while words and words[-1] in SUFFIX_WORDS:
        words.pop()
    return " ".join(words)


def _agree(left, right):
    a, b = _core(left), _core(right)
    return bool(a and b and (a == b or a.startswith(b + " ") or b.startswith(a + " ")))


def _dedupe(items):
    seen, out = set(), []
    for item in items:
        key = json.dumps(item, sort_keys=True, default=str)
        if key not in seen:
            seen.add(key)
            out.append(item)
    return out


def _form_10_parent_names(record):
    names = []
    for registration in record.get("registrations") or []:
        result = registration.get("result") if isinstance(registration, dict) else None
        for item in (result or {}).get("parent_candidates") or []:
            if isinstance(item, dict) and item.get("name"):
                names.append(item["name"])
    return names


def _verified_parent(evidence, record):
    """One parent name stated in the candidate's own completion text, not contradicted elsewhere."""
    named = []
    for item in evidence:
        if item.get("candidate_link_verified") is not True or item.get("status") != "completed":
            continue
        name = parent_from_completion(item.get("text", ""))
        if name:
            named.append((name, item))
    if not named:
        return None
    first_name, first_item = named[0]
    if any(not _agree(first_name, name) for name, _ in named):
        return None
    if any(not _agree(first_name, other) for other in _form_10_parent_names(record)):
        return None
    return [{"name": first_name, "filing": first_item["filing"], "section": first_item["section"],
             "status": "verified", "text": first_item["text"]}]


def default_fetch(client, url):
    return _plain(client.get(url).decode("utf-8", errors="replace"))


def run_distribution_pass(client, checkpoint, index_rows, *, fetch=default_fetch, progress=None):
    out = copy.deepcopy(checkpoint)
    by_cik = {}
    for row in index_rows:
        if row.get("form") in EVENT_FORMS and str(row.get("cik", "")).isdigit() and row.get("filing_url"):
            by_cik.setdefault(_cik(row["cik"]), []).append(row)
    read = failed = 0
    for position, record in enumerate(out.get("candidates") or [], 1):
        rows = sorted(by_cik.get(_cik(record.get("cik", "")), []), key=lambda r: (r.get("filed", ""), r["filing_url"]))
        if rows:
            urls = {row["filing_url"] for row in rows}
            record["errors"] = [e for e in record.get("errors") or [] if e.get("filing") not in urls]
            found = list(record.get("date_evidence") or [])
            for row in rows:
                try:
                    text = fetch(client, row["filing_url"])
                except Exception as exc:
                    failed += 1
                    record["errors"].append({"filing": row["filing_url"], "error_type": type(exc).__name__})
                    continue
                read += 1
                for item in completed_distribution_evidence(
                        text, row["filing_url"], "8-K text", candidate_cik=record["cik"],
                        filer_cik=_filer_cik(row["filing_url"], row["cik"]), filed=row["filed"]):
                    item["section"] = _section(text, item["text"])
                    found.append(item)
            record["date_evidence"] = _dedupe(found)
            parent = _verified_parent(record["date_evidence"], record)
            if parent:
                record["parent_evidence"] = parent
            else:
                record.pop("parent_evidence", None)
        if progress:
            progress(f"Checked {position} of {len(out.get('candidates') or [])} candidates")
    out["distribution_pass"] = {"candidates_checked": len(out.get("candidates") or []), "filings_read": read,
                                "filings_failed": failed, "max_days_before_filing": MAX_DAYS_BEFORE_FILING,
                                "note": "Only each candidate's own 8-K and 8-K/A filings were read. Parent 8-Ks were not."}
    return out


def main():
    from sec_index import SecClient, load_user_agent
    parser = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    parser.add_argument("--checkpoint", type=Path, required=True)
    parser.add_argument("--index", type=Path, required=True)
    parser.add_argument("--env", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    if args.output.exists():
        raise FileExistsError("Choose a new output path")
    checkpoint = json.loads(args.checkpoint.read_text(encoding="utf-8"))
    index = json.loads(args.index.read_text(encoding="utf-8"))
    result = run_distribution_pass(SecClient(load_user_agent(args.env)), checkpoint, index["rows"], progress=print)
    args.output.parent.mkdir(parents=True, exist_ok=True)
    temporary = args.output.with_name(args.output.name + ".tmp")
    temporary.write_text(json.dumps(result, indent=2) + "\n", encoding="utf-8")
    temporary.replace(args.output)
    print(f"Saved: {args.output}")


if __name__ == "__main__":
    main()
