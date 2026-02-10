from __future__ import annotations

import argparse
import json
from pathlib import Path
from .analyzer import analyze_lines


def build_parser() -> argparse.ArgumentParser:
    p = argparse.ArgumentParser(description="Analyze plain-text application logs for errors and bursts.")
    p.add_argument("logfile", type=Path, help="Path to log file")
    p.add_argument("--burst-threshold", type=int, default=5, help="Min ERROR/CRITICAL entries in a time window")
    p.add_argument("--burst-window-seconds", type=int, default=60, help="Window size for burst detection")
    p.add_argument("--json", action="store_true", help="Output machine-readable JSON")
    return p


def main() -> int:
    args = build_parser().parse_args()
    if not args.logfile.exists():
        raise SystemExit(f"File not found: {args.logfile}")

    report = analyze_lines(
        args.logfile.read_text(encoding="utf-8", errors="replace").splitlines(),
        burst_threshold=args.burst_threshold,
        burst_window_seconds=args.burst_window_seconds,
    )

    if args.json:
        print(json.dumps(report, indent=2))
        return 0

    print("LogPulse Report")
    print("===============")
    print(f"Total parsed lines: {report['total']}")
    print(f"Invalid lines: {report['invalid_lines']}")
    print("\nSeverity counts:")
    for level in ["DEBUG", "INFO", "WARN", "ERROR", "CRITICAL"]:
        print(f"  {level:8} {report['counts'].get(level, 0)}")

    if report["top_error_patterns"]:
        print("\nTop error patterns:")
        for item in report["top_error_patterns"]:
            print(f"  - {item['pattern']} ({item['count']})")
    else:
        print("\nTop error patterns: none")

    if report["burst_windows"]:
        print("\nBurst windows:")
        for item in report["burst_windows"]:
            print(f"  - {item['window_start']} :: {item['error_count']} errors")
    else:
        print("\nBurst windows: none")

    return 0


if __name__ == "__main__":
    raise SystemExit(main())
