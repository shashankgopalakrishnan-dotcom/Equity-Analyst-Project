"""Collect filing evidence for a preliminary SEC index, without ranking."""
import argparse
import json
from pathlib import Path
from collector import collect_candidate_evidence
from filing_links import group_candidate_filings
from filing_reader import read_filing_folder
from sec_index import SecClient, filing_folder_index, load_user_agent
from submissions import trading_filings


def scan_evidence(client, index, as_of, output, *, collect=collect_candidate_evidence, progress=print, resume=False):
    output = Path(output)
    if output.exists() and not resume:
        raise FileExistsError("Choose a new evidence output path")
    output.parent.mkdir(parents=True, exist_ok=True)
    groups = group_candidate_filings(index["rows"])
    result = {"index_start": index.get("index_start"), "index_end": index.get("index_end"),
              "as_of": as_of, "processed": 0, "total": len(groups), "candidates": [],
              "limitations": ["Preliminary index may miss older registrations; no complete universe is claimed.",
                              "Parent, confirmed distribution, pricing, classification and ranking require further work."]}
    if resume:
        if not output.exists():
            raise FileNotFoundError("No checkpoint to resume")
        previous = json.loads(output.read_text(encoding="utf-8"))
        if (previous.get("index_start") != index.get("index_start") or previous.get("index_end") != index.get("index_end")
                or previous.get("as_of") != as_of or previous.get("total") != len(groups)):
            raise ValueError("Checkpoint does not match the index dates or run date")
        result = previous
    def folder_reader(c, row):
        return read_filing_folder(c, filing_folder_index(row))
    for cik, group in sorted(groups.items()):
        existing = next((item for item in result["candidates"] if item.get("cik") == cik), None)
        old_schema = existing and any("parent_candidates" not in row.get("result", {})
                                      for row in existing.get("registrations", []))
        if existing and not existing.get("errors") and not old_schema:
            continue
        found = collect(client, group, as_of, folder_reader, trading_filings)
        if existing:
            result["candidates"].remove(existing)
        result["candidates"].extend(found)
        result["processed"] = len(result["candidates"])
        temporary = output.with_name(output.name + ".tmp")
        temporary.write_text(json.dumps(result, indent=2) + "\n", encoding="utf-8")
        temporary.replace(output)
        progress(f"Reviewed {result['processed']} of {result['total']} candidate filing groups")
    if not groups:
        output.write_text(json.dumps(result, indent=2) + "\n", encoding="utf-8")
    return result


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--index", type=Path, required=True)
    parser.add_argument("--as-of", required=True)
    parser.add_argument("--env", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument("--resume", action="store_true", help="resume matching checkpoint and retry groups with errors")
    args = parser.parse_args()
    index = json.loads(args.index.read_text(encoding="utf-8"))
    scan_evidence(SecClient(load_user_agent(args.env)), index, args.as_of, args.output, resume=args.resume)
    print(f"Saved preliminary evidence: {args.output}")


if __name__ == "__main__": main()
