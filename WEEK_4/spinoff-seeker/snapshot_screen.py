"""Screen previously collected facts; does not discover or verify filings."""
from datetime import date, timedelta
from scoring import rank_candidates


def screen(records, rules, as_of, window_days, *, start_date=None):
    today = date.fromisoformat(as_of)
    start = date.fromisoformat(start_date) if start_date else None
    if start and start > today:
        raise ValueError("start date must not be after the run date")
    if not isinstance(window_days, int) or isinstance(window_days, bool) or window_days < 0:
        raise ValueError("window_days must be a nonnegative integer")
    eligible, missing, future, past, before_start = [], [], [], [], []
    for record in records:
        row = dict(record)
        raw = row.get("distribution_date")
        if not raw:
            row["reason"] = "Distribution date not found"
            missing.append(row)
            continue
        try:
            distribution = date.fromisoformat(raw)
        except (ValueError, TypeError):
            row["reason"] = "Distribution date invalid"
            missing.append(row)
            continue
        if start and distribution < start:
            before_start.append(row)
            continue
        end = distribution + timedelta(days=window_days)
        row["window_end"] = end.isoformat()
        if today <= distribution:
            future.append(row)
        elif today > end:
            past.append(row)
        else:
            eligible.append(row)
    ranked, incomplete = rank_candidates(rules, eligible)
    return {"ranked": ranked, "unranked": missing + incomplete,
            "future": future, "past_window": past, "before_start": before_start}
