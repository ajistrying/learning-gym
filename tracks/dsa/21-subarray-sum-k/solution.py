def count_subarrays(nums: list[int], k: int) -> int:
    seen = {0: 1}
    prefix = answer = 0
    for x in nums:
        prefix += x
        answer += seen.get(prefix - k, 0)
        seen[prefix] = seen.get(prefix, 0) + 1
    return answer
