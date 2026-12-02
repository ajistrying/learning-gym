from dataclasses import dataclass
from typing import Protocol


class Editor:
    def __init__(self) -> None:
        raise NotImplementedError

    @property
    def text(self) -> str:
        raise NotImplementedError

    @property
    def cursor(self) -> int:
        raise NotImplementedError

    def insert(self, s: str) -> None:
        raise NotImplementedError

    def delete(self, n: int = 1) -> None:
        raise NotImplementedError

    def move_left(self, n: int = 1) -> None:
        raise NotImplementedError

    def move_right(self, n: int = 1) -> None:
        raise NotImplementedError

    def undo(self) -> bool:
        raise NotImplementedError

    def redo(self) -> bool:
        raise NotImplementedError
