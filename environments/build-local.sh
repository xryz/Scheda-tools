#!/usr/bin/env bash
set -euo pipefail

TOOLS_DIR="$(cd "$(dirname "$0")/.." && pwd)"
CORE_DIR="${CLEARTEXT_CORE_DIR:-/opt/cleartext-core}"
IMAGE="${IMAGE:-cleartext-bench-local}"
PLATFORM="${PLATFORM:-}"
CONTEXT="$(mktemp -d)"
trap 'rm -rf "$CONTEXT"' EXIT

mkdir -p "$CONTEXT/cleartext-core" "$CONTEXT/cleartext-tools"
rsync -a --exclude .git --exclude .venv --exclude __pycache__ "$CORE_DIR/" "$CONTEXT/cleartext-core/"
rsync -a --exclude .git --exclude __pycache__ "$TOOLS_DIR/" "$CONTEXT/cleartext-tools/"

build_args=()
if [ -n "$PLATFORM" ]; then
  build_args+=(--platform "$PLATFORM")
fi
docker build "${build_args[@]}" -f "$TOOLS_DIR/environments/Dockerfile.local" -t "$IMAGE" "$CONTEXT"
docker run --rm ${PLATFORM:+--platform "$PLATFORM"} "$IMAGE" "$@"
