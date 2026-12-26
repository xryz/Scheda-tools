# Environments

`bench/environment.json` is the canonical software lock:

- Python **3.12.x** (uv venv + Dockerfile: 3.12.11; flake nixpkgs 25.05: 3.12.12; exact patch recorded per result)
- cleartext-core **0.7.0b1**; compiler source hash `96a0048ca73f996d8f3a2f6ef34f0251abb3492ebce5b8cd8bf66561e237c9bf`
- cleartext-core `uv.lock` SHA-256 `938b829d566808fbb45623050fdcb739de072df3dd044a4ac51acf5175e5bad8`
- no third-party runtime dependencies for the ClearText core or the generated
  Python of the current tool

`Dockerfile` builds a devpod-like container with that software stack. The core
repository URL is currently the internal Forgejo host; override
`CLEARTEXT_CORE_URL` / `CLEARTEXT_CORE_COMMIT` when a public mirror exists:

```sh
docker build -f environments/Dockerfile -t cleartext-bench .
docker run --rm -w /work cleartext-bench
```

System configuration (CPU model, memory, kernel, host) is captured in each
result under `system`; peers are expected to have different hardware but the
same software stack. Hostnames are stored only as a short hash.


## Nix flake (canonical Nix-side environment)

`flake.nix` pins nixpkgs `ac62194c3917d5f474c1a844b6fd6da2db95077d` (nixos-25.05) and takes
`cleartext-core` as a path input. Tested on the NixOS host:

```sh
nix --extra-experimental-features 'nix-command flakes' develop
python bench/measure.py --tool tools/pkb_date_audit.ct --mode cli
```

The lock currently records the internal path `/opt/cleartext-core`; a peer elsewhere passes
`--override-input cleartext-core path:/path/to/cleartext-core` (the compiler source hash in
`bench/environment.json` is the actual software contract).


## Local-context container (tested on macOS arm64 via Colima)

When both checkouts are already present (no private Forgejo credentials in the build), use
`Dockerfile.local` + `build-local.sh`:

```sh
CLEARTEXT_CORE_DIR=/path/to/cleartext-core PLATFORM=linux/arm64 \
  bash environments/build-local.sh
```

Verified on kristophers-mac-mini (macOS 26.3, Colima Linux arm64, Docker 29.5.2): the container
compiled and ran the PKB auditor with exit 0 and matched the pinned compiler source hash.


## Flake on aarch64-linux (tested on macOS via Docker)

The flake declares `x86_64-linux`, `aarch64-linux` and `aarch64-darwin`. Tested on
kristophers-mac-mini through the `nixos/nix` container (arm64), overriding the core path:

```sh
docker run --rm --platform linux/arm64 \
  -v $HOME/cleartext-bench-test/core:/src/cleartext-core:ro \
  -v $HOME/cleartext-bench-test/tools:/src/tools -w /src/tools nixos/nix \
  nix --extra-experimental-features "nix-command flakes" develop \
    --override-input cleartext-core path:/src/cleartext-core \
    --command bash -lc "python --version; cleartext --help | head -1"
```

Result: Python 3.12.12, ClearText compiler built from source in the flake shell.
