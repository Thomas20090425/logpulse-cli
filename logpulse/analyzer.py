from __future__ import annotations

from collections import Counter, defaultdict
from dataclasses import dataclass
from datetime import datetime, timezone
import re
from typing import Iterable

LOG_RE = re.compile(
    r"^(?P<ts>\d{4}-\d{2}-\d{2}[T\s]\d{2}:\d{2}:\d{2}(?:Z)?)\s+(?P<level>DEBUG|INFO|WARN|WARNING|ERROR|CRITICAL)\s+(?P<msg>.*)$"
)


@dataclass
class ParsedLine:
    timestamp: datetime
    level: str
    message: str


def _parse_ts(raw: str) -> datetime:
    if raw.endswith("Z"):
        raw = raw[:-1] + "+00:00"
    if " " in raw:
        raw = raw.replace(" ", "T", 1)
    dt = datetime.fromisoformat(raw)
    if dt.tzinfo is None:
        dt = dt.replace(tzinfo=timezone.utc)
    return dt.astimezone(timezone.utc)


def normalize_error(message: str) -> str:
    message = re.sub(r"\b\d+\b", "{n}", message)
    message = re.sub(r"\b[0-9a-f]{8,}\b", "{id}", message, flags=re.I)
    return message.strip()


def parse_line(line: str) -> ParsedLine | None:
    m = LOG_RE.match(line.strip())
    if not m:
        return None
    level = m.group("level")
    if level == "WARNING":
        level = "WARN"
    return ParsedLine(
        timestamp=_parse_ts(m.group("ts")),
        level=level,
        message=m.group("msg").strip(),
    )


def analyze_lines(lines: Iterable[str], burst_threshold: int = 5, burst_window_seconds: int = 60) -> dict:
    counts = Counter()
    error_fingerprints = Counter()
    invalid_lines = 0
    per_window = defaultdict(int)

    for line in lines:
        parsed = parse_line(line)
        if parsed is None:
            invalid_lines += 1
            continue

        counts[parsed.level] += 1
        if parsed.level in {"ERROR", "CRITICAL"}:
            error_fingerprints[normalize_error(parsed.message)] += 1

        window_start = int(parsed.timestamp.timestamp()) // burst_window_seconds * burst_window_seconds
        if parsed.level in {"ERROR", "CRITICAL"}:
            per_window[window_start] += 1

    burst_windows = [
        {
            "window_start": datetime.fromtimestamp(ts, tz=timezone.utc).isoformat(),
            "error_count": count,
        }
        for ts, count in sorted(per_window.items())
        if count >= burst_threshold
    ]

    return {
        "counts": dict(counts),
        "total": sum(counts.values()),
        "invalid_lines": invalid_lines,
        "top_error_patterns": [
            {"pattern": pattern, "count": count}
            for pattern, count in error_fingerprints.most_common(5)
        ],
        "burst_windows": burst_windows,
    }
