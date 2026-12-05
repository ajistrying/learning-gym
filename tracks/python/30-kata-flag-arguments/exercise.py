"""Legacy exporter. Call sites look like this, and nobody can read them:

    export(rows, True, False, "amount", True, 3, ["name", "amount"])

Seven positional parameters, two of them booleans that switch behaviour. Refactor: see lesson.md.
"""


def export(rows, as_csv, header, sort_by, descending, limit, columns):
    """rows: list of dicts. Returns CSV text, or a Markdown table when as_csv is False."""
    if sort_by is not None:
        rows = sorted(rows, key=lambda r: r[sort_by], reverse=descending)
    if limit is not None:
        rows = rows[:limit]
    if as_csv:
        lines = []
        if header:
            lines.append(",".join(columns))
        for r in rows:
            lines.append(",".join(str(r[c]) for c in columns))
        return "\n".join(lines) + "\n"
    else:
        lines = ["| " + " | ".join(columns) + " |", "|" + "|".join("---" for _ in columns) + "|"]
        for r in rows:
            lines.append("| " + " | ".join(str(r[c]) for c in columns) + " |")
        return "\n".join(lines) + "\n"


# TODO: ExportOptions (frozen parameter object with validation), select_rows, to_csv, to_markdown.
# Then delete export().
