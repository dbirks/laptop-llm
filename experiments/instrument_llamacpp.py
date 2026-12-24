#!/usr/bin/env python3
"""Run a command with line timestamps and wait4 resource metrics.

Usage:
  python3 experiments/instrument_llamacpp.py \
    --log OUTPUT.log --metrics OUTPUT.json -- COMMAND [ARG ...]

The command is executed directly (no shell). Output is combined and written to
--log with monotonic timestamps. TTFT is the first non-empty output line after
[Start thinking]. Maximum RSS comes from os.wait4's ru_maxrss.
"""

import argparse
import json
import os
from pathlib import Path
import select
import subprocess
import time


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--log", required=True)
    parser.add_argument("--metrics", required=True)
    parser.add_argument("--timeout", type=float, default=300.0)
    parser.add_argument("command", nargs=argparse.REMAINDER)
    args = parser.parse_args()
    command = args.command
    if command and command[0] == "--":
        command = command[1:]
    if not command:
        parser.error("a command is required after --")

    log_path = Path(args.log)
    metrics_path = Path(args.metrics)
    log_path.parent.mkdir(parents=True, exist_ok=True)
    metrics_path.parent.mkdir(parents=True, exist_ok=True)

    started = time.monotonic()
    deadline = started + args.timeout
    proc = subprocess.Popen(
        command,
        stdout=subprocess.PIPE,
        stderr=subprocess.STDOUT,
        bufsize=0,
    )
    thinking_start = None
    ttft = None
    timed_out = False

    with log_path.open("wb") as log:
        while True:
            now = time.monotonic()
            if now >= deadline and not timed_out:
                timed_out = True
                # Only terminate the exact child started above.
                proc.terminate()
                deadline = now + 5.0
            elif now >= deadline and timed_out:
                # Only kill the exact child started above if it ignores SIGTERM.
                proc.kill()
                break

            ready, _, _ = select.select([proc.stdout], [], [], 0.1)
            if not ready:
                continue
            line = proc.stdout.readline()
            if not line:
                break
            elapsed = time.monotonic() - started
            log.write(f"[{elapsed:.6f}] ".encode() + line)
            log.flush()
            text = line.decode("utf-8", errors="replace")
            if thinking_start is None and "[Start thinking]" in text:
                thinking_start = elapsed
            elif thinking_start is not None and ttft is None and text.strip():
                ttft = elapsed

    # Reap only this child and obtain its resource usage.
    _, status, rusage = os.wait4(proc.pid, 0)
    returncode = os.waitstatus_to_exitcode(status)
    wall_seconds = time.monotonic() - started
    max_rss_kib = rusage.ru_maxrss
    metrics = {
        "returncode": returncode,
        "timed_out": timed_out,
        "wall_seconds": wall_seconds,
        "ttft_from_process_start_seconds": ttft,
        "thinking_start_seconds": thinking_start,
        "ttft_from_thinking_start_seconds": (
            ttft - thinking_start
            if ttft is not None and thinking_start is not None
            else None
        ),
        "max_rss_kib": max_rss_kib,
        "max_rss_gib": max_rss_kib / (1024 * 1024),
        "command": command,
    }
    metrics_path.write_text(json.dumps(metrics, indent=2) + "\n")
    return returncode


if __name__ == "__main__":
    raise SystemExit(main())
