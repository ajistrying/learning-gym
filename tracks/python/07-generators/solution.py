from collections.abc import Iterable, Iterator
from itertools import islice


def clean_lines(lines: Iterable[str]) -> Iterator[str]:
    for line in lines:
        line = line.strip()
        if line and not line.startswith("#"):
            yield line


def parse_records(lines: Iterable[str]) -> Iterator[tuple[str, int]]:
    for line in lines:
        name, amount = line.split(",")
        yield name, int(amount)


def running_total(amounts: Iterable[int]) -> Iterator[int]:
    total = 0
    for amount in amounts:
        total += amount
        yield total


def chunked[T](items: Iterable[T], size: int) -> Iterator[list[T]]:
    if size < 1:
        raise ValueError("size must be >= 1")
    it = iter(items)
    while chunk := list(islice(it, size)):
        yield chunk
