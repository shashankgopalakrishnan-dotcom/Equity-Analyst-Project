"""Link index rows by candidate and established parent CIKs."""
from collections import defaultdict


REGISTRATIONS = {"10", "10/A", "10-12B", "10-12B/A", "10-12G", "10-12G/A"}
CERTIFICATIONS = {"CERT", "CERT/A", "CERTNAS", "CERTNYS", "CERTISE", "CERTPAC"}


def group_candidate_filings(rows, *, include_cert_only=False):
    candidates = {str(int(row["cik"])) for row in rows
                  if row.get("form") in (REGISTRATIONS | CERTIFICATIONS if include_cert_only else REGISTRATIONS)
                  and str(row.get("cik", "")).isdigit()}
    grouped = defaultdict(list)
    for row in rows:
        cik = str(row.get("cik", ""))
        if cik.isdigit() and str(int(cik)) in candidates and row.get("form") in REGISTRATIONS | CERTIFICATIONS:
            grouped[str(int(cik))].append(row)
    return dict(grouped)


def parent_filings(rows, parent_cik):
    if not parent_cik or not str(parent_cik).isdigit():
        return []
    parent = int(parent_cik)
    return [row for row in rows if str(row.get("cik", "")).isdigit() and int(row["cik"]) == parent
            and row.get("form") in {"8-K", "8-K/A"}]
