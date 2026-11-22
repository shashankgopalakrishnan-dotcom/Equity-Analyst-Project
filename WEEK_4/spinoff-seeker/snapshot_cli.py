"""Run the scoring/report prototype against an already prepared JSON snapshot.

This is not a live EDGAR seeker. It does not collect or verify the snapshot.
"""
import argparse
import json
from datetime import date, datetime
from pathlib import Path
from pipeline import run_snapshot


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--snapshot", type=Path, required=True)
    parser.add_argument("--factors", type=Path, required=True)
    parser.add_argument("--start", required=True)
    parser.add_argument("--as-of", default=date.today().isoformat())
    parser.add_argument("--output-dir", type=Path, required=True)
    args = parser.parse_args()
    snapshot = json.loads(args.snapshot.read_text(encoding="utf-8"))
    config = json.loads(args.factors.read_text(encoding="utf-8"))
    factors = config.get("factors")
    if not isinstance(factors, dict) or not factors:
        parser.error("A nonempty factors object is required")
    if "window_days" not in config:
        parser.error("window_days is required")
    output = run_snapshot(snapshot, factors, args.as_of, config["window_days"], start_date=args.start)
    args.output_dir.mkdir(parents=True, exist_ok=True)
    path = args.output_dir / ("screen_" + datetime.now().strftime("%Y%m%d_%H%M%S_%f") + ".md")
    path.write_text(output, encoding="utf-8")
    print(path)


if __name__ == "__main__":
    main()
