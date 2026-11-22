"""Point-in-time safeguards for supplied WRDS identifier-link records."""
from datetime import date


def valid_observation(observed, as_of):
    try:
        return date.fromisoformat(observed) <= date.fromisoformat(as_of)
    except (TypeError, ValueError):
        return False


def select_link(links, permno, as_of):
    """Accept only one date-valid WRDS link with the highest match score (0)."""
    target = date.fromisoformat(as_of)
    matches = []
    for row in links:
        try:
            if int(row["permno"]) != int(permno) or int(row["score"]) != 0:
                continue
            if date.fromisoformat(row["sdate"]) <= target <= date.fromisoformat(row["edate"]) and row["ticker"]:
                matches.append(row)
        except (KeyError, ValueError, TypeError):
            continue
    # Even high-quality ties require further review; never guess an identity.
    return dict(matches[0]) if len(matches) == 1 else None
