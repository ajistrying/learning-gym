def max_water(heights: list[int]) -> int:
    l, r, best = 0, len(heights) - 1, 0
    while l < r:
        best = max(best, min(heights[l], heights[r]) * (r - l))
        if heights[l] < heights[r]:
            l += 1
        else:
            r -= 1
    return best


def trapped_rain(heights: list[int]) -> int:
    l, r = 0, len(heights) - 1
    left_max = right_max = water = 0
    while l <= r:
        left_max = max(left_max, heights[l])
        right_max = max(right_max, heights[r])
        if left_max < right_max:
            water += left_max - heights[l]
            l += 1
        else:
            water += right_max - heights[r]
            r -= 1
    return water
