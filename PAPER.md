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
(`tools/helpers/common.ct`: Detroit date, report text join, environment fallback) are flattened into
the mains that use them.

## Pinned software stack

- Python: 3.12
- cleartext-core: 0.7.0b1 at `9ff9264`
- core compiler source SHA-256: `b9e09adb3472734ac8d6a1685abee0299fb2a95b6d4a164ba84e433c3d831cfd`
- core `uv.lock` SHA-256: `938b829d566808fbb45623050fdcb739de072df3dd044a4ac51acf5175e5bad8`
- environment contract: `bench/environment.json` (measure.py refuses drift)


## PKB date auditor

Flags future-dated note filenames; root via CLEARTEXT_PKB_ROOT.

| Metric | Value |
|---|---:|
| Source size | 1472 bytes / 35 lines |
| Generated Python | 3934 bytes / 57 lines |
| Compile time | 253.31 ms |
| Recompile time | 254.15 ms |
| Start-to-usable | 495.55 ms |
| Run time | 524.13 ms |
| Peak RSS | 31.19 MB |
| Exit code | 0 |

Result: `bench/results/pkb_date_audit-20261226T211418Z.json` · source SHA-256 `b24e60adab590bed5b2d3b3a5723a39ec225085102487d4c2cf8d28b4bf8ce31` · generated SHA-256 `1892d88f9985439ed3f5b7b7f3f35acaefe85a7c44f589085c8cec06f2368930`.


## ClearText harness dashboard

Renders newest compile snapshot JSON to dashboard/latest.html/index.html.

| Metric | Value |
|---|---:|
| Source size | 3345 bytes / 50 lines |
| Generated Python | 6559 bytes / 73 lines |
| Compile time | 261.99 ms |
| Recompile time | 262.97 ms |
| Start-to-usable | 266.02 ms |
| Run time | 296.06 ms |
| Peak RSS | 28.83 MB |
| Exit code | 0 |

Result: `bench/results/harness_dashboard-20261226T211419Z.json` · source SHA-256 `c4ce3ea6a8f608580ff49b0bcd2c57bd531b1d9551ab5c73effc4b0e696c82bd` · generated SHA-256 `ec00f47146b5d9211fda93000ad9802d2861e040c02008f91218a3c867614a02`.


## Daily planner renderer

Prints today’s dated commitments and day-list note.

| Metric | Value |
|---|---:|
| Source size | 1662 bytes / 36 lines |
| Generated Python | 4443 bytes / 59 lines |
| Compile time | 259.74 ms |
| Recompile time | 261.92 ms |
| Start-to-usable | 262.95 ms |
| Run time | 292.66 ms |
| Peak RSS | 29.23 MB |
| Exit code | 0 |

Result: `bench/results/daily_planner_renderer-20261226T211420Z.json` · source SHA-256 `046be304904b02049b2ae09320cf8c93ed6ad8b9b13d8aab10583939d26369e5` · generated SHA-256 `ba13e0d568cf14a2d0597c7814dd3cd6705ac0dba6637599469eba6c52cb6c8c`.


## Homelab health board

Disk free/used, load, memory, uptime; exits 1 below threshold.

| Metric | Value |
|---|---:|
| Source size | 2763 bytes / 59 lines |
| Generated Python | 6556 bytes / 77 lines |
| Compile time | 262.16 ms |
| Recompile time | 268.78 ms |
| Start-to-usable | 257.29 ms |
| Run time | 286.49 ms |
| Peak RSS | 28.94 MB |
| Exit code | 0 |

Result: `bench/results/homelab_health_board-20261226T211421Z.json` · source SHA-256 `c9c2bd3b049a7161961089ae4868aacdd5c0328f3c2c8c9d9416c08b1ac64f19` · generated SHA-256 `00c22f417a328ddcd0924b509e09696f20fb44dc522c3794b0307bcf9d8e9db0`.


## Cross-host verification

- **NixOS homelab (x86_64-linux):** `nix develop` flake shell builds ClearText from source; Python 3.12.12; `nix build .#default` produces `cleartext-0.7.0b1` and its CLI runs.
- **macOS arm64 / Colima Linux 29.5.2:** local-context Docker build (`environments/build-local.sh`) ran the PKB auditor in-container with exit 0 and matched the compiler source hash; `nixos/nix` arm64 container ran the flake shell successfully.
- **Desktop / WSL2:** probed; Docker Desktop Linux engine not running and WSL has no Docker/Nix integration yet, so not yet verified there.

## Reproduce

```sh
/opt/cleartext-core/.venv/bin/python bench/measure.py --tool tools/pkb_date_audit.ct --mode cli
/opt/cleartext-core/.venv/bin/python -m unittest discover -s tests -v
```

Environments: `flake.nix` + `flake.lock`, `environments/Dockerfile`, `environments/Dockerfile.local`
+ `build-local.sh`, and `bench/environment.json`.
