# LogPulse CLI

A lightweight command-line tool that scans plain-text logs, surfaces error hotspots, and flags burst windows that usually indicate incidents.

## Problem
Teams often have raw logs but no quick way to answer:
- Are errors increasing right now?
- What are the most repeated failure patterns?
- Did we have a concentrated burst that maps to an outage window?

## Solution
LogPulse parses timestamped log lines and outputs:
- Severity counts (`DEBUG/INFO/WARN/ERROR/CRITICAL`)
- Top normalized error patterns (IDs/numbers masked)
- Time windows with unusually high error density

## Setup
```bash
python -m venv .venv
source .venv/bin/activate
pip install -e .
```

## Usage
Human-readable report:
```bash
logpulse samples/app.log --burst-threshold 3 --burst-window-seconds 60
```

JSON output for automation:
```bash
logpulse samples/app.log --json
```

## Validation
```bash
python3 -m py_compile logpulse/*.py
python3 -m unittest discover -s tests -v
```

## Architecture
- `logpulse/analyzer.py`: parser + aggregation logic
- `logpulse/cli.py`: command interface and output formatting
- `tests/test_analyzer.py`: behavior tests for parser, normalization, and burst detection

## Attribution
- Original implementation created by **Thomas20090425**.
- Conceptually inspired by classic log summarizers such as Logwatch (independent clean-room implementation; no code copied).

## Limitations
- Expects one log entry per line.
- Requires a specific timestamp + severity format.
- No multiline stack-trace stitching yet.

## Future Improvements
- Add pattern presets for common frameworks (nginx, django, node).
- Stream mode (`tail -f`) for live monitoring.
- HTML/Markdown export for incident reports.

---
Created: 2026-02-10 UTC
