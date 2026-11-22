"""Deterministic building blocks for the spinoff seeker; not a complete seeker."""
from datetime import date, timedelta
from math import isfinite


def stage(as_of, distribution, window_days, *, trading=False, listing=False):
    """Return stage and, where possible, the inclusive window end."""
    if window_days < 0:
        raise ValueError("window_days must be nonnegative")
    if distribution is not None and distribution < as_of:
        end = distribution + timedelta(days=window_days)
        return ("in its window" if as_of <= end else "past it"), end
    if trading:
        return "trading", None
    if listing:
        return "listing approved", None
    return "registered", None


def first_regular_close(rows, distribution):
    """Select an explicitly regular-way close strictly after distribution."""
    eligible = []
    for row in rows:
        try:
            day = date.fromisoformat(row["date"])
            price = float(row["close"])
        except (KeyError, TypeError, ValueError):
            continue
        if day > distribution and row.get("regular_way") is True and isfinite(price) and price > 0:
            eligible.append((day, price))
    if not eligible:
        return None
    day, price = min(eligible)
    return {"date": day.isoformat(), "close": price}


def points(weights, indicators):
    """Score user-supplied binary indicators; missing values remain missing."""
    result = {}
    for name, weight in weights.items():
        weight = float(weight)
        if not isfinite(weight) or weight < 0:
            raise ValueError("weights must be finite and nonnegative")
        value = indicators.get(name)
        if value is not None and type(value) is not bool:
            raise ValueError("indicators must be true, false, or missing")
        result[name] = 0.0 if weight == 0 else None if value is None else weight if value else 0.0
    return result
