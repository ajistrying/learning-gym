def can_jump(nums: list[int]) -> bool:
    reach = 0  # farthest index reachable so far
    for i, step in enumerate(nums):
        if i > reach:
            return False  # i is past everything we can reach: a gap
        reach = max(reach, i + step)
    return True


def min_jumps(nums: list[int]) -> int:
    last = len(nums) - 1
    jumps, level_end, farthest = 0, 0, 0  # BFS levels: indices up to level_end cost `jumps` jumps
    for i in range(last):
        farthest = max(farthest, i + nums[i])
        if i == level_end:  # finished scanning this level; the next level ends at farthest
            if farthest <= i:
                return -1  # the next level is empty: stuck
            jumps += 1
            level_end = farthest
            if level_end >= last:
                break
    return jumps
