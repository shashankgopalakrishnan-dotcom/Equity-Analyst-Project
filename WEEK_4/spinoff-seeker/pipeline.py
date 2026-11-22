"""Combine a previously collected snapshot with rules; no live collection."""
from report import make_report
from snapshot_screen import screen


def run_snapshot(snapshot, rules, as_of, window_days, *, start_date=None):
    candidates, dropped, watch, unresolved = [], [], [], []
    for source in snapshot.get("candidates", []):
        row = dict(source)
        if row.get("disposition") == "dropped":
            if row.get("reason") and row.get("filing"):
                dropped.append(row)
            else:
                row["reason"] = "missing exclusion evidence"
                unresolved.append(row)
        elif row.get("stage") in ("registered", "listing approved") and not row.get("distribution_date"):
            watch.append(row)
        else:
            candidates.append(row)
    result = screen(candidates, rules, as_of, window_days, start_date=start_date)
    for row in result["future"]:
        if row.get("stage") in ("registered", "listing approved"):
            watch.append(row)
        else:
            row["reason"] = "Distribution not yet completed; trading status needs review"
            unresolved.append(row)
    limitations = list(snapshot.get("limitations", []))
    limitations.append("Screen uses the supplied snapshot; filing collection and source verification are not performed by this function.")
    return make_report(as_of, snapshot.get("price_date"), snapshot.get("index_date"),
                       result["ranked"], watch, dropped, unresolved + result["unranked"], limitations)
