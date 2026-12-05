"""Exporter after Introduce Parameter Object + Remove Flag Argument."""
from collections.abc import Sequence
from dataclasses import dataclass

Row = dict[str, object]


@dataclass(frozen=True)
class ExportOptions:
    """What to export. Shared by every format; validated once, here."""
    columns: tuple[str, ...]
    sort_by: str | None = None
    descending: bool = False
    limit: int | None = None

    def __post_init__(self) -> None:
        if not self.columns:
            raise ValueError("at least one column is required")
        if self.limit is not None and self.limit < 0:
            raise ValueError("limit must be >= 0")
        if self.descending and self.sort_by is None:
            raise ValueError("descending needs sort_by")


def select_rows(rows: Sequence[Row], options: ExportOptions) -> list[Row]:
    selected = list(rows)
    if options.sort_by is not None:
        selected.sort(key=lambda r: r[options.sort_by], reverse=options.descending)
    return selected[:options.limit]


def _cells(row: Row, options: ExportOptions) -> list[str]:
    return [str(row[c]) for c in options.columns]


def to_csv(rows: Sequence[Row], options: ExportOptions, *, header: bool = True) -> str:
    lines = [",".join(options.columns)] if header else []
    lines += [",".join(_cells(r, options)) for r in select_rows(rows, options)]
    return "\n".join(lines) + "\n"


def to_markdown(rows: Sequence[Row], options: ExportOptions) -> str:
    lines = ["| " + " | ".join(options.columns) + " |", "|" + "|".join("---" for _ in options.columns) + "|"]
    lines += ["| " + " | ".join(_cells(r, options)) + " |" for r in select_rows(rows, options)]
    return "\n".join(lines) + "\n"
