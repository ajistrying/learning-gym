# Path sums: root-to-leaf, any downward path, maximum path

**Why this exists.** "Path sum" questions are three of the most asked tree problems, and they climb in
difficulty in a way that exercises every tree skill: passing state **down** (I), pairing that with a
hash map from array problems (II), and returning values **up** while tracking a global best (III,
a classic "hard").

## I. Root-to-leaf path sum: pass the remainder down
Subtract each value from the target on the way down; at a **leaf**, check if nothing is left.

```
            5          target 22: 22 -> 17 after 5 -> 13 after 4 -> 2 after 11 -> 0 after leaf 2: yes
          /   \        target 9:  9 -> 4 after 5 -> 0 after 4, but 4 is not a leaf: no
         4     8
        /     / \      The leaf check matters: [1, 2] with target 1 is False, because
      11    13   4     1 is not a leaf.
     /  \          \
    7    2          1
```

## II. Count downward paths summing to k: prefix sums on the recursion path
A downward path is a slice of some root-to-node path. That turns it into 21 "subarray sum equals k":
keep the running sum from the root, and a path ending at the current node with sum k exists for every
**earlier prefix** equal to `running - k`. Keep a `Counter` of the prefixes on the current path, add
the current one before going into the children, and **remove it when you return**, because once you
back out of a node it is no longer on the path (siblings must not see each other's prefixes).

```
        10         k = 8, walking 10 -> 5 -> 3 -> 3
       /  \        path prefixes so far   running   need running-8   found
      5    -3      {0}                     10        2               0
     / \     \     {0, 10}                 15        7               0
    3   2     11   {0, 10, 15}             18        10              1   (5, 3)
   / \   \         {0, 10, 15, 18}         21        13              0
  3  -2   1        back out of the lower 3 (drop 21), then visit -2 with {0, 10, 15, 18}
```

Seed the counter with `{0: 1}` so paths that start at the root count. Brute force (start a walk at
every node) is O(n^2) on a line; this is O(n).

## III. Maximum path sum (any start, any end): return one thing, track another
A path can bend at most once, at its highest node. For each node compute its **gain**: the best sum of
a path that starts at the node and goes down one side. A child whose gain is negative is not worth
taking, so clamp it at 0.

- The best path **bending here** is `val + max(left_gain, 0) + max(right_gain, 0)`: update a global
  (`nonlocal`) best with it.
- What you **return** to the parent is `val + max(left_gain, right_gain, 0)`: the parent can extend
  only one branch, or the path would fork.

```
      -10            gain(9) = 9           gain(15) = 15, gain(7) = 7
      /  \           at 20: bend = 20 + 15 + 7 = 42  -> best = 42
     9    20                return 20 + max(15, 7) = 35
         /  \        at -10: bend = -10 + 9 + 35 = 34 (< 42)
        15   7       answer 42: the path 15-20-7 never touches the root
```

This is 51's diameter with sums instead of edge counts. Two classic bugs: initialising `best` to 0
(an all-negative tree's answer is its largest single node, not 0), and returning the bent sum to the
parent.

**Recursion depth.** All three recurse O(h) deep. The deep tests (10,000-node lines) raise the
recursion limit to 30,000; mention in an interview that an explicit stack fixes this for degenerate
trees (for II, the stack also has to undo the counter on the way back up: push a "leave" marker).

**Complexity.** All three O(n) time, O(h) extra space (II adds a counter of at most h + 1 prefixes).

## Your task (`exercise.py`)
`TreeNode`, `from_level_order` and `to_level_order` are given. Values can be negative or zero.
- `has_path_sum(root, target) -> bool`: some root-to-leaf path sums to target. Empty tree: False.
- `count_paths(root, k) -> int`: number of downward paths (1+ nodes, parent to child only, may start and
  end anywhere) summing to k. Must be O(n): tested on a 10,000-node line of zeros.
- `max_path_sum(root) -> int`: largest sum over all paths of 1+ nodes, each node used at most once.
  `root` is not None.

## Interview variants
- "Path sum II": return the actual root-to-leaf paths (backtracking: append, recurse, pop).
- "Sum root to leaf numbers": pass `value * 10 + digit` down.
- "Longest path with the same value", "binary tree maximum path sum with k nodes": III's shape.
- "Count paths summing to k in a graph/DAG": II's prefix trick needs a single path, so it only works on
  trees (or along one DFS path).

## How this connects
- 21 subarray sum k is II on an array; here the "array" is the current root-to-node path.
- 51's diameter is III with lengths; both return one value up and keep a best-so-far.
- 52 passes bounds down, as I passes the remainder down.
- 29-31 backtracking use the same "add, recurse, undo" step as II's counter.
