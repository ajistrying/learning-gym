"""Nightly traffic report: parse, then summarize, then render. Each phase is usable on its own."""
import json
from dataclasses import dataclass


@dataclass(frozen=True)
class Hit:
    method: str
    path: str
    status: int
    ms: int
    agent: str


def parse_hits(lines: list[str]) -> list[Hit]:
    hits = []
    for line in lines:
        parts = line.split()
        if len(parts) == 5:
            method, path, status, ms, agent = parts
            hits.append(Hit(method, path, int(status), int(ms), agent))
    return hits


def summarize(hits: list[Hit]) -> dict:
    humans = [h for h in hits if "bot" not in h.agent.lower()]
    paths: dict[str, tuple[int, int]] = {}
    for hit in humans:
        count, slowest = paths.get(hit.path, (0, 0))
        paths[hit.path] = (count + 1, max(slowest, hit.ms))
    errors = sum(1 for h in humans if h.status >= 500)
    return {"paths": paths, "errors": errors, "bots": len(hits) - len(humans)}


def render_report(summary: dict) -> str:
    paths = summary["paths"]
    out = [f"{'path':<16}{'hits':>6}{'slowest':>10}"]
    for path in sorted(paths, key=lambda p: (-paths[p][0], p)):
        out.append(f"{path:<16}{paths[path][0]:>6}{paths[path][1]:>8}ms")
    out.append(f"5xx: {summary['errors']}  bots ignored: {summary['bots']}")
    return "\n".join(out)


def traffic_report(lines: list[str]) -> str:
    return render_report(summarize(parse_hits(lines)))


def traffic_json(lines: list[str]) -> str:
    return json.dumps(summarize(parse_hits(lines)), sort_keys=True)
