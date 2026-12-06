import math
import re
from dataclasses import dataclass


@dataclass(frozen=True)
class Chunk:
    doc_id: str
    chunk_id: str  # f"{doc_id}#{i}", i counting from 0 within the document
    text: str      # always exactly doc[start:end]
    start: int
    end: int
    section: str   # heading path like "Billing > Refunds"; "" before the first heading


def fixed_chunks(doc_id: str, text: str, size: int, overlap: int) -> list[Chunk]:
    if size <= 0 or not 0 <= overlap < size:
        raise ValueError("need size > 0 and 0 <= overlap < size")
    out, start = [], 0
    while start < len(text):
        end = min(start + size, len(text))
        out.append(Chunk(doc_id, f"{doc_id}#{len(out)}", text[start:end], start, end, ""))
        if end == len(text):
            break
        start += size - overlap
    return out


HEADING = re.compile(r"(#{1,6})\s+(.+?)\s*$")


def _blocks(text: str):
    """Yield (kind, start, end, section) for each heading, code fence, or paragraph, offsets trimmed."""
    path: list[tuple[int, str]] = []
    pos, lines = 0, []
    for line in text.splitlines(keepends=True):
        lines.append((pos, line))
        pos += len(line)

    def span(a, b):  # trim whitespace off both ends of text[a:b]
        while a < b and text[a].isspace():
            a += 1
        while b > a and text[b - 1].isspace():
            b -= 1
        return a, b

    i = 0
    while i < len(lines):
        start, line = lines[i]
        stripped = line.strip()
        if not stripped:
            i += 1
        elif stripped.startswith("```"):
            j = i + 1
            while j < len(lines) and not lines[j][1].strip().startswith("```"):
                j += 1
            j = min(j, len(lines) - 1)  # unclosed fence runs to the end of the document
            yield ("code", *span(start, lines[j][0] + len(lines[j][1])), " > ".join(t for _, t in path))
            i = j + 1
        elif m := HEADING.match(stripped):
            level = len(m.group(1))
            path = [(lv, t) for lv, t in path if lv < level] + [(level, m.group(2))]
            yield ("heading", *span(start, start + len(line)), " > ".join(t for _, t in path))
            i += 1
        else:
            j = i
            while (j + 1 < len(lines) and lines[j + 1][1].strip() and not lines[j + 1][1].strip().startswith("```")
                   and not HEADING.match(lines[j + 1][1].strip())):
                j += 1
            yield ("para", *span(start, lines[j][0] + len(lines[j][1])), " > ".join(t for _, t in path))
            i = j + 1


def _split_long(text: str, a: int, b: int, max_chars: int):
    while a < b:
        if b - a <= max_chars:
            yield a, b
            return
        cut = max((p for p in range(a + 1, a + max_chars + 1) if text[p].isspace()), default=a + max_chars)
        end = cut
        while end > a and text[end - 1].isspace():
            end -= 1
        yield a, end
        a = cut
        while a < b and text[a].isspace():
            a += 1


def structure_chunks(doc_id: str, text: str, max_chars: int) -> list[Chunk]:
    spans: list[tuple[int, int, str]] = []
    cur = None  # [start, end, section]
    for kind, a, b, section in _blocks(text):
        if cur and cur[2] == section and kind != "heading" and b - cur[0] <= max_chars:
            cur[1] = b
            continue
        if cur:
            spans.append(tuple(cur))
            cur = None
        if kind == "para" and b - a > max_chars:
            spans += [(x, y, section) for x, y in _split_long(text, a, b, max_chars)]
        else:
            cur = [a, b, section]
    if cur:
        spans.append(tuple(cur))
    return [Chunk(doc_id, f"{doc_id}#{i}", text[a:b], a, b, s) for i, (a, b, s) in enumerate(spans)]


def size_stats(chunks: list[Chunk]) -> dict:
    sizes = sorted(len(c.text) for c in chunks)
    if not sizes:
        return {"count": 0, "min": 0, "max": 0, "mean": 0.0, "p50": 0, "p95": 0}
    rank = lambda p: sizes[max(1, math.ceil(p / 100 * len(sizes))) - 1]  # nearest-rank percentile
    return {"count": len(sizes), "min": sizes[0], "max": sizes[-1], "mean": sum(sizes) / len(sizes),
            "p50": rank(50), "p95": rank(95)}
