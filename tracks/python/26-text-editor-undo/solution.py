from collections.abc import Callable
from dataclasses import dataclass
from typing import Protocol


class Buffer:
    """The state edits operate on: text and cursor, nothing else."""

    def __init__(self) -> None:
        self.text = ""
        self.cursor = 0

    def splice_in(self, pos: int, s: str) -> None:
        self.text = self.text[:pos] + s + self.text[pos:]
        self.cursor = pos + len(s)

    def splice_out(self, pos: int, length: int) -> None:
        self.text = self.text[:pos] + self.text[pos + length:]
        self.cursor = pos


class Edit(Protocol):
    def apply(self, buf: Buffer) -> None: ...
    def revert(self, buf: Buffer) -> None: ...


@dataclass
class Insert:
    pos: int
    text: str

    def apply(self, buf: Buffer) -> None:
        buf.splice_in(self.pos, self.text)

    def revert(self, buf: Buffer) -> None:
        buf.splice_out(self.pos, len(self.text))


@dataclass
class Delete:
    pos: int   # start of the removed range
    text: str  # what was removed, so it can be restored

    def apply(self, buf: Buffer) -> None:
        buf.splice_out(self.pos, len(self.text))

    def revert(self, buf: Buffer) -> None:
        buf.splice_in(self.pos, self.text)


def _check(n: int) -> None:
    if n < 0:
        raise ValueError(f"n must be >= 0, got {n}")


class Editor:
    def __init__(self) -> None:
        self._buf = Buffer()
        self._undo: list[Edit] = []
        self._redo: list[Edit] = []
        self._typing = False  # True while the last call was a one-character insert

    @property
    def text(self) -> str:
        return self._buf.text

    @property
    def cursor(self) -> int:
        return self._buf.cursor

    def insert(self, s: str) -> None:
        if not s:
            return
        top = self._undo[-1] if self._undo else None
        if len(s) == 1 and self._typing and isinstance(top, Insert):
            self._buf.splice_in(self._buf.cursor, s)
            top.text += s
            self._redo.clear()
        else:
            self._do(Insert(self._buf.cursor, s))
        self._typing = len(s) == 1

    def delete(self, n: int = 1) -> None:
        _check(n)
        start = max(0, self._buf.cursor - n)
        if start == self._buf.cursor:
            return
        self._do(Delete(start, self._buf.text[start:self._buf.cursor]))
        self._typing = False

    def move_left(self, n: int = 1) -> None:
        _check(n)
        self._buf.cursor = max(0, self._buf.cursor - n)
        self._typing = False

    def move_right(self, n: int = 1) -> None:
        _check(n)
        self._buf.cursor = min(len(self._buf.text), self._buf.cursor + n)
        self._typing = False

    def undo(self) -> bool:
        return self._shift(self._undo, self._redo, lambda edit: edit.revert(self._buf))

    def redo(self) -> bool:
        return self._shift(self._redo, self._undo, lambda edit: edit.apply(self._buf))

    def _do(self, edit: Edit) -> None:
        edit.apply(self._buf)
        self._undo.append(edit)
        self._redo.clear()

    def _shift(self, source: list[Edit], target: list[Edit], action: Callable[[Edit], None]) -> bool:
        self._typing = False
        if not source:
            return False
        edit = source.pop()
        action(edit)
        target.append(edit)
        return True
