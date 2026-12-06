def max_value(weights: list[int], values: list[int], capacity: int) -> int:
    dp = [0] * (capacity + 1)  # dp[c] = best value with total weight <= c, using items seen so far
    for w, v in zip(weights, values):
        for c in range(capacity, w - 1, -1):  # backwards: dp[c - w] is still "without this item"
            if dp[c - w] + v > dp[c]:
                dp[c] = dp[c - w] + v
    return dp[capacity]


def can_partition(nums: list[int]) -> bool:
    total = sum(nums)
    if total % 2:
        return False
    half = total // 2
    dp = [True] + [False] * half  # dp[s] = some subset of the items seen so far sums to s
    for x in nums:
        for s in range(half, x - 1, -1):
            if dp[s - x]:
                dp[s] = True
    return dp[half]


def count_target_sum(nums: list[int], target: int) -> int:
    # (sum of + side) - (sum of - side) = target  =>  plus side = (total + target) / 2
    total = sum(nums)
    if abs(target) > total or (total + target) % 2:
        return 0
    goal = (total + target) // 2
    dp = [1] + [0] * goal  # dp[s] = number of subsets of the items seen so far summing to s
    for x in nums:
        for s in range(goal, x - 1, -1):
            dp[s] += dp[s - x]
    return dp[goal]
