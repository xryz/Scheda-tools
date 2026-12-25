"""Fixture tests for tools/daily_planner_renderer.ct."""
from __future__ import annotations

import datetime
import os
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path
from zoneinfo import ZoneInfo

ROOT = Path(__file__).resolve().parents[1]
GENERATED = ROOT / "bench" / "generated" / "daily_planner_renderer.py"


def today_detroit() -> str:
    return datetime.datetime.now(ZoneInfo("America/Detroit")).strftime("%Y-%m-%d")


class DailyPlannerRendererTests(unittest.TestCase):
    def test_lists_todays_commitments_and_day_list(self) -> None:
        today = today_detroit()
        with tempfile.TemporaryDirectory() as temporary:
            planner = Path(temporary)
            (planner / "appointments.md").write_text(
                f"- **{today} 17:30** — test appointment\n"
                "- **1999-01-01 09:00** — old appointment\n"
            )
            (planner / f"{today}-day-list.md").write_text("focus block: ClearText\n")
            env = dict(os.environ, CLEARTEXT_PLANNER_DIR=str(planner))
            result = subprocess.run(
                [sys.executable, str(GENERATED)],
                env=env, capture_output=True, text=True, timeout=30,
            )
            self.assertEqual(result.returncode, 0, result.stderr)
            self.assertIn(f"# Daily planner — {today}", result.stdout)
            self.assertIn("test appointment", result.stdout)
            self.assertNotIn("old appointment", result.stdout)
            self.assertIn("focus block: ClearText", result.stdout)

    def test_reports_no_commitments_when_ledger_empty(self) -> None:
        with tempfile.TemporaryDirectory() as temporary:
            planner = Path(temporary)
            (planner / "appointments.md").write_text("- **1999-01-01** — old\n")
            env = dict(os.environ, CLEARTEXT_PLANNER_DIR=str(planner))
            result = subprocess.run(
                [sys.executable, str(GENERATED)],
                env=env, capture_output=True, text=True, timeout=30,
            )
            self.assertEqual(result.returncode, 0, result.stderr)
            self.assertIn("No dated commitments for today.", result.stdout)


if __name__ == "__main__":
    unittest.main()
