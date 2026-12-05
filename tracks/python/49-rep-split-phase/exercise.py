"""Nightly traffic report from the web server's access log.

One loop parses each line, filters bots, counts hits, tracks the slowest response and counts
server errors, and then the same function formats the text. Ops now wants the same numbers as JSON
for a dashboard, and there is no way to get the numbers without the text.

TODO (see lesson.md): split into three phases (parse_hits -> summarize -> render_report), make
traffic_report compose them, then add traffic_json.
"""


def traffic_report(lines: list[str]) -> str:
    hits, slowest, errors, bots = {}, {}, 0, 0
    for line in lines:
        parts = line.split()
        if len(parts) != 5:
            continue
        method, path, status, ms, agent = parts
        if "bot" in agent.lower():
            bots += 1
            continue
        hits[path] = hits.get(path, 0) + 1
        if int(ms) > slowest.get(path, 0):
            slowest[path] = int(ms)
        if int(status) >= 500:
            errors += 1
    out = [f"{'path':<16}{'hits':>6}{'slowest':>10}"]
    for path in sorted(hits, key=lambda p: (-hits[p], p)):
        out.append(f"{path:<16}{hits[path]:>6}{slowest[path]:>8}ms")
    out.append(f"5xx: {errors}  bots ignored: {bots}")
    return "\n".join(out)
