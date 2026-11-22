"""Check certificate-only filers for Form 10 registrations in SEC history."""
import argparse
import json
from pathlib import Path
from filing_links import group_candidate_filings
from sec_index import SecClient, load_user_agent
from submissions import registration_filings


def scan_cert_filers(client, index, as_of, output, *, find=registration_filings, progress=print):
    output = Path(output)
    if output.exists():
        raise FileExistsError("Choose a new output path")
    output.parent.mkdir(parents=True, exist_ok=True)
    regular = group_candidate_filings(index["rows"])
    expanded = group_candidate_filings(index["rows"], include_cert_only=True)
    ciks = sorted(set(expanded) - set(regular))
    result = {"as_of": as_of, "processed": 0, "total": len(ciks), "candidates": [],
              "limitations": ["A certificate or registration does not establish a completed spinoff.",
                              "Parent 8-K-only candidates and any SEC failures require separate review."]}
    for cik in ciks:
        try:
            registrations = find(client, cik, as_of)
            item = {"cik": cik, "certificates": expanded[cik], "registrations": registrations, "error_type": None}
        except Exception as exc:
            item = {"cik": cik, "certificates": expanded[cik], "registrations": None, "error_type": type(exc).__name__}
        result["candidates"].append(item)
        result["processed"] += 1
        temporary = output.with_name(output.name + ".tmp")
        temporary.write_text(json.dumps(result, indent=2) + "\n", encoding="utf-8")
        temporary.replace(output)
        if result["processed"] % 10 == 0 or result["processed"] == result["total"]:
            progress(f"Checked {result['processed']} of {result['total']} CERT-only filers")
    if not ciks:
        output.write_text(json.dumps(result, indent=2) + "\n", encoding="utf-8")
    return result


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--index", type=Path, required=True)
    parser.add_argument("--as-of", required=True)
    parser.add_argument("--env", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    scan_cert_filers(SecClient(load_user_agent(args.env), interval=0.3), json.loads(args.index.read_text()), args.as_of, args.output)


if __name__ == "__main__": main()
