"""Fixture tests for tools/tools_status.ct."""
from __future__ import annotations

import json
import os
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
GENERATED = ROOT / "bench" / "generated" / "tools_status.py"


class ToolsStatusTests(unittest.TestCase):
    def _run(self, records: list[dict]) -> subprocess.CompletedProcess[str]:
        with tempfile.TemporaryDirectory() as temporary:
            log_path = Path(temporary) / "usage.jsonl"
            log_path.write_text(
                "".join(json.dumps(record) + "\n" for record in records),
                encoding="utf-8",
            )
            env = dict(os.environ, CLEARTEXT_USAGE_LOG=str(log_path))
            return subprocess.run(
                [sys.executable, str(GENERATED)],
                env=env,
                capture_output=True,
                text=True,
                timeout=30,
            )

    def test_reports_latest_records_for_all_tools(self) -> None:
        records = [
            {
                "schema": "cleartext-tool-usage-v1",
                "ran_at": "2026-12-26T08:00:00+00:00",
                "tool": tool,
                "exit_code": 0,
                "duration_ms": 300.0,
            }
            for tool in (
                "pkb_date_audit",
                "harness_dashboard",
                "daily_planner_renderer",
                "homelab_health_board",
            )
        ]
        result = self._run(records)
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
        self.assertIn("pkb_date_audit: exit 0 in 300.0 ms", result.stdout)

    def test_missing_tool_is_a_problem(self) -> None:
        result = self._run([
            {
                "schema": "cleartext-tool-usage-v1",
                "ran_at": "2026-12-26T08:00:00+00:00",
                "tool": "pkb_date_audit",
                "exit_code": 0,
                "duration_ms": 300.0,
            }
        ])
        self.assertEqual(result.returncode, 1)
        self.assertIn("harness_dashboard: no usage record", result.stdout)


if __name__ == "__main__":
    unittest.main()
