from collections.abc import Iterable, Iterator


def clean_lines(lines: Iterable[str]) -> Iterator[str]:
    # TODO: works, but builds a list (not lazy). Rewrite with yield.
    return [l.strip() for l in lines if l.strip() and not l.strip().startswith("#")]


# TODO: parse_records, running_total, chunked (see lesson.md)
