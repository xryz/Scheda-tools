"""Fixture tests for tools/pkb_date_audit.ct (stdlib unittest; run after compiling)."""
from __future__ import annotations

import os
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
GENERATED = ROOT / "bench" / "generated" / "pkb_date_audit.py"


def run_audit(root: Path) -> subprocess.CompletedProcess[str]:
    env = dict(os.environ, CLEARTEXT_PKB_ROOT=str(root))
    return subprocess.run(
        [sys.executable, str(GENERATED)],
        env=env,
        capture_output=True,
        text=True,
        timeout=30,
    )


class PkbDateAuditTests(unittest.TestCase):
    def test_clean_pkb_exits_zero(self) -> None:
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            (root / "30-projects" / "x").mkdir(parents=True)
            (root / "30-projects" / "x" / "2026-01-01-ok.md").write_text("# ok\n")
            result = run_audit(root)
            self.assertEqual(result.returncode, 0)
            self.assertIn("clean", result.stdout)

    def test_future_dated_note_is_flagged(self) -> None:
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            (root / "20-daily").mkdir(parents=True)
            (root / "20-daily" / "2099-01-01-future.md").write_text("# future\n")
            result = run_audit(root)
            self.assertEqual(result.returncode, 1)
            self.assertIn("FUTURE", result.stdout)
            self.assertIn("2099-01-01", result.stdout)


if __name__ == "__main__":
    unittest.main()
