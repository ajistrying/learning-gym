# Count subarrays with sum k

**Why this pattern exists.** Questions about sums of contiguous ranges are everywhere: "total sales
between day i and day j", "how many stretches sum to k". Summing each range from scratch costs O(n)
per range and O(n^2) ranges. **Prefix sums** turn every range sum into one subtraction:

```
nums   =    [ 3,  4, -2,  5]
P      = [0, 3,  7,  5, 10]       P[i] = sum of the first i numbers
sum(nums[1..3]) = P[4] - P[1] = 10 - 3 = 7
```

**Adding a hash map.** We want the number of pairs `i < j` with `P[j] - P[i] == k`, i.e. for each
`j`, how many earlier prefixes equal `P[j] - k`. Walk left to right keeping a dict
`count[prefix_value] -> how many times seen so far`. At each step:

1. update the running prefix sum `p`;
2. add `count[p - k]` to the answer (every earlier prefix with that value starts a valid subarray);
3. record `p` in `count`.

Seed the dict with `{0: 1}`: the empty prefix, so subarrays that start at index 0 are counted.

**Why not a sliding window?** A window needs positive numbers (shrinking must lower the sum). Prefix
sums + hashing do not care about signs, so they handle negatives and zeros. This "complement lookup"
is the same idea as the classic two-sum-with-a-dict: look for what you need, then remember what you
have.

## Your task (`exercise.py`)
`count_subarrays(nums, k) -> int`: number of contiguous, non-empty subarrays whose sum is exactly `k`.
Numbers may be negative or zero.

Examples: `([1, 1, 1], 2) -> 2`, `([3, 4, -2, 5], 7) -> 2` (`[3, 4]` and `[4, -2, 5]`),
`([0, 0], 0) -> 3`, `([], 0) -> 0`.

The tests include 50,000 numbers, so O(n^2) will time out.
