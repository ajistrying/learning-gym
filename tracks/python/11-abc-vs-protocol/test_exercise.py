import io
from abc import ABC
from typing import Protocol

import pytest

from exercise import CsvExporter, Exporter, JsonExporter, Sink, export_to

ROWS = [{"name": "ann", "age": 3}, {"name": "bob", "age": 4}]


def test_exporter_is_abstract():
    assert issubclass(Exporter, ABC)
    with pytest.raises(TypeError):
        Exporter()

    class Lazy(Exporter):
        pass
    with pytest.raises(TypeError):
        Lazy()


def test_template_method_lives_on_the_base():
    assert "export" in Exporter.__dict__
    assert "export" not in CsvExporter.__dict__ and "export" not in JsonExporter.__dict__

    class Upper(Exporter):
        def serialize(self, rows):
            return "X"
    assert Upper().export([{}]) == "X\n"
    with pytest.raises(ValueError):
        Upper().export([])


def test_csv_and_json():
    assert CsvExporter().export(ROWS) == "name,age\nann,3\nbob,4\n"
    assert JsonExporter().export(ROWS) == '[{"age": 3, "name": "ann"}, {"age": 4, "name": "bob"}]\n'
    with pytest.raises(ValueError):
        JsonExporter().export([])


def test_sink_protocol_accepts_anything_with_write():
    assert Protocol in Sink.__mro__
    buf = io.StringIO()
    export_to(CsvExporter(), ROWS, buf)
    assert buf.getvalue() == "name,age\nann,3\nbob,4\n"

    class Recorder:
        def __init__(self):
            self.chunks = []

        def write(self, text):
            self.chunks.append(text)
            return len(text)
    r = Recorder()
    export_to(JsonExporter(), [{"a": 1}], r)
    assert r.chunks == ['[{"a": 1}]\n']
