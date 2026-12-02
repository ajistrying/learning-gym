class _Node:
    __slots__ = ("key", "value", "prev", "next")

    def __init__(self, key=None, value=None):
        self.key, self.value = key, value
        self.prev = self.next = None


class LRUCache:
    def __init__(self, capacity: int):
        self.capacity = capacity
        self._map = {}
        self._head, self._tail = _Node(), _Node()
        self._head.next, self._tail.prev = self._tail, self._head

    def _unlink(self, node) -> None:
        node.prev.next, node.next.prev = node.next, node.prev

    def _append(self, node) -> None:
        last = self._tail.prev
        last.next, node.prev, node.next, self._tail.prev = node, last, self._tail, node

    def get(self, key, default=None):
        node = self._map.get(key)
        if node is None:
            return default
        self._unlink(node)
        self._append(node)
        return node.value

    def put(self, key, value) -> None:
        node = self._map.get(key)
        if node is not None:
            node.value = value
            self._unlink(node)
        else:
            node = self._map[key] = _Node(key, value)
            if len(self._map) > self.capacity:
                lru = self._head.next
                self._unlink(lru)
                del self._map[lru.key]
        self._append(node)

    def keys(self) -> list:
        out, node = [], self._head.next
        while node is not self._tail:
            out.append(node.key)
            node = node.next
        return out

    def __len__(self) -> int:
        return len(self._map)
