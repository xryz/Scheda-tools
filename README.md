# Scheda internal tools

## Support Scheda

If Scheda is useful to you, you can leave a tip on Ko-fi: <https://ko-fi.com/kris690383>.

Internal software written in Scheda, built and measured by the cabinet as the
pre-public-release proof that the language is used daily.

## Tools

| Tool | Source | Status |
|---|---|---|
| PKB date auditor | `tools/pkb_date_audit.ct` | implemented, tested, measured |
| Scheda harness dashboard | `tools/harness_dashboard.ct` | implemented, tested, measured |
| Homelab health board | `tools/homelab_health_board.ct` | implemented, tested, measured |
| Daily planner renderer | `tools/daily_planner_renderer.ct` | implemented, tested, measured |
| Scheda tools status | `tools/tools_status.ct` | implemented, tested, measured |

All four candidates are implemented, fixture-tested, and emitted as thin Python mains importing the shared `scheda.runtime` prelude (see core `src/scheda/runtime.py`). The PKB auditor is a direct port of `~/.hermes/bin/pkb_date_audit.py`; it reads
`SCHEDA_PKB_ROOT` (default `/opt/pkb`) and exits 1 when a note filename carries
a future `YYYY-MM-DD` date, so it can run from cron or a pre-commit check.

## Scheduled run

Live cabinet schedule: Hermes cron job `45c14ae17d71` ("Scheda internal tools daily run")
runs `/root/.hermes/scripts/scheda_tools_daily.py` every day at 8am, executing all four
generated tools and appending one `scheda-tool-usage-v1` record per tool to
`bench/results/usage.jsonl` (delivery local; no LLM). The first manual run on 2026-12-25 is in
that log: all four tools exited 0.

## Shared Scheda helper

`tools/helpers/common.ct` provides `detroit today`, `report text`, and `environment fallback`, used
by all four tools (Scheda `use helpers.common.` flattens them into each generated main). The
harness dashboard reads the durable snapshot directory `/root/work/scheda-snapshots` (latest:
v34, compile_ok 738 / failures 11).

## Reproducible measurement

The software stack is pinned in `bench/environment.json` and `flake.nix` (Python 3.12.11,
scheda-core commit, uv.lock hash) and in `environments/Dockerfile`. System
hardware/OS are recorded per result but are not part of the software lock.

```sh
# compile, run and measure the PKB auditor
/opt/scheda-core/.venv/bin/python bench/measure.py --tool tools/pkb_date_audit.ct --mode cli

# fixture tests (stdlib unittest)
/opt/scheda-core/.venv/bin/python -m unittest discover -s tests -v
```

`bench/measure.py` refuses to run when the compiler software does not match the
pinned environment (pass `--allow-env-drift` only to inspect a drifted system).
Results land in `bench/results/` as one JSON file per run plus `results.jsonl`.
The runnable write-up for the first tool is `PAPER.md`.

## License

Apache-2.0. See `LICENSE` and `NOTICE`.
