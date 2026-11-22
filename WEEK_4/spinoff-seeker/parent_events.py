"""Read a sourced parent's 8-K folders; event-to-child links remain unverified."""
import re
from urllib.parse import urlparse
from filing_reader import read_filing_folder
from submissions import event_filings


def collect_parent_events(client, parent_cik, as_of, *, list_events=event_filings, read_folder=read_filing_folder):
    if not parent_cik or not str(parent_cik.get("value", "")).isdigit() or not parent_cik.get("filing") or not parent_cik.get("section"):
        raise ValueError("A sourced parent CIK is required")
    cik = str(int(parent_cik["value"]))
    results = []
    for item in list_events(client, cik, as_of):
        parsed = urlparse(item.get("filing", ""))
        match = re.fullmatch(r"/Archives/edgar/data/(\d+)/(\d{18})/[A-Za-z0-9_.-]+", parsed.path)
        if parsed.scheme != "https" or parsed.hostname != "www.sec.gov" or not match or int(match.group(1)) != int(cik):
            continue
        index_url = f"https://www.sec.gov/Archives/edgar/data/{cik}/{match.group(2)}/index.json"
        result = read_folder(client, index_url)
        results.append({"filing": item["filing"], "date": item["filed"], "parent_cik_evidence": dict(parent_cik),
                        "status": "needs candidate linkage", "folder": result})
    return results
