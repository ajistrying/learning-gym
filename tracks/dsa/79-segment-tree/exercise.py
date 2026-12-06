class SegmentTree:
    def __init__(self, values, combine, identity):
        raise NotImplementedError

    def __len__(self) -> int:
        raise NotImplementedError

    def update(self, i: int, value) -> None:
        raise NotImplementedError

    def query(self, lo: int, hi: int):
        raise NotImplementedError
