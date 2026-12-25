# ClearText internal tools

Internal software written in ClearText, built and measured by the cabinet as the
pre-public-release proof that the language is used daily.

## Tools

| Tool | Source | Status |
|---|---|---|
| PKB date auditor | `tools/pkb_date_audit.ct` | implemented, tested, measured |
| ClearText harness dashboard | `tools/harness_dashboard.ct` | implemented, tested, measured |
| Homelab health board | `tools/homelab_health_board.ct` | implemented, tested, measured |
| Daily planner renderer | `tools/daily_planner_renderer.ct` | implemented, tested, measured |

All four candidates are now implemented and fixture-tested. The PKB auditor is a direct port of `~/.hermes/bin/pkb_date_audit.py`; it reads
`CLEARTEXT_PKB_ROOT` (default `/opt/pkb`) and exits 1 when a note filename carries
a future `YYYY-MM-DD` date, so it can run from cron or a pre-commit check.

## Reproducible measurement

The software stack is pinned in `bench/environment.json` (Python 3.12.11,
cleartext-core commit, uv.lock hash) and in `environments/Dockerfile`. System
hardware/OS are recorded per result but are not part of the software lock.

```sh
# compile, run and measure the PKB auditor
/opt/cleartext-core/.venv/bin/python bench/measure.py --tool tools/pkb_date_audit.ct --mode cli

# fixture tests (stdlib unittest)
/opt/cleartext-core/.venv/bin/python -m unittest discover -s tests -v
```

`bench/measure.py` refuses to run when the compiler software does not match the
pinned environment (pass `--allow-env-drift` only to inspect a drifted system).
Results land in `bench/results/` as one JSON file per run plus `results.jsonl`.
The runnable write-up for the first tool is `PAPER.md`.
