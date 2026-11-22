"""Collect candidate evidence without inferring unresolved transaction facts."""
from filing_links import CERTIFICATIONS, REGISTRATIONS, group_candidate_filings


def collect_candidate_evidence(client, rows, as_of, read_folder, read_submissions):
    output = []
    for cik, filings in group_candidate_filings(rows).items():
        name = next((row.get("name") for row in filings if row.get("name")), "not available")
        record = {"cik": cik, "name": name, "distribution_date": None,
                  "listing_evidence": [], "trading_evidence": [], "date_evidence": [],
                  "registrations": [], "errors": [], "limitations": []}
        for row in filings:
            if row["form"] in CERTIFICATIONS:
                record["listing_evidence"].append(row)
            elif row["form"] in REGISTRATIONS:
                try:
                    result = read_folder(client, row)
                    record["registrations"].append({"index_filing": row["filing_url"], "result": result})
                    record["date_evidence"].extend(result.get("date_evidence", []))
                    record["errors"].extend(result.get("errors", []))
                except Exception as exc:
                    record["errors"].append({"filing": row.get("filing_url"), "error_type": type(exc).__name__})
        try:
            record["trading_evidence"] = read_submissions(client, cik, as_of)
        except Exception as exc:
            record["errors"].append({"filing": "SEC submissions history", "error_type": type(exc).__name__})
        record["limitations"].append("Parent identification, completed distribution and exclusion review not established by this collector.")
        output.append(record)
    return output
