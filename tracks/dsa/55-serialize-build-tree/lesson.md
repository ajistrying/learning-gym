# Serialize a tree, and rebuild one from two traversals

**Why this exists.** Trees live in memory as pointers; to store one, send it over a network, or write a
test fixture you need a flat encoding and a way back. This is also the best exercise for the question
"how much information does a traversal really carry?", which is what "construct the tree from preorder
and inorder" is testing.

## I. Serialize / deserialize: write down the gaps
A plain preorder `1 2 3` is ambiguous: 2 could be the left or right child of 1, and 3 could be a child
of 2 or of 1. Record **every missing child** too and the ambiguity disappears:

```
      1                preorder with # for None:
     / \                 1, 2, #, #, 3, 4, #, #, 5, #, #
    2   3
       / \             deserialize reads tokens left to right with the same recursion:
      4   5              build(): token 1 -> node 1, left = build(), right = build()
                                  token 2 -> node 2, left = build() -> '#' None, right -> '#' None
                                  token 3 -> node 3 ... and so on
```

Each `build()` call consumes exactly the tokens of one subtree, so no lengths or brackets are needed.
A tree of n nodes has n + 1 empty children, so the encoding has 2n + 1 tokens. Level order with
`None`s (like `to_level_order`) works just as well; the point is the same: encode the gaps.

Use a separator (`,`) because values can be negative or multi-digit, and a marker that cannot be a
value (`#`).

## II. Build from preorder + inorder
Neither traversal alone determines the tree, but together they do (when values are distinct):
- preorder's **first** value is the root;
- in inorder, everything **left** of the root is the left subtree, everything right is the right
  subtree;
- recurse on both halves.

```
preorder [3, 9, 20, 15, 7]      root 3
inorder  [9, 3, 15, 20, 7]      left of 3: [9]          right of 3: [15, 20, 7]
                                next preorder value 9 is the left root (one node)
      3                         next preorder value 20 is the right root:
     / \                          inorder [15 | 20 | 7] -> left 15, right 7
    9   20
       /  \
      15   7
```

**Making it O(n).** The direct version slices lists and calls `inorder.index(root)` at every node: on a
skewed tree that is O(n^2) (the tests use a 20,000-node line, which takes seconds that way). Instead:
build a dict `value -> inorder index` once, describe each subtree by an index range `(lo, hi)` of
inorder, and take roots from a single moving pointer into preorder: build the left subtree before the
right, and preorder hands out roots in exactly that order.

**Recursion depth.** Every recursive solution here is O(h) deep and the tests include 10,000- and
20,000-node lines; those tests raise the recursion limit to 50,000. In an interview, mention the depth
and that serialize is easy to make iterative (a 49-style stack that also pushes the `None`s).

**Complexity.** Serialize and deserialize: O(n) time and output size. Build: O(n) time with the
index map, O(n) space for the map.

## Your task (`exercise.py`)
`TreeNode`, `from_level_order` and `to_level_order` are given (for the tests; don't use them in your
encoding).
- `serialize(root) -> str` and `deserialize(data) -> TreeNode | None`: any format, but
  `deserialize(serialize(t))` must have the same shape and values as `t`. Values are ints (negative
  allowed, repeats allowed). No `pickle`/`eval`.
- `build_tree(preorder, inorder) -> TreeNode | None`: distinct values; empty lists give `None`. O(n),
  and do not modify the input lists.

## Interview variants
- "Construct from inorder and postorder": postorder's **last** value is the root; build the right
  subtree first.
- "Construct from preorder and postorder": not unique in general (a single child could be either side).
- "Serialize a BST compactly": preorder alone is enough, no `#` markers, because the BST bounds (52)
  tell you where each subtree ends.
- "Serialize an N-ary tree": write each node's child count, or an end-of-children marker.
- "Find duplicate subtrees": serialize every subtree (post-order) and count the strings.

## How this connects
- 49's preorder (with the gaps) is the encoding; 50's level order is the other standard format.
- 52's bounds idea makes the BST version need no markers.
- 51's "each recursive call handles exactly one subtree" is what makes the token iterator work.
- 06 hash map turns `inorder.index` from O(n) into O(1).
