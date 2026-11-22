"""Compute two selected measures from supplied dated inputs."""
from datetime import date
from math import isfinite


def _read(item, field):
    try:
        value = float(item[field])
        day = date.fromisoformat(item["date"])
        if not isfinite(value) or value <= 0:
            return None
        return value, day
    except (KeyError, TypeError, ValueError):
        return None


def price_change(first, last):
    start, end = _read(first, "close"), _read(last, "close")
    if not start or not end or end[1] < start[1]:
        return None
    return {"value": end[0] / start[0] - 1, "from_date": start[1].isoformat(),
            "to_date": end[1].isoformat(), "first_close": start[0], "last_close": end[0]}


def relative_size(spinoff, parent):
    child, owner = _read(spinoff, "market_value"), _read(parent, "market_value")
    if not child or not owner or child[1] != owner[1]:
        return None
    return {"value": child[0] / owner[0], "date": child[1].isoformat(),
            "spinoff_market_value": child[0], "parent_market_value": owner[0]}
