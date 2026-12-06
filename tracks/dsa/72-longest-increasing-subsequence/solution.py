from bisect import bisect_left


def lis_length_quadratic(nums: list[int]) -> int:
    dp = [1] * len(nums)  # dp[i] = longest strictly increasing subsequence ending at i
    for i in range(len(nums)):
        for j in range(i):
            if nums[j] < nums[i] and dp[j] + 1 > dp[i]:
                dp[i] = dp[j] + 1
    return max(dp, default=0)


def lis_length(nums: list[int]) -> int:
    tails = []  # tails[k] = smallest tail of any increasing subsequence of length k + 1
    for x in nums:
        k = bisect_left(tails, x)
        if k == len(tails):
            tails.append(x)
        else:
            tails[k] = x
    return len(tails)


def longest_increasing_subsequence(nums: list[int]) -> list[int]:
    tails, tail_idx = [], []  # tail values, and the index in nums each one came from
    parent = [-1] * len(nums)
    for i, x in enumerate(nums):
        k = bisect_left(tails, x)
        if k:
            parent[i] = tail_idx[k - 1]
        if k == len(tails):
            tails.append(x)
            tail_idx.append(i)
        else:
            tails[k], tail_idx[k] = x, i
    out, i = [], tail_idx[-1] if tail_idx else -1
    while i != -1:
        out.append(nums[i])
        i = parent[i]
    return out[::-1]
