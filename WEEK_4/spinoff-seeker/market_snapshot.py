"""Build one market entry from supplied dated rows. Never invents a value.

Rows come from a reader (for example an LSEG export). A missing or nonpositive
value is left out. Analyst counts are never added here: they need a confirmed
unique-analyst source.
"""


def _good(value):
    try:
        number = float(value)
    except (TypeError, ValueError):
        return None
    return number if number == number and number not in (float("inf"), float("-inf")) and number > 0 else None


def latest_common_market_value(child_rows, parent_rows, as_of):
    child = {r["date"]: _good(r.get("market_cap")) for r in child_rows if r.get("date") and r["date"] <= as_of}
    parent = {r["date"]: _good(r.get("market_cap")) for r in parent_rows if r.get("date") and r["date"] <= as_of}
    days = sorted(d for d in child if child[d] and parent.get(d))
    return None if not days else (days[-1], child[days[-1]], parent[days[-1]])


def build_entry(ticker, child_rows, parent_rows, parent_name, regular_way_evidence, source, as_of):
    entry = {"ticker": ticker, "closes": []}
    for row in child_rows:
        close = _good(row.get("close"))
        if row.get("date") and close and row["date"] <= as_of:
            item = {"date": row["date"], "close": close}
            volume = _good(row.get("volume"))
            if volume:
                item["volume"] = volume
            entry["closes"].append(item)
    if regular_way_evidence:
        entry["regular_way_evidence"] = dict(regular_way_evidence)
    common = latest_common_market_value(child_rows, parent_rows, as_of)
    if common:
        day, child_value, parent_value = common
        entry["spinoff_market_value"] = {"date": day, "market_value": child_value, "source": source}
        entry["parent_market_value"] = {"date": day, "market_value": parent_value, "source": source,
                                        "parent_name": parent_name}
    return entry
