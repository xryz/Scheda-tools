# Environments

`bench/environment.json` is the canonical software lock:

- Python **3.12.11**
- cleartext-core **0.7.0b1** at commit `69c1d3fd864110b0174e90624535ccf09e56b1e6`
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
