# Runnable paper — ClearText internal tools

Measured: latest runs in `bench/results/` (schema `cleartext-bench-result-v1`).

## Claim

Four real cabinet tools are written in ClearText, compiled by the pinned core compiler, and run as
thin Python mains importing a shared runtime prelude. Each is fixture-tested and measured with a
reproducible harness; the software stack is locked in `bench/environment.json`.

## Shared runtime architecture

Generated Python now emits a thin main (`from cleartext.runtime import *`) plus the converted CT
program; the 791-line prelude of stdlib imports and helper definitions lives once in
`cleartext-core/src/cleartext/runtime.py` (installed with the core). Current generated mains:
pkb 30 lines, dashboard 43, planner 32, health board 48 (previously ~820 lines each).

## Pinned software stack

- Python: 3.12 (exact patch per result; flake 3.12.12 / uv venv 3.12.11)
- cleartext-core: 0.7.0b1 at `8b82ab0`
- core compiler source SHA-256: `91f4283b7ede0d2efffa16af9a11fa55c2b33e9396ddf5294958364782a21136`
- core `uv.lock` SHA-256: `938b829d566808fbb45623050fdcb739de072df3dd044a4ac51acf5175e5bad8`
- environment contract: `bench/environment.json` (measure.py refuses drift)


## PKB date auditor

Exits 1 on future-dated note filenames; root via CLEARTEXT_PKB_ROOT.

| Metric | Value |
|---|---:|
| Source size | 1615 bytes / 36 lines |
| Generated Python | 2535 bytes / 30 lines |
| Compile time | 250.72 ms |
| Recompile time | 248.56 ms |
| Start-to-usable | 383.92 ms |
| Run time | 411.87 ms |
| Peak RSS | 31.36 MB |
| Exit code | 0 |

Result: `bench/results/pkb_date_audit-20261225T195719Z.json` · source SHA-256 `b6a5978345db2f9399922eb634bd94c2f51eda1ee8f535e89143697481b54794` · generated SHA-256 `b28e6685f65dad1a073b5236f7dd0670d9c44f457896755fbaced71957d80674`.


## ClearText harness dashboard

Renders newest compile snapshot JSON to dashboard/latest.html/index.html.

| Metric | Value |
|---|---:|
| Source size | 3286 bytes / 48 lines |
| Generated Python | 4988 bytes / 43 lines |
| Compile time | 260.79 ms |
| Recompile time | 254.5 ms |
| Start-to-usable | 455.73 ms |
| Run time | 484.08 ms |
| Peak RSS | 32.37 MB |
| Exit code | 0 |

Result: `bench/results/harness_dashboard-20261225T195720Z.json` · source SHA-256 `6011b6abe2a267403ec5b46d5e3be3e6075b0dc19d0560ac362df178c4b76856` · generated SHA-256 `cdb22d3ea32de264de10cdb3ad4bc119f10f152493f99b986078e59a0db0b6cb`.


## Daily planner renderer

Prints today’s dated commitments and day-list note.

| Metric | Value |
|---|---:|
| Source size | 1812 bytes / 37 lines |
| Generated Python | 3137 bytes / 32 lines |
| Compile time | 252.01 ms |
| Recompile time | 248.8 ms |
| Start-to-usable | 259.92 ms |
| Run time | 288.06 ms |
| Peak RSS | 29.21 MB |
| Exit code | 0 |

Result: `bench/results/daily_planner_renderer-20261225T195720Z.json` · source SHA-256 `9215bb48960385649e6df088514d884111aebc15f24a26a079a2d0e081903485` · generated SHA-256 `df2050d95f6db608bdfe114081658fdabd465d333280fdab5494476a400827bb`.


## Homelab health board

Disk free/used, load, memory, uptime; exits 1 below threshold.

| Metric | Value |
|---|---:|
| Source size | 2756 bytes / 58 lines |
| Generated Python | 5034 bytes / 48 lines |
| Compile time | 252.82 ms |
| Recompile time | 254.41 ms |
| Start-to-usable | 256.41 ms |
| Run time | 284.25 ms |
| Peak RSS | 28.77 MB |
| Exit code | 0 |

Result: `bench/results/homelab_health_board-20261225T195721Z.json` · source SHA-256 `6d33bfcb441b8f33cfe992de2673a07144eb1777b979dca8f85177c88b00dbc9` · generated SHA-256 `26282ee829c8a239b4adf54c41e3fe3e2debc8ce4caf9573638091f78616ed6b`.


## Reproduce

```sh
/opt/cleartext-core/.venv/bin/python bench/measure.py --tool tools/pkb_date_audit.ct --mode cli
/opt/cleartext-core/.venv/bin/python -m unittest discover -s tests -v
```

Environments: `flake.nix` + `flake.lock` (nixpkgs pinned, NixOS-native), `environments/Dockerfile`
(devpod/OCI), and `bench/environment.json` (software hash contract). System hardware/OS are recorded
per result and may differ between peers.
