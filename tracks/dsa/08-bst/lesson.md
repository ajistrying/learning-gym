# Binary search tree

**Why this exists.** A sorted array gives O(log n) search (binary search) but O(n) insert, because
elements shift. A linked list gives cheap insert but O(n) search. A **binary search tree** gets both
cheap-ish: each node splits the remaining keys into "smaller" (left subtree) and "bigger" (right
subtree), so every comparison discards a whole subtree, just like binary search.

```
        8          invariant: everything in the left subtree < node
      /   \                   everything in the right subtree > node
     3     10
    / \      \     in-order (left, node, right): 1 3 6 8 10 14
   1   6      14
```

**First principles**
- **search/insert:** compare, go left or right, repeat until you find the key or fall off the tree
  (that empty spot is where a new key goes).
- **in-order traversal** visits keys in sorted order. That is the BST's superpower.
- **delete** has three cases:
  1. leaf: just unlink it;
  2. one child: replace the node with that child;
  3. two children: copy in the **successor** (smallest key in the right subtree), then delete the
     successor from the right subtree (it has at most one child, so that is case 1 or 2).
- Cost is O(height). Random inserts give height ~ log n; sorted inserts give a chain of height n.

Recursion is natural here: "delete from this subtree and return the new subtree root" keeps the
parent-pointer bookkeeping out of your way.

## Your task (`exercise.py`)
`Node(key, left=None, right=None)` is given. Implement `BST` with a `root` attribute:
- `insert(key)`: duplicates are ignored. `key in tree`, `len(tree)`.
- `delete(key) -> bool`: remove if present; return whether it was there.
- `inorder() -> list` of keys, sorted.
- `min()`, `max()`: raise `ValueError` on an empty tree.
- `height()`: number of nodes on the longest root-to-leaf path; empty tree is 0, single node is 1.
