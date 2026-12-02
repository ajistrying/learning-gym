def max_loot(values: list[int]) -> int:
    prev2 = prev1 = 0
    for v in values:
        prev2, prev1 = prev1, max(prev1, prev2 + v)
    return prev1


def max_loot_circle(values: list[int]) -> int:
    if len(values) == 1:
        return values[0]
    return max(max_loot(values[1:]), max_loot(values[:-1]))
