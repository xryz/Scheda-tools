# Runnable paper — PKB date audit in ClearText

Status: internal benchmark record · schema `cleartext-bench-result-v1`
Measured: 2026-12-25T04:47:30+00:00 · Tool: `tools/pkb_date_audit.ct`

## Claim

A real daily cabinet task — auditing the PKB for future-dated note filenames — can be
written in ClearText, compiled by the pinned core compiler, and run as a standalone
Python program with no third-party runtime dependencies. This is the first artifact
in the pre-release evidence set: software the cabinet actually uses, built in the
language.

## Artifact

- Source: `tools/pkb_date_audit.ct` (1615 bytes, 36 lines)
- Source SHA-256: `b6a5978345db2f9399922eb634bd94c2f51eda1ee8f535e89143697481b54794`
- Generated Python: 26521 bytes / 817 lines
- Generated SHA-256: `15dc0900efb136ddfed048a9e4d3b03a129b3af532fdbe262b8e152104394976`
- Behavior: exits 0 and prints `clean` when no note has a future `YYYY-MM-DD` filename;
  exits 1 and lists every future-dated note otherwise. Root is overridable with
  `CLEARTEXT_PKB_ROOT` (default `/opt/pkb`).

## Pinned software stack

| Field | Value |
|---|---|
| Python | 3.12.x (measured 3.12.11; flake nixpkgs supplies 3.12.12) |
| cleartext-core | 0.7.0b1 |
| cleartext-core commit | `5ec8183` (compiler source hash below) |
| core compiler source SHA-256 | `96a0048ca73f996d8f3a2f6ef34f0251abb3492ebce5b8cd8bf66561e237c9bf` |
| core uv.lock SHA-256 | `938b829d566808fbb45623050fdcb739de072df3dd044a4ac51acf5175e5bad8` |
| runtime dependencies | none (Cleartext core stdlib-only; generated Python uses stdlib for this tool) |

The software stack is fixed; the system configuration may differ between peers and
is recorded with each result.

## Measured system (this run)

- Platform: Linux-6.12.63-x86_64-with-glibc2.40
- CPU: QEMU Virtual CPU version 2.5+ × 4
- Memory: 4012488 kB total
- Host id (hashed): `677964483c1c`

## Method

`bench/measure.py --tool tools/pkb_date_audit.ct --mode cli`:

1. Verifies the running compiler software against `bench/environment.json`; refuses
   on mismatch unless `--allow-env-drift` is passed.
2. Compiles the `.ct` twice via `cleartext compile <file> --stdout`; records the first
   as **compile time** and the second as **recompile time**.
3. Runs the generated Python with the pinned interpreter; **start-to-usable** is the
   time to the first non-empty stdout chunk (the CLI's usable output), **run time** is
   wall time until process exit, and **peak RSS** comes from `os.wait4` rusage.
4. **Idle CPU** is `null` for one-shot CLI tools; service modes measure `/proc` CPU
   ticks over an idle window after readiness.
5. Writes the full record to `bench/results/` and appends `bench/results/results.jsonl`.

## Results

| Metric | Value |
|---|---:|
| Source size | 1615 bytes / 36 lines |
| Compile time | 252.7 ms |
| Recompile time | 250.22 ms |
| Start-to-usable | 217.98 ms |
| Run time | 237.58 ms |
| Peak RSS | 29.27 MB |
| Idle CPU | n/a (CLI) |
| Exit code | 0 |

Fixture tests: `tests/test_pkb_date_audit.py` (2 stdlib unittest cases: clean PKB and
future-dated note) pass.

## Reproduce

With the pinned software stack (or `environments/Dockerfile`):

```sh
git clone <cleartext-tools repo>
cd cleartext-tools
/opt/cleartext-core/.venv/bin/python bench/measure.py \
  --tool tools/pkb_date_audit.ct --mode cli
/opt/cleartext-core/.venv/bin/python -m unittest discover -s tests -v
```

A peer on different hardware should get the same exit behavior and generated Python
hash, with compile/run timings and system fields varying by machine.

## Scope and honesty

- ClearText still compiles to Python; the generated program imports stdlib modules
  emitted by the compiler.
- This first tool is a port of `~/.hermes/bin/pkb_date_audit.py`; it validates the
  pattern for internal tools before the remaining candidates (harness dashboard,
  homelab health board, daily planner renderer).
- The Docker image is defined but was not built on the measurement host (no Docker
  daemon there); the host measurement used the pinned core checkout directly.


## Second tool — ClearText harness dashboard

`tools/harness_dashboard.ct` reads the newest `compile_snapshot_full_*.json`
(`CLEARTEXT_SNAPSHOT` overrides; default scans `/root/.hermes/cache/scratch`) and
writes `dashboard/latest.html` / `dashboard/index.html` (`CLEARTEXT_DASHBOARD_DIR`
overrides). Stdlib-only; suitable for a scheduled job after each coverage run.

| Metric | Value |
|---|---:|
| Source size | 3286 bytes / 48 lines |
| Compile time | 258.18 ms |
| Recompile time | 257.64 ms |
| Start-to-usable | 203.68 ms |
| Run time | 225.67 ms |
| Peak RSS | 29.3 MB |
| Exit code | 0 |

Measured result: `bench/results/harness_dashboard-20261225T050612Z.json`. Fixture test: `tests/test_harness_dashboard.py`.


## Third tool — daily planner renderer

`tools/daily_planner_renderer.ct` prints today’s dated commitments from `CLEARTEXT_PLANNER_DIR` (default `/opt/pkb/40-projects/daily-planner`) and includes today’s day-list note when it exists; Detroit date via zoneinfo; stdlib-only.

| Metric | Value |
|---|---:|
| Source size | 1812 bytes / 37 lines |
| Compile time | 253.41 ms |
| Recompile time | 252.23 ms |
| Start-to-usable | 97.47 ms |
| Run time | 118.2 ms |
| Peak RSS | 27.26 MB |
| Exit code | 0 |

Measured result: `bench/results/daily_planner_renderer-20261225T050818Z.json`. Fixture tests: `tests/test_daily_planner_renderer.py`.


## Fourth tool — homelab health board

`tools/homelab_health_board.ct` reports root disk free/used, load average, available memory and uptime from `/proc` (overridable with `CLEARTEXT_HEALTH_PROC_DIR`), and exits 1 when free space is below `CLEARTEXT_HEALTH_MIN_FREE_GB` (default 5); stdlib-only.

| Metric | Value |
|---|---:|
| Source size | 2756 bytes / 58 lines |
| Compile time | 256.87 ms |
| Recompile time | 256.69 ms |
| Start-to-usable | 97.01 ms |
| Run time | 118.24 ms |
| Peak RSS | 27.0 MB |
| Exit code | 0 |

Measured result: `bench/results/homelab_health_board-20261225T050902Z.json`. Fixture tests: `tests/test_homelab_health_board.py`.
