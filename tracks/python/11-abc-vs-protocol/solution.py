import json
from abc import ABC, abstractmethod
from typing import Protocol


class Exporter(ABC):
    def export(self, rows: list[dict]) -> str:
        if not rows:
            raise ValueError("nothing to export")
        return self.serialize(rows) + "\n"

    @abstractmethod
    def serialize(self, rows: list[dict]) -> str: ...


class CsvExporter(Exporter):
    def serialize(self, rows: list[dict]) -> str:
        lines = [",".join(rows[0])] + [",".join(str(v) for v in r.values()) for r in rows]
        return "\n".join(lines)


class JsonExporter(Exporter):
    def serialize(self, rows: list[dict]) -> str:
        return json.dumps(rows, sort_keys=True)


class Sink(Protocol):
    def write(self, text: str) -> int: ...


def export_to(exporter: Exporter, rows: list[dict], sink: Sink) -> None:
    sink.write(exporter.export(rows))
