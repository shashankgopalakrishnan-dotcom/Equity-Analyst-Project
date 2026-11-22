import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path


class SnapshotCliTests(unittest.TestCase):
    def test_runs_from_saved_snapshot_and_writes_dated_report(self):
        script = Path(__file__).with_name("snapshot_cli.py")
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            snapshot = {"index_date": "2025-02-01", "price_date": "2025-01-31", "candidates": [
                {"name": "Example", "distribution_date": "2025-01-01", "values": {"x": 1}}]}
            rules = {"window_days": 90, "factors": {"x": {"direction": "lower", "threshold": 2, "weight": 3}}}
            (root / "snapshot.json").write_text(json.dumps(snapshot))
            (root / "rules.json").write_text(json.dumps(rules))
            result = subprocess.run([sys.executable, str(script), "--snapshot", str(root / "snapshot.json"),
                                     "--factors", str(root / "rules.json"), "--start", "2025-01-01",
                                     "--as-of", "2025-02-01", "--output-dir", str(root)],
                                    text=True, capture_output=True, check=True)
            output = Path(result.stdout.strip()).read_text()
            self.assertIn("Example", output)
            self.assertIn("x: 3.0", output)
            self.assertTrue(output.endswith("screens, not recommendations"))

    def test_blank_factor_file_fails(self):
        script = Path(__file__).with_name("snapshot_cli.py")
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            (root / "snapshot.json").write_text('{"candidates": []}')
            (root / "rules.json").write_text('{"window_days": 90, "factors": {}}')
            result = subprocess.run([sys.executable, str(script), "--snapshot", str(root / "snapshot.json"),
                                     "--factors", str(root / "rules.json"), "--start", "2025-01-01",
                                     "--as-of", "2025-02-01", "--output-dir", str(root)],
                                    text=True, capture_output=True)
            self.assertNotEqual(result.returncode, 0)
            self.assertEqual(list(root.glob("screen_*.md")), [])


if __name__ == "__main__": unittest.main()
