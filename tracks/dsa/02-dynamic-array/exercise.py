class DynamicArray:
    def __init__(self):
        raise NotImplementedError

    @property
    def capacity(self) -> int:
        raise NotImplementedError

    def __len__(self) -> int:
        raise NotImplementedError

    def __getitem__(self, i: int):
        raise NotImplementedError

    def __setitem__(self, i: int, value) -> None:
        raise NotImplementedError

    def __iter__(self):
        raise NotImplementedError

    def append(self, value) -> None:
        raise NotImplementedError

    def pop(self):
        raise NotImplementedError
