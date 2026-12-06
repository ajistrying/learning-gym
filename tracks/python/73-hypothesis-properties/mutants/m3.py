"""Small sequence utilities. Read-only: you write tests for this in exercise.py."""
from collections.abc import Hashable, Sequence


def rle_encode(text: str) -> list[tuple[str, int]]:
    """Run-length encode `text` into (char, count) pairs.

    - Every count is >= 1 and is the number of characters (not bytes) in the run.
    - Neighbouring pairs never share a char: a run is never split, however long.
    - The empty string encodes to [].
    """
    pairs: list[tuple[str, int]] = []
    for ch in text:
        if pairs and pairs[-1][0] == ch:
            pairs[-1] = (ch, pairs[-1][1] + len(ch.encode()))
        else:
            pairs.append((ch, len(ch.encode())))
    return pairs


def rle_decode(pairs: list[tuple[str, int]]) -> str:
    """Inverse of rle_encode: rle_decode(rle_encode(s)) == s for every string s."""
    return "".join(ch * count for ch, count in pairs)


def dedupe(items: Sequence[Hashable]) -> list:
    """Drop repeated items (compared with ==), keeping the FIRST occurrence of each, in original order."""
    seen: set = set()
    out = []
    for item in items:
        if item not in seen:
            seen.add(item)
            out.append(item)
    return out


def chunk(items: Sequence, size: int) -> list[list]:
    """Split `items` into consecutive lists of `size` items; only the last may be shorter.

    - Concatenating the chunks gives back `items`; no chunk is empty, so chunk([], n) == [].
    - `size` must be >= 1, otherwise ValueError.
    """
    if size < 1:
        raise ValueError(f"size must be >= 1, got {size}")
    return [list(items[i:i + size]) for i in range(0, len(items), size)]
