class HashMap:
    def __init__(self, num_buckets: int = 8):
        self._buckets = [[] for _ in range(num_buckets)]
        self._size = 0

    def _bucket(self, key) -> list:
        return self._buckets[hash(key) % len(self._buckets)]

    def put(self, key, value) -> None:
        bucket = self._bucket(key)
        for pair in bucket:
            if pair[0] == key:
                pair[1] = value
                return
        bucket.append([key, value])
        self._size += 1
        if self._size / len(self._buckets) > 0.75:
            self._resize(2 * len(self._buckets))

    def _resize(self, n: int) -> None:
        old = self._buckets
        self._buckets = [[] for _ in range(n)]
        for bucket in old:
            for pair in bucket:
                self._bucket(pair[0]).append(pair)

    def get(self, key, default=None):
        for k, v in self._bucket(key):
            if k == key:
                return v
        return default

    def remove(self, key):
        bucket = self._bucket(key)
        for i, (k, v) in enumerate(bucket):
            if k == key:
                bucket.pop(i)
                self._size -= 1
                return v
        raise KeyError(key)

    def keys(self) -> list:
        return [k for bucket in self._buckets for k, _ in bucket]

    def __contains__(self, key) -> bool:
        return any(k == key for k, _ in self._bucket(key))

    def __len__(self) -> int:
        return self._size
