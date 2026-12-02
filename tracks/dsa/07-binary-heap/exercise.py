class MinHeap:
    def __init__(self):
        self._items = []

    @classmethod
    def from_list(cls, items) -> "MinHeap":
        raise NotImplementedError

    def push(self, value) -> None:
        raise NotImplementedError

    def pop(self):
        raise NotImplementedError

    def peek(self):
        raise NotImplementedError

    def __len__(self) -> int:
        raise NotImplementedError
