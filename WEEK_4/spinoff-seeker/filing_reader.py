"""Read SEC filing-folder documents and record narrow sourced evidence."""
import json
import re
from html.parser import HTMLParser
from event_evidence import distribution_date_evidence, parent_name_evidence
from extract import filing_documents


class TextParser(HTMLParser):
    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.parts = []
        self.hidden = 0

    def handle_starttag(self, tag, attrs):
        if tag.lower() in {"script", "style"}:
            self.hidden += 1

    def handle_endtag(self, tag):
        if tag.lower() in {"script", "style"} and self.hidden:
            self.hidden -= 1

    def handle_data(self, data):
        if not self.hidden:
            self.parts.append(data)

    def text(self):
        return re.sub(r"\s+", " ", " ".join(self.parts)).strip()


def read_filing_folder(client, index_url):
    index = json.loads(client.get(index_url).decode("utf-8"))
    docs = filing_documents(index_url, index)
    has_html = any(re.search(r"\.html?$", url, re.I) for url in docs)
    skipped = [url for url in docs if has_html and re.search(r"/\d{10}-\d{2}-\d{6}\.txt$", url)]
    docs = [url for url in docs if url not in skipped]
    statement = False
    events, parent_candidates, errors, examined = [], [], [], []
    for url in docs:
        try:
            raw = client.get(url).decode("utf-8", errors="replace")
            parser = TextParser()
            parser.feed(raw)
            text = parser.text()
            examined.append(url)
            if "information statement" in text[:30000].lower():
                statement = True
            events.extend(distribution_date_evidence(text, url, "filing text"))
            parent_candidates.extend(parent_name_evidence(text, url, "filing text"))
        except (ValueError, OSError, NotImplementedError) as exc:
            errors.append({"filing": url, "error_type": type(exc).__name__})
    # A successful folder scan alone does not prove an information statement
    # is absent: an unsupported attachment may contain it.
    return {"information_statement_found": True if statement else None,
            "documents_examined": examined, "date_evidence": events,
            "parent_candidates": parent_candidates, "skipped_documents": skipped, "errors": errors}
