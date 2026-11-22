"""Score measured factors using explicitly provided binary threshold rules."""
from math import isfinite


def score_candidate(rules, values):
    result = {}
    for name, rule in rules.items():
        try:
            threshold, weight = float(rule["threshold"]), float(rule["weight"])
            direction = rule["direction"]
        except (KeyError, TypeError, ValueError) as exc:
            raise ValueError(f"Invalid scoring rule for {name}") from exc
        if direction not in {"lower", "higher"} or not isfinite(threshold) or not isfinite(weight) or weight < 0:
            raise ValueError(f"Invalid scoring rule for {name}")
        raw = values.get(name)
        if weight == 0:
            result[name] = 0.0
        elif raw is None:
            result[name] = None
        else:
            try:
                value = float(raw)
            except (TypeError, ValueError) as exc:
                raise ValueError(f"Invalid measurement for {name}") from exc
            if not isfinite(value):
                raise ValueError(f"Invalid measurement for {name}")
            qualifies = value <= threshold if direction == "lower" else value >= threshold
            result[name] = weight if qualifies else 0.0
    return result


def rank_candidates(rules, candidates):
    if not rules and candidates:
        raise ValueError("At least one factor rule is required to rank candidates")
    ranked, unranked = [], []
    for candidate in candidates:
        row = dict(candidate)
        row["points"] = score_candidate(rules, row.get("values", {}))
        missing = [key for key, value in row["points"].items() if value is None]
        missing.extend(key for key in ("distribution_date", "window_end") if not row.get(key))
        if missing:
            row["reason"] = "Missing factor data: " + ", ".join(missing)
            unranked.append(row)
        else:
            row["total"] = sum(row["points"].values())
            ranked.append(row)
    ranked.sort(key=lambda row: (-row["total"], row.get("name", "")))
    return ranked, unranked
