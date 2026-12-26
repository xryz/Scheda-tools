# Runnable paper — ClearText internal tools

Measured: latest runs in `bench/results/` (schema `cleartext-bench-result-v1`).

## Claim

Four real cabinet tools are written in ClearText, compiled by the pinned core compiler, and run as
thin Python mains importing a shared runtime prelude. Each is fixture-tested and measured with a
reproducible harness; the software stack is locked in `bench/environment.json`.

## Shared runtime architecture

Generated Python emits a thin main (`from cleartext.runtime import *`) plus the converted CT
program; the prelude of stdlib imports and helper definitions lives once in
`cleartext-core/src/cleartext/runtime.py` (installed with the core). Shared CT helpers
(`tools/helpers/common.ct`: Detroit date, report text join) are flattened into the mains that use them.

## Pinned software stack

- Python: 3.12 (exact patch per result; flake 3.12.12 / uv venv 3.12.11)
- cleartext-core: 0.7.0b1 at `9ff9264`
- core compiler source SHA-256: `2a23871566d045e2c5c7312e35a482a8340c34a444984aea32e2fb4f6a7e4366`
- core `uv.lock` SHA-256: `938b829d566808fbb45623050fdcb739de072df3dd044a4ac51acf5175e5bad8`
- environment contract: `bench/environment.json` (measure.py refuses drift)


## PKB date auditor

Flags future-dated note filenames; root via CLEARTEXT_PKB_ROOT.

| Metric | Value |
|---|---:|
| Source size | 1475 bytes / 35 lines |
| Generated Python | 3472 bytes / 48 lines |
| Compile time | 249.75 ms |
| Recompile time | 249.87 ms |
| Start-to-usable | 511.09 ms |
| Run time | 539.88 ms |
| Peak RSS | 31.06 MB |
| Exit code | 0 |

Result: `bench/results/pkb_date_audit-20261226T044044Z.json` · source SHA-256 `a97afcd6103cd04b1a9cd9bced21b5fecf281dfd4b5b3214fc6d84045b5d0eba` · generated SHA-256 `84aebd77e15d10fe1b0e349ec03a35a025626c5d4295f0ce14cb095793c27175`.


## ClearText harness dashboard

Renders newest compile snapshot JSON to dashboard/latest.html/index.html.

| Metric | Value |
|---|---:|
| Source size | 3286 bytes / 48 lines |
| Generated Python | 4988 bytes / 43 lines |
| Compile time | 255.81 ms |
| Recompile time | 257.37 ms |
| Start-to-usable | 460.18 ms |
| Run time | 489.49 ms |
| Peak RSS | 32.19 MB |
| Exit code | 1 |

Result: `bench/results/harness_dashboard-20261226T044045Z.json` · source SHA-256 `6011b6abe2a267403ec5b46d5e3be3e6075b0dc19d0560ac362df178c4b76856` · generated SHA-256 `cdb22d3ea32de264de10cdb3ad4bc119f10f152493f99b986078e59a0db0b6cb`.


## Daily planner renderer

Prints today’s dated commitments and day-list note.

| Metric | Value |
|---|---:|
| Source size | 1665 bytes / 36 lines |
| Generated Python | 3981 bytes / 50 lines |
| Compile time | 250.33 ms |
| Recompile time | 250.85 ms |
| Start-to-usable | 257.57 ms |
| Run time | 285.62 ms |
| Peak RSS | 28.99 MB |
| Exit code | 0 |

Result: `bench/results/daily_planner_renderer-20261226T044046Z.json` · source SHA-256 `7ecfff2799de5b266708f4f4bdd0d5cbef760867dc3e72c651d07b676aa9d967` · generated SHA-256 `60d019eb993f989d06ace38232600858bf053fefb59801fdff443ced04f4aa7b`.


## Homelab health board

Disk free/used, load, memory, uptime; exits 1 below threshold.

| Metric | Value |
|---|---:|
| Source size | 2769 bytes / 59 lines |
| Generated Python | 6193 bytes / 68 lines |
| Compile time | 260.46 ms |
| Recompile time | 256.23 ms |
| Start-to-usable | 254.4 ms |
| Run time | 281.48 ms |
| Peak RSS | 28.67 MB |
| Exit code | 0 |

Result: `bench/results/homelab_health_board-20261226T044047Z.json` · source SHA-256 `14a0e6749fa08859355e10830109e48570cf4df75684faa7b3a73c50b09a7956` · generated SHA-256 `00ee4c5a5de8deb804d289d8acc9a00bc68d17182d0c60408381c1bbd02a130b`.


## Reproduce

```sh
/opt/cleartext-core/.venv/bin/python bench/measure.py --tool tools/pkb_date_audit.ct --mode cli
/opt/cleartext-core/.venv/bin/python -m unittest discover -s tests -v
```

Environments: `flake.nix` + `flake.lock`, `environments/Dockerfile`, `environments/Dockerfile.local`
+ `build-local.sh`, and `bench/environment.json`.


## Cross-host verification

- **NixOS homelab (x86_64-linux):** `nix develop` flake shell builds ClearText from source; Python 3.12.12; all four tools measured. `nix build .#default` produces `cleartext-0.7.0b1` and its CLI runs.
- **macOS arm64 / Colima Linux 29.5.2:** local-context Docker build (`environments/build-local.sh`) ran the PKB auditor in-container with exit 0 and matched the compiler source hash; `nixos/nix` arm64 container ran the flake shell successfully.
- **Desktop / WSL2:** probed; Docker Desktop Linux engine not running and WSL has no Docker/Nix integration yet, so not yet verified there.
