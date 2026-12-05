"""Access-log report: a pure functional core and a thin imperative shell."""
from collections.abc import Callable, Iterable
from dataclasses import dataclass
from datetime import datetime
from pathlib import Path

# ---------- functional core: no I/O, no clock, no globals ----------


@dataclass(frozen=True)
class Request:
    path: str
    status: int
    ms: int


@dataclass(frozen=True)
class Summary:
    total: int
    errors: int
    slowest: tuple[str, int] | None

    @property
    def error_pct(self) -> float:
        return self.errors * 100 / self.total if self.total else 0.0


def parse_line(line: str) -> Request | None:
    parts = line.split()
    if len(parts) != 5 or not parts[4].endswith("ms"):
        return None
    try:
        return Request(parts[2], int(parts[3]), int(parts[4][:-2]))
    except ValueError:
        return None


def summarize(requests: Iterable[Request]) -> Summary:
    total, errors, slowest = 0, 0, None
    for r in requests:
        total += 1
        errors += r.status >= 500
        if slowest is None or r.ms > slowest[1]:  # strict: the first of equal maxima wins
            slowest = (r.path, r.ms)
    return Summary(total, errors, slowest)


def render_report(summary: Summary, generated_at: datetime) -> str:
    slowest = f"{summary.slowest[0]} ({summary.slowest[1]}ms)" if summary.slowest else "-"
    return (f"Report generated {generated_at:%Y-%m-%d %H:%M}\n"
            f"Requests: {summary.total}\n"
            f"Server errors: {summary.errors} ({summary.error_pct:.1f}%)\n"
            f"Slowest: {slowest}\n")


def alerts(summary: Summary, threshold_pct: int) -> list[str]:
    if summary.error_pct > threshold_pct:
        return [f"ALERT: server error rate {summary.error_pct:.1f}% exceeds {threshold_pct}%"]
    return []


# ---------- imperative shell: gathers inputs, calls the core, performs effects ----------


def main(log_path: str | Path, report_path: str | Path, threshold_pct: int = 5,
         *, clock: Callable[[], datetime] = datetime.now) -> None:
    lines = Path(log_path).read_text().splitlines()
    summary = summarize(r for r in map(parse_line, lines) if r)
    Path(report_path).write_text(render_report(summary, clock()))
    for message in alerts(summary, threshold_pct):
        print(message)
