"""Legacy nightly script: summarise an access log, write a report, print alerts.

Log lines look like:  2026-03-14T09:00:01 GET /api/orders 200 120ms
Parsing, arithmetic, formatting, the clock, files and stdout are all tangled in one function,
so the only way to test the 33.3% rule is to write files and capture stdout. Untangle it.
"""
from datetime import datetime


def main(log_path, report_path, threshold_pct=5):
    total = 0
    errors = 0
    slowest_path, slowest_ms = None, -1
    with open(log_path) as f:
        for line in f:
            parts = line.split()
            if len(parts) != 5 or not parts[4].endswith("ms"):
                continue
            try:
                status, ms = int(parts[3]), int(parts[4][:-2])
            except ValueError:
                continue
            total += 1
            if status >= 500:
                errors += 1
            if ms > slowest_ms:
                slowest_path, slowest_ms = parts[2], ms
    pct = errors * 100 / total if total else 0.0
    with open(report_path, "w") as f:
        f.write(f"Report generated {datetime.now():%Y-%m-%d %H:%M}\n")
        f.write(f"Requests: {total}\n")
        f.write(f"Server errors: {errors} ({pct:.1f}%)\n")
        if slowest_path is None:
            f.write("Slowest: -\n")
        else:
            f.write(f"Slowest: {slowest_path} ({slowest_ms}ms)\n")
    if pct > threshold_pct:
        print(f"ALERT: server error rate {pct:.1f}% exceeds {threshold_pct}%")


# TODO: functional core (Request, parse_line, Summary, summarize, render_report, alerts) and a thin
# imperative shell main(..., clock=datetime.now). See lesson.md.
