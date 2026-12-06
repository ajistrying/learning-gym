def single_number(nums) -> int:
    x = 0
    for v in nums:
        x ^= v  # pairs cancel: v ^ v == 0
    return x


def count_bits(n: int) -> list[int]:
    bits = [0] * (n + 1)
    for i in range(1, n + 1):
        bits[i] = bits[i >> 1] + (i & 1)
    return bits


def is_power_of_two(n: int) -> bool:
    return n > 0 and n & (n - 1) == 0


def lowest_set_bit(n: int) -> int:
    return n & -n


def subsets(items) -> list[list]:
    n = len(items)
    return [[items[i] for i in range(n) if mask >> i & 1] for mask in range(1 << n)]


def reverse_bits(n: int, width: int = 32) -> int:
    out = 0
    for _ in range(width):
        out = (out << 1) | (n & 1)
        n >>= 1
    return out
