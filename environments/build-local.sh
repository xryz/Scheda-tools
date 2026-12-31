#!/usr/bin/env bash
set -euo pipefail

TOOLS_DIR="$(cd "$(dirname "$0")/.." && pwd)"
CORE_DIR="${SCHEDA_CORE_DIR:-/opt/scheda-core}"
IMAGE="${IMAGE:-scheda-bench-local}"
PLATFORM="${PLATFORM:-}"
CONTEXT="$(mktemp -d)"
trap 'rm -rf "$CONTEXT"' EXIT

mkdir -p "$CONTEXT/scheda-core" "$CONTEXT/scheda-tools"
rsync -a --exclude .git --exclude .venv --exclude __pycache__ "$CORE_DIR/" "$CONTEXT/scheda-core/"
rsync -a --exclude .git --exclude __pycache__ "$TOOLS_DIR/" "$CONTEXT/scheda-tools/"

build_args=()
if [ -n "$PLATFORM" ]; then
  build_args+=(--platform "$PLATFORM")
fi
docker build "${build_args[@]}" -f "$TOOLS_DIR/environments/Dockerfile.local" -t "$IMAGE" "$CONTEXT"
docker run --rm ${PLATFORM:+--platform "$PLATFORM"} "$IMAGE" "$@"
