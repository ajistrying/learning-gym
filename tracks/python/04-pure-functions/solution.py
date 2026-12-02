from collections.abc import Iterable
from pathlib import Path


def parse_scores(lines: Iterable[str]) -> dict[str, list[int]]:
    scores: dict[str, list[int]] = {}
    for line in lines:
        line = line.strip()
        if not line or line.startswith("#"):
            continue
        name, score = line.split(",")
        scores.setdefault(name.strip(), []).append(int(score))
    return scores


def averages(scores: dict[str, list[int]]) -> list[tuple[str, float]]:
    rows = [(name, round(sum(s) / len(s), 1)) for name, s in scores.items()]
    return sorted(rows, key=lambda r: (-r[1], r[0]))


def format_report(rows: list[tuple[str, float]]) -> str:
    return "\n".join(f"{name}: {avg:.1f}" for name, avg in rows)


def run(path: str | Path) -> str:
    text = format_report(averages(parse_scores(Path(path).read_text().splitlines())))
    print(text)
    return text
