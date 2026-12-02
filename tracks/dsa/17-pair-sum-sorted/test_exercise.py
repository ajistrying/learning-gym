import random

from exercise import pair_with_sum


class Probe:
    """Read-only sequence that counts reads and fails once over a linear budget."""
    def __init__(self, data):
        self._data, self.reads = list(data), 0
        self.budget = 3 * len(self._data) + 10

    def __len__(self):
        return len(self._data)

    def __getitem__(self, i):
        if not isinstance(i, int):
            raise TypeError("only integer indexing is allowed")
        self.reads += 1
        if self.reads > self.budget:
            raise AssertionError("too many reads: that is not a linear two-pointer scan")
        return self._data[i]


def brute(nums, target):
    return any(nums[i] + nums[j] == target for i in range(len(nums)) for j in range(i + 1, len(nums)))


def check(nums, target):
    got = pair_with_sum(Probe(nums), target)
    if brute(nums, target):
        assert got is not None, (nums, target)
        i, j = got
        assert 0 <= i < j < len(nums) and nums[i] + nums[j] == target
    else:
        assert got is None, (nums, target)


def test_examples():
    check([1, 3, 4, 6, 9, 11], 13)
    assert pair_with_sum(Probe([2, 2]), 4) == (0, 1)
    assert pair_with_sum(Probe([5]), 10) is None
    assert pair_with_sum(Probe([]), 0) is None
    assert pair_with_sum(Probe([1, 2, 3]), 100) is None


def test_negatives_and_duplicates():
    check([-8, -3, -3, 0, 4, 4, 7], 1)
    check([-8, -3, -3, 0, 4, 4, 7], -6)
    check([-8, -3, -3, 0, 4, 4, 7], 8)
    check([-8, -3, -3, 0, 4, 4, 7], 2)


def test_random_small():
    rng = random.Random(6)
    for _ in range(300):
        nums = sorted(rng.randint(-20, 20) for _ in range(rng.randint(0, 12)))
        check(nums, rng.randint(-40, 40))


def test_large_input_is_linear():
    rng = random.Random(7)
    nums = sorted(rng.sample(range(0, 10**7, 2), 100_000))  # all even
    assert pair_with_sum(Probe(nums), 1) is None  # odd target: no pair, worst case
    i, j = 31_000, 77_000
    got = pair_with_sum(Probe(nums), nums[i] + nums[j])
    assert got is not None and nums[got[0]] + nums[got[1]] == nums[i] + nums[j]
