# Return values up the tree: depth, diameter, balanced

**Why this exists.** A large share of tree questions have the same answer shape: *ask each child for
some facts about its subtree, combine them at the node, hand the combined facts to the parent.* That
is a post-order traversal where the recursive call **returns** something. Once you see it, max depth,
diameter, balanced, "largest BST subtree", "max path sum" (54) and many more are the same 6 lines.

**The recipe**
1. Decide what a subtree must tell its parent. Often more than the final answer: diameter needs the
   *height* too.
2. Base case: what does an empty subtree report? (height 0, diameter 0, balanced True.)
3. At a node: call left, call right, combine, return. Return a tuple when you need several facts.

```
            1                facts(node) = (height, diameter, balanced)
          /   \
         2     3             facts(4) = facts(5) = (1, 0, True)       leaves
        / \                  facts(3)            = (1, 0, True)
       4   5                 facts(2): children (1,0,T) (1,0,T)
                                      height 1+max(1,1) = 2
                                      diameter max(0, 0, 1+1) = 2      path 4-2-5
                                      balanced |1-1| <= 1  -> (2, 2, True)
                             facts(1): children (2,2,T) (1,0,T)
                                      height 3, diameter max(2, 0, 2+1) = 3 (4-2-1-3)
                                      balanced |2-1| <= 1 -> (3, 3, True)
```

**Diameter in one line.** The longest path *bending at* a node uses the deepest path down each side:
`height(left) + height(right)` edges. The longest path in the subtree either bends here or lies
entirely inside one child, so take the max of those three. No global variable needed: the best so far
rides up in the tuple.

**The trap.** "Balanced" as `abs(height(l) - height(r)) <= 1 and balanced(l) and balanced(r)` calls
`height` again at every node, re-walking each subtree once per ancestor: O(n log n) on a balanced
tree, worse on lopsided ones. Returning height
and balanced *together* makes it one O(n) pass. The tests count how often you read child pointers.

**Recursion depth in Python.** This recursion is O(height) deep. On a 10,000-node line that is 10,000
frames, beyond CPython's default limit of 1000. The deep test raises the limit with
`sys.setrecursionlimit(30_000)`, which is fine on CPython 3.11+ for this depth. In an interview, say
it: "recursion depth is the height; if the tree can be degenerate I would either raise the limit or
convert to an explicit stack." The conversion: an iterative post-order (49) that stores each node's
result in a dict and reads the children's results when it finishes the node.

**Complexity.** O(n) time, O(h) stack.

## Your task (`exercise.py`)
`TreeNode`, `from_level_order` and `to_level_order` are given.
- `max_depth(root) -> int`: nodes on the longest root-to-leaf path; empty tree 0.
- `diameter(root) -> int`: **edges** on the longest path between any two nodes; empty or single 0.
- `is_balanced(root) -> bool`: at every node, subtree heights differ by at most 1.
- `tree_facts(root) -> (max_depth, diameter, is_balanced)` computed in one post-order pass.

Each function must touch every node a constant number of times (tests count child reads on a
1023-node tree) and handle a 10,000-node line in under a second.

## Interview variants
- "Diameter of a binary tree" and "Balanced binary tree": exactly this.
- "Count good nodes" / "maximum difference between node and ancestor": pass facts *down* (min/max so
  far) instead of up. Many problems do both.
- "Largest BST subtree": return (is_bst, size, min, max) from each child.
- "Binary tree cameras", "house robber III": return a small tuple of states per subtree (tree DP).
- "Longest path with the same value", "longest zigzag path": the diameter shape with a different rule.

## How this connects
- Postorder from 49, made useful by returning values; 13 recursion's "trust the recursive call".
- 54's max path sum is this diameter recipe with sums instead of lengths, plus clamping negatives.
- 52 validate BST passes bounds *down*; together they cover both directions of information flow.
- Returning a tuple per subtree is tree DP; 37 house robber's take/skip pair reappears on trees.
