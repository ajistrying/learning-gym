import json
from abc import ABC, abstractmethod
from typing import Protocol


class CsvExporter:
    def export(self, rows):
        if not rows:
            raise ValueError("nothing to export")
        lines = [",".join(rows[0])] + [",".join(str(v) for v in r.values()) for r in rows]
        return "\n".join(lines) + "\n"


class JsonExporter:
    def export(self, rows):
        if not rows:  # duplicated validation: belongs in one shared place
            raise ValueError("nothing to export")
        return json.dumps(rows, sort_keys=True) + "\n"


# TODO: Exporter ABC with a template method, Sink Protocol, export_to (see lesson.md)
