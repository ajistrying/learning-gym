# Validate a BST and find the kth smallest

**Why this exists.** "Is this a valid BST?" is a top-10 interview question because the obvious answer
is wrong. Checking `left.val < node.val < right.val` at each node only looks one level down, but the
BST rule (08) is about whole subtrees:

```
        5           every node passes the "children" check:
       / \            5: 1 < 5 < 6   ok
      1   6           6: 3 < 6 < 7   ok
         / \        but 3 is in 5's RIGHT subtree, so it must be > 5. Not a BST.
        3   7       (inorder gives 1 5 3 6 7: not sorted)
```

**First principles: pass bounds down.** Each node lives in an interval set by its ancestors. The root
can be anything: `(None, None)`. Going left narrows the upper bound to the node's value; going right
narrows the lower bound.

```
ok(5, lo=None, hi=None)    5 in (-inf, +inf)
  ok(1, None, 5)           1 in (-inf, 5)      ok
  ok(6, 5, None)           6 in (5, +inf)      ok
    ok(3, 5, 6)            3 in (5, 6)?        NO -> False
```

This is the mirror of 51: there, facts flow **up** as return values; here constraints flow **down** as
arguments. Use `None` (or `math.inf`) for "no bound", never a magic integer like `-2**31`: the tests
include values at those extremes.

**Second view: inorder.** A tree is a valid BST exactly when its inorder traversal is strictly
increasing. So you can also walk inorder (49) and compare each value with the previous one. Both are
O(n).

**kth smallest.** Inorder visits values in sorted order, so the kth value it visits is the answer.
Use the iterative inorder from 49 and stop after the kth pop: cost O(h + k) instead of O(n). The tests
count how many nodes you touch.

**Recursion depth.** A BST built from sorted inserts is a line, so depth matters here in practice, not
just in theory. `is_valid_bst` may be recursive (its deep test raises the recursion limit to 30,000;
say in an interview that you would switch to a stack of `(node, lo, hi)` for very skewed trees).
`kth_smallest` must be iterative: its deep test keeps the default limit of 1000.

**Complexity.** Validate: O(n) time, O(h) space. kth smallest: O(h + k) time, O(h) space.

## Your task (`exercise.py`)
`TreeNode`, `from_level_order` and `to_level_order` are given.
- `is_valid_bst(root) -> bool`: strict (duplicates are invalid); an empty tree is valid.
- `kth_smallest(root, k)`: the kth smallest value, 1-based, in a valid BST. Raise `ValueError` if
  `k < 1` or `k` exceeds the number of nodes. Iterative, and stop as soon as you have it.

## Interview variants
- "kth smallest when the tree is modified often": store subtree sizes in each node (an order-statistic
  tree) and descend by size in O(h).
- "Recover a BST where two nodes were swapped": inorder, find the two places the sequence goes down.
- "Inorder successor in a BST": the smallest value greater than x, with or without parent pointers.
- "Convert a sorted array to a height-balanced BST": the middle element is the root, recurse.
- "Range sum of a BST": inorder, but skip subtrees that cannot overlap the range (bounds again).

## How this connects
- 08 BST built the structure and its invariant; this checks the invariant from outside.
- 49's iterative inorder is reused verbatim in `kth_smallest`.
- 51 passes facts up; this passes bounds down. 54's path sums pass a running total down.
- 53's LCA in a BST uses the same "which side is this value on" reasoning.
