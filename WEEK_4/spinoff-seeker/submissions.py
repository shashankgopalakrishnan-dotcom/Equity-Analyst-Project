"""Read SEC submissions history for documented trading evidence."""
import json
import re
from datetime import date


TRADING_FORMS = {"4", "4/A", "10-Q", "10-Q/A", "10-K", "10-K/A"}
REGISTRATION_FORMS = {"10", "10/A", "10-12B", "10-12B/A", "10-12G", "10-12G/A"}


def _rows(block, cik, as_of, forms):
    required = ("form", "filingDate", "accessionNumber", "primaryDocument")
    columns = [block.get(key, []) for key in required]
    if len({len(column) for column in columns}) != 1:
        raise ValueError("SEC submissions columns have inconsistent lengths")
    rows = []
    for form, filed, accession, document in zip(*columns):
        if form not in forms:
            continue
        if not re.fullmatch(r"\d{10}-\d{2}-\d{6}", accession) or not re.fullmatch(r"[A-Za-z0-9_.-]+", document) or ".." in document:
            continue
        try:
            if date.fromisoformat(filed) > as_of:
                continue
        except ValueError:
            continue
        url = f"https://www.sec.gov/Archives/edgar/data/{int(cik)}/{accession.replace('-', '')}/{document}"
        rows.append({"form": form, "filed": filed, "filing": url})
    return rows


def _find_filings(client, cik, as_of, forms):
    if not str(cik).isdigit():
        raise ValueError("Invalid CIK")
    day = date.fromisoformat(as_of)
    code = str(int(cik)).zfill(10)
    root = json.loads(client.get(f"https://data.sec.gov/submissions/CIK{code}.json").decode("utf-8"))
    filings = root.get("filings", {})
    result = _rows(filings.get("recent", {}), code, day, forms)
    for archive in filings.get("files", []):
        name = archive.get("name", "")
        if not re.fullmatch(r"CIK" + code + r"-submissions-\d+\.json", name):
            continue
        data = json.loads(client.get(f"https://data.sec.gov/submissions/{name}").decode("utf-8"))
        result.extend(_rows(data, code, day, forms))
    return result


def trading_filings(client, cik, as_of):
    return _find_filings(client, cik, as_of, TRADING_FORMS)


def registration_filings(client, cik, as_of):
    return _find_filings(client, cik, as_of, REGISTRATION_FORMS)


def event_filings(client, cik, as_of):
    return _find_filings(client, cik, as_of, {"8-K", "8-K/A"})
