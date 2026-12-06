def product_except_self(nums: list[int]) -> list[int]:
    out = [1] * len(nums)
    pre = 1
    for i, x in enumerate(nums):
        out[i] = pre
        pre *= x
    suf = 1
    for i in range(len(nums) - 1, -1, -1):
        out[i] *= suf
        suf *= nums[i]
    return out


def longest_consecutive(nums: list[int]) -> int:
    present = set(nums)
    best = 0
    for x in present:
        if x - 1 not in present:
            y = x
            while y + 1 in present:
                y += 1
            best = max(best, y - x + 1)
    return best
