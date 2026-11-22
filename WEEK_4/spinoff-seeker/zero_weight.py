"""Compare an unchanged snapshot under original and zero-weight scoring."""
from copy import deepcopy
import hashlib
import json
from snapshot_screen import screen


def _point_rows(result):
    rows = {}
    for row in result["ranked"] + result["unranked"]:
        if "points" not in row:
            continue
        identity = str(row.get("cik") or row.get("name") or "")
        if not identity or identity in rows:
            raise ValueError("Candidate identities must be present and unique")
        rows[identity] = row["points"]
    return rows


def compare_zero_weight(records, rules, factor, as_of, window_days, start_date):
    if factor not in rules:
        raise ValueError("Unknown factor")
    changed = deepcopy(rules)
    changed[factor]["weight"] = 0
    first = screen(records, rules, as_of, window_days, start_date=start_date)
    second = screen(records, changed, as_of, window_days, start_date=start_date)
    before, after = _point_rows(first), _point_rows(second)
    if before.keys() != after.keys():
        raise ValueError("Comparison did not use the same scored candidate set")
    unchanged = all({k: v for k, v in before[key].items() if k != factor} ==
                    {k: v for k, v in after[key].items() if k != factor} for key in before)
    fingerprint = hashlib.sha256(json.dumps(records, sort_keys=True, separators=(",", ":"), allow_nan=False).encode("utf-8")).hexdigest()
    return {"disabled_factor": factor, "candidate_count": len(before), "snapshot_sha256": fingerprint,
            "comparison_performed": bool(before),
            "disabled_points_zero": all(after[key].get(factor) == 0 for key in after),
            "other_points_unchanged": unchanged, "original": first, "zero_weight": second}
