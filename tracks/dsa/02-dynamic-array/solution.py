class DynamicArray:
    def __init__(self):
        self._data = [None]
        self._size = 0
        self.copies = 0

    @property
    def capacity(self) -> int:
        return len(self._data)

    def __len__(self) -> int:
        return self._size

    def _check(self, i: int) -> None:
        if not 0 <= i < self._size:
            raise IndexError(i)

    def __getitem__(self, i: int):
        self._check(i)
        return self._data[i]

    def __setitem__(self, i: int, value) -> None:
        self._check(i)
        self._data[i] = value

    def __iter__(self):
        for i in range(self._size):
            yield self._data[i]

    def append(self, value) -> None:
        if self._size == len(self._data):
            bigger = [None] * (2 * len(self._data))
            for i in range(self._size):
                bigger[i] = self._data[i]
                self.copies += 1
            self._data = bigger
        self._data[self._size] = value
        self._size += 1

    def pop(self):
        if self._size == 0:
            raise IndexError("pop from empty array")
        self._size -= 1
        value, self._data[self._size] = self._data[self._size], None
        return value
