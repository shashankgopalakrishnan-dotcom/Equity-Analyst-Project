"""Find explicit fund evidence in each candidate's own Form 10 text.

Evidence only. A sentence counts when the filing itself says the registrant is a
business development company or a closed-end investment company. A fund name or a
bare mention of the Investment Company Act is not evidence. The exclusion reader
decides; a later completed distribution still keeps the name.
"""
import argparse
import copy
import json
import re
from pathlib import Path

from completion_evidence import SENTENCE_END
from distribution_pass import _plain

FUND_PHRASE = re.compile(
    r"(?:elect(?:ed|s)?|intend\w*)\s+to\s+(?:be\s+)?(?:regulated|treated)\s+as\s+a\s+business\s+development\s+company"
    r"|\bclosed-end\s+(?:non-diversified\s+|diversified\s+)?(?:management\s+)?investment\s+company", re.I)
HYPOTHETICAL = re.compile(
    r"\b(?:might|may|could|would|if|whether|exemptive order|affiliates|registered funds?)\b|in the future|not currently expected", re.I)
MAX_SENTENCE_CHARS = 700


def fund_evidence_from_text(text, filing, section="Form 10 text"):
    if not filing or not section:
        raise ValueError("Filing and section are required")
    found, seen = [], set()
    for sentence in SENTENCE_END.split(re.sub(r"\s+", " ", text or "").strip()):
        if len(sentence) <= MAX_SENTENCE_CHARS and FUND_PHRASE.search(sentence) and not HYPOTHETICAL.search(sentence) and sentence not in seen:
            seen.add(sentence)
            found.append({"filing": filing, "section": section, "text": sentence.strip(), "fund": True})
    return found[:3]


def _completed(record):
    return any(i.get("status") == "completed" and i.get("candidate_link_verified") is True
               for i in record.get("date_evidence") or [] if isinstance(i, dict))


def run_fund_pass(client, checkpoint, *, progress=None):
    out = copy.deepcopy(checkpoint)
    read = failed = 0
    records = out.get("candidates") or []
    for position, record in enumerate(records, 1):
        if not _completed(record):
            urls = [r.get("index_filing") for r in record.get("registrations") or [] if isinstance(r, dict) and r.get("index_filing")]
            record["errors"] = [e for e in record.get("errors") or [] if e.get("filing") not in urls]
            items = []
            for url in urls:
                try:
                    text = _plain(client.get(url).decode("utf-8", errors="replace"))
                except Exception as exc:
                    failed += 1
                    record["errors"].append({"filing": url, "error_type": type(exc).__name__})
                    continue
                read += 1
                items.extend(fund_evidence_from_text(text, url))
            if items:
                record["fund_evidence"] = items
            else:
                record.pop("fund_evidence", None)
        if progress:
            progress(f"Checked {position} of {len(records)} candidates")
    out["fund_pass"] = {"candidates_checked": len(records), "filings_read": read, "filings_failed": failed,
                        "note": "Form 10 text only. Names without a statement in the filing are not dropped."}
    return out


def main():
    from sec_index import SecClient, load_user_agent
    parser = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    parser.add_argument("--checkpoint", type=Path, required=True)
    parser.add_argument("--env", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    if args.output.exists():
        raise FileExistsError("Choose a new output path")
    result = run_fund_pass(SecClient(load_user_agent(args.env)), json.loads(args.checkpoint.read_text(encoding="utf-8")), progress=print)
    args.output.parent.mkdir(parents=True, exist_ok=True)
    temporary = args.output.with_name(args.output.name + ".tmp")
    temporary.write_text(json.dumps(result, indent=2) + "\n", encoding="utf-8")
    temporary.replace(args.output)
    print(f"Saved: {args.output}")


if __name__ == "__main__":
    main()
