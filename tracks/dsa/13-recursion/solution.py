def total(nums: list[int]) -> int:
    if not nums:
        return 0
    return nums[0] + total(nums[1:])


def reverse(s: str) -> str:
    if len(s) <= 1:
        return s
    return reverse(s[1:]) + s[0]


def power(x, n: int):
    if n == 0:
        return 1
    half = power(x, n // 2)
    return half * half * (x if n % 2 else 1)


def flatten(nested: list) -> list:
    if not nested:
        return []
    head, rest = nested[0], flatten(nested[1:])
    return (flatten(head) if isinstance(head, list) else [head]) + rest
