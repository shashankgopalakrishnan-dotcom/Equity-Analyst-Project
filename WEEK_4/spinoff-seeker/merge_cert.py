"""Link historical registration metadata discovered for CERT-only CIKs."""
import re
from urllib.parse import urlparse
from filing_links import REGISTRATIONS


def merge_registration_rows(index_rows, cert_result):
    rows = [dict(row) for row in index_rows]
    seen = {row.get("filing_url") for row in rows}
    for candidate in cert_result.get("candidates", []):
        cik = str(candidate.get("cik", ""))
        if not cik.isdigit():
            continue
        certificates = candidate.get("certificates") or []
        name = next((row.get("name") for row in certificates if row.get("name")), "not available")
        for cert in certificates:
            if cert.get("filing_url") not in seen:
                rows.append(dict(cert))
                seen.add(cert.get("filing_url"))
        for registration in candidate.get("registrations") or []:
            parsed = urlparse(registration.get("filing", ""))
            match = re.fullmatch(r"/Archives/edgar/data/(\d+)/(\d{18})/[A-Za-z0-9_.-]+", parsed.path)
            if (parsed.scheme != "https" or parsed.hostname != "www.sec.gov" or not match or
                    int(match.group(1)) != int(cik) or registration.get("form") not in REGISTRATIONS):
                continue
            accession = match.group(2)
            filename = f"{accession[:10]}-{accession[10:12]}-{accession[12:]}.txt"
            url = f"https://www.sec.gov/Archives/edgar/data/{int(cik)}/{filename}"
            if url not in seen:
                rows.append({"cik": str(int(cik)), "name": name, "form": registration["form"],
                             "filed": registration["filed"], "filing_url": url})
                seen.add(url)
    return rows
