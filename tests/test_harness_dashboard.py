"""Fixture tests for tools/harness_dashboard.ct."""
from __future__ import annotations

import json
import os
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
GENERATED = ROOT / "bench" / "generated" / "harness_dashboard.py"


class HarnessDashboardTests(unittest.TestCase):
    def test_renders_snapshot_numbers(self) -> None:
        with tempfile.TemporaryDirectory() as temporary:
            base = Path(temporary)
            snapshot = base / "compile_snapshot_full_v99.json"
            snapshot.write_text(json.dumps({
                "files": 10, "clean": 9, "compile_ok": 8,
                "compile_failure_count": 1, "skipped_large_closure": 2,
                "findings": 1, "parse_errors": 0, "seconds": 12.5,
            }))
            out_dir = base / "dashboard"
            env = dict(
                os.environ,
                CLEARTEXT_SNAPSHOT=str(snapshot),
                CLEARTEXT_DASHBOARD_DIR=str(out_dir),
            )
            result = subprocess.run(
                [sys.executable, str(GENERATED)],
                env=env, capture_output=True, text=True, timeout=30,
            )
            self.assertEqual(result.returncode, 0, result.stderr)
            html = (out_dir / "latest.html").read_text()
            self.assertIn("<td>compile_ok</td><td>8</td>", html)
            self.assertIn("<td>compile_failure_count</td><td>1</td>", html)


if __name__ == "__main__":
    unittest.main()
