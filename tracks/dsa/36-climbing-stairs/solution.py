def count_ways(n: int, steps: tuple[int, ...] = (1, 2)) -> int:
    dp = [1] + [0] * n
    for i in range(1, n + 1):
        dp[i] = sum(dp[i - s] for s in steps if s <= i)
    return dp[n]


def min_cost_to_top(cost: list[int]) -> int:
    two_back = one_back = 0  # cheapest cost to reach position i-2 and i-1
    for i in range(2, len(cost) + 1):
        two_back, one_back = one_back, min(one_back + cost[i - 1], two_back + cost[i - 2])
    return one_back
