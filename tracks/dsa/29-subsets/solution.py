def subsets(nums: list[int]) -> list[list[int]]:
    out, path = [], []

    def backtrack(i: int) -> None:
        if i == len(nums):
            out.append(path[:])
            return
        path.append(nums[i])
        backtrack(i + 1)
        path.pop()
        backtrack(i + 1)

    backtrack(0)
    return out


def subsets_with_dups(nums: list[int]) -> list[list[int]]:
    nums = sorted(nums)
    out, path = [], []

    def backtrack(start: int) -> None:
        out.append(path[:])
        for j in range(start, len(nums)):
            if j > start and nums[j] == nums[j - 1]:
                continue
            path.append(nums[j])
            backtrack(j + 1)
            path.pop()

    backtrack(0)
    return out
