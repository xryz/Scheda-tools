#!/usr/bin/env python3
"""Measure a ClearText tool and write a reproducible JSON result.

Reads bench/environment.json (the pinned software stack), compiles the .ct
source twice (cold and warm compile), runs the generated Python, and records
source size, compile/recompile time, start-to-usable time, peak RSS, idle CPU
(for service modes), run time, and the actual system configuration.

Usage:
  python3 bench/measure.py --tool tools/pkb_date_audit.ct --mode cli
  python3 bench/measure.py --tool tools/web_board.ct --mode http --ready-url http://127.0.0.1:8765/
"""
from __future__ import annotations

import argparse
import datetime
import hashlib
import json
import os
import platform
import select
import signal
import subprocess
import sys
import time
import urllib.error
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DEFAULT_CORE = Path(os.environ.get("CLEARTEXT_CORE_DIR", "/opt/cleartext-core"))
CLOCK_TICKS = os.sysconf("SC_CLK_TCK")


def sha256_file(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as handle:
        for block in iter(lambda: handle.read(65536), b""):
            digest.update(block)
    return digest.hexdigest()


def load_environment(path: Path) -> dict:
    return json.loads(path.read_text(encoding="utf-8"))


def actual_software(core: Path) -> dict:
    python_version = platform.python_version()
    python_series = ".".join(platform.python_version_tuple()[:2])
    commit = None
    version = None
    try:
        commit = subprocess.check_output(
            ["git", "-C", str(core), "rev-parse", "HEAD"],
            text=True,
            timeout=10,
            stderr=subprocess.DEVNULL,
        ).strip()
    except Exception:
        pass
    try:
        # Read the package version without importing the compiler.
        pyproject = (core / "pyproject.toml").read_text(encoding="utf-8")
        for line in pyproject.splitlines():
            if line.strip().startswith("version ="):
                version = line.split("=", 1)[1].strip().strip('"').strip("'")
                break
    except Exception:
        pass
    lock = core / "uv.lock"
    compiler_hash = None
    try:
        files = sorted(
            path for path in (core / "src" / "cleartext").rglob("*")
            if path.is_file() and path.suffix in {".py", ".toml"}
        ) + [core / "pyproject.toml"]
        digest = hashlib.sha256()
        for path in files:
            digest.update(str(path.relative_to(core)).encode("utf-8"))
            digest.update(b"\0")
            digest.update(path.read_bytes())
            digest.update(b"\0")
        compiler_hash = digest.hexdigest()
    except Exception:
        pass
    return {
        "python": python_series,
        "python_exact": python_version,
        "cleartext_core_version": version,
        "cleartext_core_commit": commit,
        "cleartext_core_compiler_sha256": compiler_hash,
        "cleartext_core_uv_lock_sha256": sha256_file(lock) if lock.exists() else None,
    }


def system_snapshot() -> dict:
    memory_kb = None
    try:
        for line in Path("/proc/meminfo").read_text().splitlines():
            if line.startswith("MemTotal:"):
                memory_kb = int(line.split()[1])
                break
    except Exception:
        pass
    cpu_model = None
    try:
        for line in Path("/proc/cpuinfo").read_text().splitlines():
            if line.startswith("model name"):
                cpu_model = line.split(":", 1)[1].strip()
                break
    except Exception:
        pass
    return {
        "platform": platform.platform(),
        "system": platform.system(),
        "release": platform.release(),
        "machine": platform.machine(),
        "cpu_model": cpu_model,
        "cpu_count": os.cpu_count(),
        "memory_total_kb": memory_kb,
        "host_id": hashlib.sha256(platform.node().encode("utf-8")).hexdigest()[:12],
        "tz": time.tzname[0] if time.tzname else None,
    }


def compile_tool(cleartext: Path, core: Path, generated: Path) -> dict:
    binary = core / ".venv" / "bin" / "cleartext"
    if not binary.exists():
        binary = Path(subprocess.check_output(["which", "cleartext"], text=True).strip())
    command = [str(binary), "compile", str(cleartext), "--stdout"]
    timings = []
    python_source = ""
    for _ in range(2):
        started = time.perf_counter()
        result = subprocess.run(
            command, cwd=str(ROOT), capture_output=True, text=True, timeout=120
        )
        elapsed_ms = (time.perf_counter() - started) * 1000.0
        timings.append(elapsed_ms)
        if result.returncode != 0:
            raise RuntimeError(
                f"compile failed ({result.returncode}): {result.stderr[:400]}"
            )
        python_source = result.stdout
    generated.parent.mkdir(parents=True, exist_ok=True)
    generated.write_text(python_source, encoding="utf-8")
    return {
        "compile_time_ms": round(timings[0], 2),
        "recompile_time_ms": round(timings[1], 2),
        "generated_python_bytes": len(python_source.encode("utf-8")),
        "generated_python_lines": len(python_source.splitlines()),
        "generated_python_sha256": hashlib.sha256(
            python_source.encode("utf-8")
        ).hexdigest(),
    }


def proc_rss_kb(pid: int) -> int | None:
    try:
        for line in Path(f"/proc/{pid}/status").read_text().splitlines():
            if line.startswith("VmRSS:"):
                return int(line.split()[1])
    except Exception:
        return None
    return None


def proc_cpu_ticks(pid: int) -> int | None:
    try:
        fields = Path(f"/proc/{pid}/stat").read_text().split()
        return int(fields[13]) + int(fields[14])
    except Exception:
        return None


def wait_with_rusage(pid: int) -> tuple[int, dict]:
    _, status, usage = os.wait4(pid, 0)
    return status, {
        "ru_maxrss_kb": usage.ru_maxrss,
        "ru_utime_s": usage.ru_utime,
        "ru_stime_s": usage.ru_stime,
    }


def run_cli(generated: Path, args: list[str]) -> dict:
    started = time.perf_counter()
    process = subprocess.Popen(
        [sys.executable, "-u", str(generated), *args],
        cwd=str(ROOT),
        stdout=subprocess.PIPE,
        stderr=subprocess.PIPE,
    )
    stdout_chunks: list[bytes] = []
    first_output_ms: float | None = None
    fd = process.stdout.fileno()
    while True:
        ready, _, _ = select.select([fd], [], [], 0.05)
        if ready:
            chunk = os.read(fd, 4096)
            if not chunk:
                break
            if first_output_ms is None and chunk.strip():
                first_output_ms = (time.perf_counter() - started) * 1000.0
            stdout_chunks.append(chunk)
        elif process.poll() is not None:
            break
    process.stdout.close()
    stderr = process.stderr.read().decode("utf-8", errors="replace")
    process.stderr.close()
    status, usage = wait_with_rusage(process.pid)
    run_ms = (time.perf_counter() - started) * 1000.0
    output = b"".join(stdout_chunks).decode("utf-8", errors="replace")
    exit_code = os.waitstatus_to_exitcode(status)
    return {
        "exit_code": exit_code,
        "stdout_bytes": len(output.encode("utf-8")),
        "stdout_preview": output[-500:],
        "stderr_preview": stderr[-500:],
        "start_to_usable_ms": round(
            first_output_ms if first_output_ms is not None else run_ms, 2
        ),
        "run_time_ms": round(run_ms, 2),
        "peak_rss_mb": round(usage["ru_maxrss_kb"] / 1024.0, 2),
        "idle_cpu_pct": None,
        "mode": "cli",
    }


def run_service(
    generated: Path,
    args: list[str],
    ready_url: str | None,
    ready_marker: str | None,
    idle_seconds: float,
    timeout: float,
) -> dict:
    started = time.perf_counter()
    process = subprocess.Popen(
        [sys.executable, "-u", str(generated), *args],
        cwd=str(ROOT),
        stdout=subprocess.PIPE,
        stderr=subprocess.PIPE,
    )
    ready_ms: float | None = None
    peak_rss = 0
    output = ""
    deadline = started + timeout
    while time.perf_counter() < deadline:
        rss = proc_rss_kb(process.pid)
        if rss:
            peak_rss = max(peak_rss, rss)
        if ready_url:
            try:
                with urllib.request.urlopen(ready_url, timeout=0.5) as response:
                    if response.status < 500:
                        ready_ms = (time.perf_counter() - started) * 1000.0
                        break
            except Exception:
                pass
        elif ready_marker:
            ready, _, _ = select.select([process.stdout.fileno()], [], [], 0.05)
            if ready:
                chunk = os.read(process.stdout.fileno(), 4096)
                output += chunk.decode("utf-8", errors="replace")
                if ready_marker in output:
                    ready_ms = (time.perf_counter() - started) * 1000.0
                    break
        if process.poll() is not None:
            break
        time.sleep(0.02)
    idle_started = time.perf_counter()
    cpu_before = proc_cpu_ticks(process.pid) if process.poll() is None else None
    if process.poll() is None:
        time.sleep(idle_seconds)
    cpu_after = proc_cpu_ticks(process.pid) if process.poll() is None else None
    rss_after = proc_rss_kb(process.pid) if process.poll() is None else None
    if rss_after:
        peak_rss = max(peak_rss, rss_after)
    idle_elapsed = time.perf_counter() - idle_started
    idle_cpu = None
    if cpu_before is not None and cpu_after is not None and idle_elapsed > 0:
        idle_cpu = round(
            100.0 * ((cpu_after - cpu_before) / CLOCK_TICKS) / idle_elapsed, 2
        )
    if process.poll() is None:
        process.send_signal(signal.SIGTERM)
        try:
            process.wait(timeout=5)
        except subprocess.TimeoutExpired:
            process.kill()
            process.wait(timeout=5)
    run_ms = (time.perf_counter() - started) * 1000.0
    stderr = process.stderr.read().decode("utf-8", errors="replace") if process.stderr else ""
    return {
        "exit_code": process.returncode,
        "stdout_preview": output[-500:],
        "stderr_preview": stderr[-500:],
        "start_to_usable_ms": round(ready_ms if ready_ms is not None else run_ms, 2),
        "run_time_ms": round(run_ms, 2),
        "peak_rss_mb": round(peak_rss / 1024.0, 2),
        "idle_cpu_pct": idle_cpu,
        "idle_window_s": idle_seconds,
        "mode": "http" if ready_url else "marker",
    }


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--tool", required=True, help="path to .ct file")
    parser.add_argument("--core", default=str(DEFAULT_CORE))
    parser.add_argument("--mode", choices=["cli", "http", "marker"], default="cli")
    parser.add_argument("--ready-url")
    parser.add_argument("--ready-marker")
    parser.add_argument("--idle-seconds", type=float, default=2.0)
    parser.add_argument("--timeout", type=float, default=30.0)
    parser.add_argument("--args", nargs=argparse.REMAINDER, default=[])
    parser.add_argument("--env", default=str(ROOT / "bench" / "environment.json"))
    parser.add_argument("--allow-env-drift", action="store_true")
    args = parser.parse_args()

    tool = Path(args.tool)
    if not tool.is_absolute():
        tool = (ROOT / tool).resolve()
    core = Path(args.core)
    expected = load_environment(Path(args.env))
    actual = actual_software(core)
    expected_software = expected.get("software", {})
    mismatches = []
    for key in ("python", "cleartext_core_version", "cleartext_core_compiler_sha256"):
        if expected_software.get(key) != actual.get(key):
            mismatches.append(
                {"field": key, "expected": expected_software.get(key), "actual": actual.get(key)}
            )
    if mismatches and not args.allow_env_drift:
        print("Software environment mismatch:", json.dumps(mismatches, indent=2), file=sys.stderr)
        return 2

    source_text = tool.read_text(encoding="utf-8")
    generated = ROOT / "bench" / "generated" / (tool.stem + ".py")
    compiled = compile_tool(tool, core, generated)
    if args.mode == "cli":
        runtime = run_cli(generated, list(args.args))
    else:
        runtime = run_service(
            generated,
            list(args.args),
            args.ready_url,
            args.ready_marker or "READY",
            args.idle_seconds,
            args.timeout,
        )

    record = {
        "schema": "cleartext-bench-result-v1",
        "measured_at": datetime.datetime.now(datetime.timezone.utc).isoformat(timespec="seconds"),
        "tool": str(tool.relative_to(ROOT)) if str(tool).startswith(str(ROOT)) else str(tool),
        "source_bytes": len(source_text.encode("utf-8")),
        "source_lines": len(source_text.splitlines()),
        "source_sha256": sha256_file(tool),
        "environment": {
            "expected": expected,
            "actual_software": actual,
            "environment_match": not mismatches,
            "mismatches": mismatches,
        },
        "system": system_snapshot(),
        "metrics": {**compiled, **runtime},
    }

    results = ROOT / "bench" / "results"
    results.mkdir(parents=True, exist_ok=True)
    stamp = datetime.datetime.now(datetime.timezone.utc).strftime("%Y%m%dT%H%M%SZ")
    result_path = results / f"{tool.stem}-{stamp}.json"
    result_path.write_text(json.dumps(record, indent=2) + "\n", encoding="utf-8")
    with (results / "results.jsonl").open("a", encoding="utf-8") as handle:
        handle.write(json.dumps(record) + "\n")
    print(json.dumps(record["metrics"], indent=2))
    print(f"wrote {result_path.relative_to(ROOT)}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
