# Shortest stretch reaching a target sum

**Why this pattern exists.** The last exercise maximized a window while keeping it valid. Its twin
**minimizes** a window while keeping it valid: grow until the window satisfies the condition, then
shrink from the left as long as it still does, recording the size each time.

```
nums = [2, 3, 1, 2, 4, 3], target 7
[2 3 1 2]       sum 8 >= 7  -> record 4, drop 2 -> [3 1 2] sum 6, too small
[3 1 2 4]       sum 10      -> record 4, drop 3 -> [1 2 4] sum 7 -> record 3, drop 1 -> [2 4] 6
[2 4 3]         sum 9       -> record 3, drop 2 -> [4 3] sum 7 -> record 2   <- answer
```

**Why it is O(n).** The right edge moves n times. The left edge only moves forward and never past the
right edge, so it also moves at most n times in total, no matter how the inner `while` loop looks.
That is the **amortized** argument every sliding-window solution relies on.

**Why it needs positive numbers.** The window is valid when `sum >= target`. With only positive
numbers, adding an element always increases the sum and removing one always decreases it, so once a
window starting at `left` is valid, no longer window starting at `left` can be the answer and it is
safe to drop `left`. With negatives that breaks (you would need prefix sums and a monotonic deque).

**Template:**

```
left, total = 0, 0
for right, x in enumerate(nums):
    total += x
    while total >= target:
        best = min(best, right - left + 1)
        total -= nums[left]; left += 1
```

## Your task (`exercise.py`)
`shortest_at_least(nums, target) -> int`: the length of the shortest **contiguous** subarray whose sum
is `>= target`, or `0` if none exists. All numbers are positive integers and `target >= 1`.

Examples: `([2, 3, 1, 2, 4, 3], 7) -> 2`, `([1, 4, 4], 4) -> 1`, `([1, 1, 1], 11) -> 0`.
