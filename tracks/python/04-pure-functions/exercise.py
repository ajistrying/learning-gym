from collections.abc import Iterable
from pathlib import Path


def report(path):
    # Works, but you can't test the maths without a file, and it prints instead of returning.
    totals = {}
    with open(path) as f:
        for line in f:
            line = line.strip()
            if not line or line.startswith("#"):
                continue
            name, score = line.split(",")
            totals.setdefault(name.strip(), []).append(int(score))
    rows = []
    for name, s in totals.items():
        rows.append((name, round(sum(s) / len(s), 1)))
    rows.sort(key=lambda r: (-r[1], r[0]))
    for name, avg in rows:
        print(f"{name}: {avg:.1f}")


# TODO: split into parse_scores, averages, format_report and run (see lesson.md)
