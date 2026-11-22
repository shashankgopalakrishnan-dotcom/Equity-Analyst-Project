"""SEC master-index access for the seeker. Does not extract filing facts."""
from datetime import date
from pathlib import Path
import re
from time import monotonic, sleep
from urllib.parse import urlparse
from urllib.error import HTTPError
from urllib.request import Request, urlopen


def load_user_agent(env_path):
    """Read SEC_USER_AGENT without printing it or any other .env contents."""
    for line in Path(env_path).read_text(encoding="utf-8").splitlines():
        key, separator, value = line.partition("=")
        if separator and key.strip() == "SEC_USER_AGENT":
            value = value.strip().strip("\"'")
            if value and "@" in value:
                return value
            break
    raise ValueError("SEC_USER_AGENT is missing or does not contain a contact email")


class SecClient:
    def __init__(self, user_agent, *, interval=0.2, opener=urlopen, clock=monotonic, wait=sleep):
        if not user_agent or "@" not in user_agent:
            raise ValueError("A descriptive SEC User-Agent with contact email is required")
        if interval < 0.2:
            raise ValueError("Interval must be at least 0.2 seconds")
        self.user_agent, self.interval = user_agent, interval
        self.opener, self.clock, self.wait = opener, clock, wait
        self.last_request = None

    def get(self, url):
        parsed = urlparse(url)
        if parsed.scheme != "https" or parsed.hostname not in {"www.sec.gov", "data.sec.gov"}:
            raise ValueError("Only HTTPS SEC endpoints are supported")
        for attempt in range(3):
            if self.last_request is not None:
                self.wait(max(0.0, self.interval - (self.clock() - self.last_request)))
            request = Request(url, headers={"User-Agent": self.user_agent, "Accept-Encoding": "identity"})
            self.last_request = self.clock()
            try:
                with self.opener(request, timeout=30) as response:
                    return response.read()
            except HTTPError as exc:
                if exc.code not in {429, 500, 502, 503, 504} or attempt == 2:
                    raise
                try:
                    delay = min(60.0, max(1.0, float(exc.headers.get("Retry-After", 0))))
                except (AttributeError, TypeError, ValueError):
                    delay = 2.0 ** attempt
                self.wait(max(delay, 2.0 ** attempt))


def quarters(start, end):
    if start > end:
        raise ValueError("start date is after end date")
    year, quarter = start.year, (start.month - 1) // 3 + 1
    last = (end.year, (end.month - 1) // 3 + 1)
    while (year, quarter) <= last:
        yield year, quarter
        year, quarter = (year + 1, 1) if quarter == 4 else (year, quarter + 1)


def parse_master_index(content):
    """Parse only registration, CERT, and 8-K rows from SEC master.idx."""
    rows = []
    for line in content.splitlines():
        fields = line.split("|")
        if len(fields) != 5 or not fields[0].isdigit():
            continue
        cik, name, form, filed, path = fields
        if form not in {"10", "10/A", "10-12B", "10-12B/A", "10-12G", "10-12G/A", "CERT", "CERT/A", "CERTNAS", "CERTNYS", "CERTISE", "CERTPAC", "8-K", "8-K/A"}:
            continue
        try:
            date.fromisoformat(filed)
        except ValueError:
            continue
        rows.append({"cik": cik, "name": name, "form": form, "filed": filed,
                     "filing_url": "https://www.sec.gov/Archives/" + path})
    return rows


def discover_indexes(client, index_start, index_end):
    """Fetch selected quarterly master indexes; dates refer to filings, not distributions."""
    seen, result = set(), []
    for year, quarter in quarters(index_start, index_end):
        url = f"https://www.sec.gov/Archives/edgar/full-index/{year}/QTR{quarter}/master.idx"
        for row in parse_master_index(client.get(url).decode("utf-8", errors="replace")):
            filed = date.fromisoformat(row["filed"])
            if not index_start <= filed <= index_end or row["filing_url"] in seen:
                continue
            result.append(row)
            seen.add(row["filing_url"])
    return result


def filing_folder_index(row):
    """Map a master-index accession to the SEC filing folder's JSON index."""
    cik = str(row["cik"])
    url = urlparse(row["filing_url"])
    match = re.fullmatch(r"/Archives/edgar/data/(\d+)/(\d{10}-\d{2}-\d{6})\.txt", url.path)
    if url.scheme != "https" or url.hostname != "www.sec.gov" or not match or not cik.isdigit() or int(cik) != int(match.group(1)):
        raise ValueError("Invalid SEC master-index filing path")
    accession = match.group(2).replace("-", "")
    return f"https://www.sec.gov/Archives/edgar/data/{int(cik)}/{accession}/index.json"
