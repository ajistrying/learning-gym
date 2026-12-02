class TwoStackQueue:
    def __init__(self):
        raise NotImplementedError

    def enqueue(self, value) -> None:
        raise NotImplementedError

    def dequeue(self):
        raise NotImplementedError

    def peek(self):
        raise NotImplementedError

    def __len__(self) -> int:
        raise NotImplementedError


class RingBuffer:
    def __init__(self, capacity: int):
        raise NotImplementedError

    def enqueue(self, value) -> None:
        raise NotImplementedError

    def dequeue(self):
        raise NotImplementedError

    def peek(self):
        raise NotImplementedError

    def is_full(self) -> bool:
        raise NotImplementedError

    def __len__(self) -> int:
        raise NotImplementedError
