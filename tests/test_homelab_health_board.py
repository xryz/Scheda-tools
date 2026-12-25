"""Fixture tests for tools/homelab_health_board.ct."""
from __future__ import annotations

import os
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
GENERATED = ROOT / "bench" / "generated" / "homelab_health_board.py"


def run_board(proc_dir: Path, threshold: str) -> subprocess.CompletedProcess[str]:
    env = dict(
        os.environ,
        CLEARTEXT_HEALTH_PROC_DIR=str(proc_dir),
        CLEARTEXT_HEALTH_MIN_FREE_GB=threshold,
    )
    return subprocess.run(
        [sys.executable, str(GENERATED)],
        env=env, capture_output=True, text=True, timeout=30,
    )


class HomelabHealthBoardTests(unittest.TestCase):
    def test_reads_proc_metrics_and_healthy(self) -> None:
        with tempfile.TemporaryDirectory() as temporary:
            proc = Path(temporary)
            (proc / "loadavg").write_text("0.42 0.30 0.20 1/123 4567\n")
            (proc / "meminfo").write_text("MemTotal: 2000000 kB\nMemAvailable:   1500000 kB\n")
            (proc / "uptime").write_text("12345.67 100.00\n")
            result = run_board(proc, "0")
            self.assertEqual(result.returncode, 0, result.stderr)
            self.assertIn("load 1m: 0.42", result.stdout)
            self.assertIn("memory available: 1500000 kB", result.stdout)
            self.assertIn("uptime: 12345.67 seconds", result.stdout)
            self.assertIn("status: healthy", result.stdout)

    def test_warns_when_free_space_below_threshold(self) -> None:
        with tempfile.TemporaryDirectory() as temporary:
            proc = Path(temporary)
            (proc / "loadavg").write_text("0.1 0.1 0.1 1/1 1\n")
            result = run_board(proc, "999999")
            self.assertEqual(result.returncode, 1)
            self.assertIn("WARNING: root free space", result.stdout)


if __name__ == "__main__":
    unittest.main()
