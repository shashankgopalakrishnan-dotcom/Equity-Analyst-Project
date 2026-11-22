"""Save a preliminary SEC index snapshot; this is not a complete spinoff screen."""
import argparse
import json
from datetime import date, datetime
from pathlib import Path
from filing_links import group_candidate_filings
from sec_index import SecClient, discover_indexes, load_user_agent


def run_index_scan(client, index_start, index_end, output, *, discover=discover_indexes):
    start, end = date.fromisoformat(index_start), date.fromisoformat(index_end)
    if start > end:
        raise ValueError("index start must not be after index end")
    rows = discover(client, start, end)
    groups = group_candidate_filings(rows)
    cert_groups = group_candidate_filings(rows, include_cert_only=True)
    data = {"generated_at": datetime.now().astimezone().isoformat(timespec="seconds"),
            "index_start": index_start, "index_end": index_end, "rows": rows,
            "candidate_ciks": sorted(groups),
            "cert_only_ciks": sorted(set(cert_groups) - set(groups)),
            "limitations": ["Index dates are filing dates; older registrations can lead to distributions in the requested period. This is not a complete spinoff universe.",
                            "Filings have not been read or verified; candidates are not confirmed spinoffs."]}
    output = Path(output)
    output.parent.mkdir(parents=True, exist_ok=True)
    with output.open("x", encoding="utf-8") as handle:
        json.dump(data, handle, indent=2)
        handle.write("\n")
    return data


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--index-start", required=True, help="first filing date, not distribution date")
    parser.add_argument("--index-end", default=date.today().isoformat())
    parser.add_argument("--env", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    data = run_index_scan(SecClient(load_user_agent(args.env)), args.index_start, args.index_end, args.output)
    print(f"Saved preliminary index: {args.output} ({len(data['rows'])} rows; {len(data['candidate_ciks'])} candidate CIKs)")
    print("Not a completed seeker: older registrations and filing review remain pending.")


if __name__ == "__main__": main()
