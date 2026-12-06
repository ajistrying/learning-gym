# Jump game: can you reach the end, and in how few jumps?

**Why this pattern exists.** A **greedy** algorithm builds the answer one locally best choice at a time
and never reconsiders. When it works it is usually the fastest possible solution (one pass, O(1)
space). The catch: it is only correct when you can *prove* that the local choice never hurts. This
module is about doing that proof, and about recognising when no such proof exists and you need DP.

**The problem.** `nums[i]` is the maximum jump length from index `i` (you may jump any length from 1 to
`nums[i]`). Start at index 0.

### Part 1: can you reach the last index?

DP view: `reachable[j]` is true if some reachable `i < j` has `i + nums[i] >= j`. Filling that table
tries every jump: O(n * max jump), up to O(n^2).

Greedy view: the reachable indices always form a **prefix** `0..reach` (if you can land on `j`, you could
also have jumped shorter, to anything between). So you only need one number, `reach`:

```
nums   2  3  1  1  4          nums   3  2  1  0  4
i=0: reach 2                  i=0: reach 3
i=1: reach 4 >= last: yes     i=1: reach 3, i=2: reach 3, i=3: reach 3
                              i=4 > reach: no (everything funnels into the 0)
```

If you ever stand at an index `i > reach`, there is a gap: return False.

### Part 2: the fewest jumps

Think **BFS by levels**: level 0 is index 0; level k is every index reachable in exactly k jumps but not
fewer. By the prefix argument, each level is a **contiguous range**, so you never need a queue: scan
level k's range, track the `farthest` index it can reach, and that is where level k+1 ends.

```
nums    2  3  1  1  4
index   0  1  2  3  4
level   0 [1  1] [2  2]
i=0: farthest 2; end of level 0 -> jumps 1, level ends at 2
i=1: farthest 4;  i=2: end of level 1 -> jumps 2, level ends at 4 >= last: done -> 2
```

If a level ends and `farthest` didn't move past it, the next level is empty: unreachable (-1).

### Why greedy is correct here (the "stays ahead" argument)

Claim: after k jumps, greedy's frontier (`level_end`) is at least as far as **any** strategy can be after
k jumps. Base: k = 0, both at 0. Step: any strategy's k-th position p is within greedy's level-k range
(induction), so its next position is at most `p + nums[p] <= farthest`, which is greedy's next frontier.
So greedy reaches the last index no later than any other strategy: it is optimal.

### When the obvious greedy is wrong

"Always jump as far as you can" sounds greedy too, and it is **wrong**: on `[2, 3, 1, 1, 4]` it goes
0 -> 2 -> 3 -> 4 (3 jumps), but 0 -> 1 -> 4 takes 2. Distance isn't what matters; *where you can go next*
is. The correct greedy picks the jump that maximises `i + nums[i]`, which is what the level scan does.

And sometimes no greedy works: give each index a landing cost `cost[i]` and ask for the cheapest way to
the end. With `nums = [2, 2, 2, 1, 0]` and `cost = [0, 1, 100, 1, 0]`, the best-reach choice from index 0
is index 2 (reach 4), total cost 100; the cheap route is 0 -> 1 -> 3 -> 4, cost 2, with *more* jumps.
A local choice can't see that, so you need DP (`best[j] = cost[j] + min best[i]` over the `i` that can
reach `j`), or Dijkstra. Rule of thumb: when choices carry different weights, suspect DP.

**Complexity.** Both parts: O(n) time, O(1) extra space.

## Your task (`exercise.py`)
- `can_jump(nums) -> bool`: can you reach the last index from index 0? (`nums` non-empty, values >= 0.)
- `min_jumps(nums) -> int`: the fewest jumps to reach the last index; `0` if `len(nums) == 1`;
  `-1` if it is unreachable.

Examples: `can_jump([2,3,1,1,4]) -> True`, `can_jump([3,2,1,0,4]) -> False`,
`min_jumps([2,3,1,1,4]) -> 2`, `min_jumps([0,1]) -> -1`. Large inputs (200,000) must run in O(n).

## Interview tips and variants
- Start by saying the DP (it is correct), then: "the reachable set is a prefix, so I only need its end".
  Showing that you *derived* the greedy is worth more than knowing it.
- In min jumps, loop to `len(nums) - 1`, not `len(nums)`: once you stand on the last index you don't jump
  again (the classic off-by-one that gives `answer + 1`).
- Variants: Jump Game III (jump exactly `+/- nums[i]`, reach a 0: plain BFS/DFS, not greedy); Jump Game
  VI (score sum with jumps up to k: DP + monotonic deque); minimum refuelling stops (greedy with a heap).

## How this connects
Part 2 is BFS (10, 28) with the queue compressed into two integers because levels are contiguous. Next,
interval scheduling (57) proves greedy correct with an *exchange argument* instead; gas station (58) uses
a counting argument. When the proofs fail you are in dynamic programming (36-40): coin change (38) is
the classic "greedy looks right but isn't".
