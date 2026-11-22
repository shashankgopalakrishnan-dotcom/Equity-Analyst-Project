"""Select prices from the existing close reader with explicit listing evidence."""
from datetime import date, timedelta
from importlib.util import module_from_spec, spec_from_file_location
from pathlib import Path
from seeker_core import first_regular_close


def load_close_reader(path=None):
    if path is None:
        root = Path(__file__).resolve().parents[2]
        path = root / "WEEK_3/week3_process_demo/src/week3_process_demo/closes_reader.py"
    spec = spec_from_file_location("lab06_existing_closes_reader", path)
    if spec is None or spec.loader is None:
        raise FileNotFoundError("Existing closes reader could not be loaded")
    module = module_from_spec(spec)
    spec.loader.exec_module(module)
    return module.get_official_daily_closes


def first_post_distribution_close(reader, ticker, distribution, as_of, evidence):
    if not evidence or evidence.get("status") != "confirmed" or not evidence.get("filing") or not evidence.get("section"):
        return None
    try:
        regular_start = date.fromisoformat(evidence["date"])
    except (KeyError, TypeError, ValueError):
        return None
    start = max(distribution + timedelta(days=1), regular_start)
    if start > as_of:
        return None
    rows = reader(ticker, start, as_of)
    if not isinstance(rows, list):
        return None
    identified = []
    for source in rows:
        row = dict(source)
        try:
            row["regular_way"] = date.fromisoformat(row["date"]) >= regular_start
        except (KeyError, TypeError, ValueError):
            continue
        identified.append(row)
    result = first_regular_close(identified, distribution)
    if result is not None:
        result["regular_way_evidence"] = dict(evidence)
    return result
