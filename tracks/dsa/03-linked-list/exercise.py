class Node:
    def __init__(self, value, next=None):
        self.value = value
        self.next = next


class LinkedList:
    def __init__(self):
        raise NotImplementedError

    def push_front(self, value) -> None:
        raise NotImplementedError

    def push_back(self, value) -> None:
        raise NotImplementedError

    def pop_front(self):
        raise NotImplementedError

    def remove(self, value) -> bool:
        raise NotImplementedError

    def reverse(self) -> None:
        raise NotImplementedError

    def __contains__(self, value) -> bool:
        raise NotImplementedError

    def __len__(self) -> int:
        raise NotImplementedError

    def __iter__(self):
        raise NotImplementedError
