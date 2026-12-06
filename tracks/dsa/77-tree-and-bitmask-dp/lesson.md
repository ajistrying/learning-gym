# DP on trees and bitmasks

**Why this pattern exists.** Not every problem lines up on an array. Org charts, file systems and
dependency trees are trees; "visit every city", "assign every job", "cover every requirement" are about
**sets**. The DP method is unchanged (state, transition, base, order, answer), but the state is a
**subtree** or a **subset**, and the "order" is post-order or increasing bitmask.

## Part 1: house robber on a binary tree

Each node has a value; pick nodes to maximize the sum, never picking a node and its parent
(maximum-weight independent set; NP-hard on general graphs, linear on trees).

The naive recursion: `best(node) = max(val + best(grandchildren...), best(left) + best(right))`.
Each node gets solved from its parent **and** its grandparent, and that multiplies per level:

```
best(root)                          returning a pair instead:
├── best(L)                         go(root) -> (rob, skip)
│   ├── best(LL)  <-- once          ├── go(L) -> (rob, skip)      each node once,
│   └── best(LR)                    │   ├── go(LL)                children before parent
├── best(R)                         │   └── go(LR)                (post-order)
├── best(LL)      <-- twice         └── go(R) -> (rob, skip)
├── best(LR)
├── best(RL) ...                    about 3.2^depth calls  vs  n calls
```

You could memoize `best` in a dict keyed by node. The cleaner move is to make the parent's question
part of the answer: return **both** values for each subtree.

```
+---------------- DP method (tree) -----------------------------------------+
| State      for node v: rob(v)  = best in v's subtree if v is robbed        |
|                        skip(v) = best in v's subtree if v is not robbed    |
| Transition rob(v)  = v.val + skip(left) + skip(right)                      |
|            skip(v) = max(rob(left), skip(left)) + max(rob(right), skip(right))
| Base       empty subtree: (0, 0)                                           |
| Order      post-order: children before their parent (plain recursion)     |
| Answer     max(rob(root), skip(root))                                      |
| Space      O(height) for the recursion; no table, the pairs flow upward   |
+---------------------------------------------------------------------------+
```

Note `skip(v)` uses `max(...)` per child: skipping `v` **allows** robbing a child but does not force it.
Writing `rob(left) + rob(right)` there is the classic bug (the test with a chain `4-1-2-3` catches it).

## Part 2: bitmask DP (assign n tasks to n people)

`cost[i][t]` = cost of person `i` doing task `t`. Each person gets exactly one task, each task one
person; minimize the total. Brute force tries all `n!` assignments (12! ≈ 4.8 * 10⁸). Greedy fails
(`[[1, 2], [1, 100]]`: person 0 grabs task 0 for 1, leaving 100).

The key observation: once tasks `{0, 2, 5}` are handed out to the first 3 people, the rest of the problem
does not care **who** got which, only **which tasks are gone**. So the state is a set. A set of up to
~20 items fits in an int: bit `t` is 1 if task `t` is taken.

```
mask = 0b100101  ->  tasks {0, 2, 5} taken  ->  next person is #3 (popcount)
mask | (1 << t)       add task t            mask & (1 << t)   is t taken?
mask.bit_count()      size of the set       (1 << n) - 1      all tasks taken
```

```
+---------------- DP method (bitmask) --------------------------------------+
| State      dp[mask] = cheapest way for people 0..k-1 to take exactly the   |
|            tasks in mask, where k = popcount(mask)                         |
| Transition person k takes a free task t:                                   |
|            dp[mask | 1<<t] = min(dp[mask | 1<<t], dp[mask] + cost[k][t])   |
| Base       dp[0] = 0 (nobody assigned, nothing spent); others = inf        |
| Order      mask = 0 .. 2^n - 1: adding a bit always gives a bigger number  |
| Answer     dp[(1 << n) - 1]                                                |
| Space      O(2^n)                                                          |
+---------------------------------------------------------------------------+
```

Cost: `2ⁿ` states × `n` transitions. For n = 12 that's ~49,000 steps instead of 479 million.

**When is bitmask DP feasible?** When the state must remember a **set** of things (visited nodes, used
items, covered requirements) and `n` is small: about `2ⁿ * n` up to ~10⁷ steps in Python, so n ≤ 16-20.
Constraints like "n ≤ 12", "n ≤ 15", "n ≤ 20" in a problem statement are the hint. With n = 30, `2³⁰`
states is already a billion: look for structure instead (matching, flow, greedy).

## Your task (`exercise.py`)
`TreeNode(val, left=None, right=None)` is provided (do not change it; nodes hash by identity, so they work
as dict keys).
1. `rob_tree(root) -> int`: maximum sum of node values with no picked node adjacent to its picked
   parent. Values are non-negative. `rob_tree(None) == 0`. Tested on a complete tree of 65,535 nodes
   (exponential recursion times out) and on a 400-node path.
2. `min_assignment_cost(cost) -> int`: `cost` is an `n x n` list of non-negative ints, `0 <= n <= 12`;
   minimum total cost of a one-to-one assignment of people (rows) to tasks (columns). `[] -> 0`.

Examples: the tree `3 -> (2 -> (_, 3), 3 -> (_, 1))` gives `7` (3 + 3 + 1);
`min_assignment_cost([[9, 2, 7, 8], [6, 4, 3, 7], [5, 8, 1, 8], [7, 6, 9, 4]]) == 13`.

## Interview variants
- **Tree DP**: diameter of a tree, max path sum (return "best path going down" and update a global
  "best path through me"), binary tree cameras (3 states per node), sum of distances in a tree
  (re-rooting).
- **Bitmask DP**: shortest path visiting all nodes (BFS over `(node, mask)`), travelling salesman /
  Held-Karp (`dp[mask][last]`, O(2ⁿ·n²)), "partition into k equal-sum subsets", smallest team covering
  all required skills, minimum cost to connect two groups.
- **Bits as state elsewhere**: "longest substring where each vowel appears an even number of times"
  keeps a 5-bit parity mask with a prefix hash map (21).

## How this connects
- 37 (house robber) is Part 1 on a path: `(rob, skip)` per house is the same pair, and 76 (stock
  trading) showed several states per position; here the positions form a tree.
- 13 (recursion) and 08 (BST): post-order recursion is the "order" of tree DP.
- 29/30 (subsets, permutations) enumerated 2ⁿ / n! options; bitmask DP keeps the 2ⁿ subsets as states
  but never enumerates the n! orders that lead to them.
- 73 (knapsack) and 38 kept a number (an amount) as the state; here the state is a set. The question is
  always the same: what is the least the future needs to know?
