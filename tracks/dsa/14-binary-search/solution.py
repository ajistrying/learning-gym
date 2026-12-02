def binary_search(nums, target) -> int:
    i = lower_bound(nums, target)
    return i if i < len(nums) and nums[i] == target else -1


def lower_bound(nums, target) -> int:
    lo, hi = 0, len(nums)
    while lo < hi:
        mid = (lo + hi) // 2
        if nums[mid] < target:
            lo = mid + 1
        else:
            hi = mid
    return lo


def _upper_bound(nums, target) -> int:
    lo, hi = 0, len(nums)
    while lo < hi:
        mid = (lo + hi) // 2
        if nums[mid] <= target:
            lo = mid + 1
        else:
            hi = mid
    return lo


def first_last(nums, target) -> tuple[int, int]:
    first = lower_bound(nums, target)
    if first == len(nums) or nums[first] != target:
        return (-1, -1)
    return (first, _upper_bound(nums, target) - 1)


def search_rotated(nums, target) -> int:
    lo, hi = 0, len(nums) - 1
    while lo <= hi:
        mid = (lo + hi) // 2
        m, l, h = nums[mid], nums[lo], nums[hi]
        if m == target:
            return mid
        if l <= m:  # left half sorted
            if l <= target < m:
                hi = mid - 1
            else:
                lo = mid + 1
        else:  # right half sorted
            if m < target <= h:
                lo = mid + 1
            else:
                hi = mid - 1
    return -1
