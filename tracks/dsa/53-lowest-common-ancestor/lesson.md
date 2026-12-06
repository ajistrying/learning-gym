# Lowest common ancestor: any binary tree, and a BST

**Why this exists.** The lowest common ancestor (LCA) of two nodes is the deepest node that has both
of them in its subtree (a node counts as its own ancestor). It answers "where do these two paths meet":
the nearest shared manager in an org chart, the merge base of two git commits, the distance between
two nodes (`depth(p) + depth(q) - 2 * depth(lca)`). It is a top interview question in two flavours.

```
            3            lca(7, 4) = 2      they split at 2
         /     \         lca(5, 4) = 5      5 is an ancestor of 4 (and of itself)
        5       1        lca(6, 8) = 3      one is left of 3, the other right
       / \     / \
      6   2   0   8
         / \
        7   4
```

**Any binary tree: one post-order pass.** Ask each subtree "did you find p or q?" and return the node
you found (or `None`).

1. Base case: `None` returns `None`; if the node **is** p or q, return it. (No need to look further:
   if the other one is below, this node is the answer; if not, it is somewhere else and a higher node
   will see both.)
2. Recurse left and right.
3. If **both** sides return something, p and q are on different sides: this node is the LCA.
   Otherwise pass up whichever side found something.

```
lca(3)                       p = 7, q = 4
  lca(5)
    lca(6) -> None
    lca(2)
      lca(7) -> 7            is p
      lca(4) -> 4            is q
      both sides found       -> 2
    left None, right 2       -> 2
  lca(1) -> None (0 and 8 find nothing)
left 2, right None           -> 2
```

This is 51's "return values up the tree" again: the return value means "the LCA if I contain both,
else whichever one I contain". Compare nodes with `is`, not values: values can repeat.

**A BST: just walk down.** The ordering tells you where p and q live without searching. If both
values are smaller than the node, both are on the left: go left. Both larger: go right. Otherwise they
split here (or one of them *is* this node), so this node is the LCA.

```
            6        lca(3, 5):  6 > both -> left;  2 < both -> right;  4 is between -> 4
         /     \     lca(2, 4):  6 > both -> left;  2 is p itself -> 2
        2       8
       / \     / \
      0   4   7   9
         / \
        3   5
```

That is a loop, not recursion: O(h) time and O(1) space, and depth never matters.

**Recursion depth.** The general `lca` is O(h) deep; its deep test raises the limit to 30,000.
`lca_bst` must be a loop: its deep test keeps the default limit of 1000.

**Complexity.** General: O(n) time, O(h) stack. BST: O(h) time, O(1) space.

## Your task (`exercise.py`)
`TreeNode`, `from_level_order` and `to_level_order` are given. `p` and `q` are `TreeNode` objects that
are both in the tree (possibly the same node). Return the LCA **node**.
- `lca(root, p, q)`: any binary tree; values may repeat.
- `lca_bst(root, p, q)`: `root` is a valid BST with unique values. Iterative, O(h).

## Interview variants
- "p or q might not be in the tree": the early return is no longer safe; count how many of the two
  you actually found and return the LCA only if the count is 2.
- "Nodes have parent pointers, no root given": walk both up to equal depth, then step together (or
  use the two-pointer trick for the intersection of two linked lists).
- "Distance between two nodes", "LCA of deepest leaves", "LCA of a set of nodes".
- Many queries on a fixed tree: binary lifting or Euler tour + RMQ answer each in O(log n) or O(1).

## How this connects
- 51's bottom-up return values; 52's "which side of this value" reasoning for the BST version.
- 08 BST search is the same loop as `lca_bst`.
- The linked list patterns module's two-pointer tricks solve the parent-pointer version.
- cp-algorithms' binary lifting is the industrial version for many queries on big trees.
