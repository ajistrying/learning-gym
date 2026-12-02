class TwoStackQueue:
    def __init__(self):
        self._inbox = []
        self._outbox = []

    def enqueue(self, value) -> None:
        self._inbox.append(value)

    def _refill(self) -> None:
        if not self._outbox:
            while self._inbox:
                self._outbox.append(self._inbox.pop())
        if not self._outbox:
            raise IndexError("queue is empty")

    def dequeue(self):
        self._refill()
        return self._outbox.pop()

    def peek(self):
        self._refill()
        return self._outbox[-1]

    def __len__(self) -> int:
        return len(self._inbox) + len(self._outbox)


class RingBuffer:
    def __init__(self, capacity: int):
        self._data = [None] * capacity
        self._head = 0
        self._size = 0

    def enqueue(self, value) -> None:
        if self.is_full():
            raise OverflowError("ring buffer is full")
        self._data[(self._head + self._size) % len(self._data)] = value
        self._size += 1

    def dequeue(self):
        value = self.peek()
        self._data[self._head] = None
        self._head = (self._head + 1) % len(self._data)
        self._size -= 1
        return value

    def peek(self):
        if self._size == 0:
            raise IndexError("ring buffer is empty")
        return self._data[self._head]

    def is_full(self) -> bool:
        return self._size == len(self._data)

    def __len__(self) -> int:
        return self._size
