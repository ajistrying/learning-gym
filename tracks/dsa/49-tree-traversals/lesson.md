# Tree traversals: recursive and with an explicit stack

**Why this exists.** Almost every tree interview question is a traversal with something done at each
node. Before you can "count paths" or "validate a BST" you need the three depth-first orders to be
reflexes, and you need to know how to run them without recursion, because Python's call stack is
small.

```
        1          preorder  (node, left, right): 1 2 4 5 3 6   copy / serialize a tree
      /   \        inorder   (left, node, right): 4 2 5 1 3 6   sorted order in a BST
     2     3       postorder (left, right, node): 4 5 2 6 3 1   children first: sizes, heights, delete
    / \     \
   4   5     6
```

**First principles.** The three orders are the same walk. Recursion visits every node three times:
on the way down, after returning from the left child, and after returning from the right child. The
order names which of those three moments you record the value at.

```python
def walk(node):
    if node is None:
        return
    # pre: here
    walk(node.left)
    # in: here
    walk(node.right)
    # post: here
```

**Why bother with a stack.** Recursion uses the *call stack* as its stack. CPython stops at about
1000 frames (`sys.getrecursionlimit()`), so a tree that is a 10,000-node line (sorted inserts into an
unbalanced BST make exactly that) raises `RecursionError`. You can raise the limit with
`sys.setrecursionlimit`, but that is a patch: the iterative version keeps its stack on the heap as a
plain list and only stores what it needs. Say this out loud in an interview when the input can be
skewed; recursion depth is O(h), and h can be n.

**Iterative preorder.** Pop a node, record it, push right then left (so left pops first).

```
stack (top at right)   pop   out
[1]                    1     1          push 3, 2
[3, 2]                 2     1 2        push 5, 4
[3, 5, 4]              4     1 2 4
[3, 5]                 5     1 2 4 5
[3]                    3     ...3       push 6
[6]                    6     1 2 4 5 3 6
```

**Iterative inorder.** The stack holds "nodes whose left side I am still finishing". Loop: slide left
from the current node pushing everything; pop one, record it, then move to its right child and repeat.

```
cur=1: push 1, 2, 4       stack [1, 2, 4]
pop 4 -> out 4, cur = 4.right = None
pop 2 -> out 2, cur = 5:  push 5, pop 5 -> out 5, cur = None
pop 1 -> out 1, cur = 3:  push 3, pop 3 -> out 3, cur = 6: push 6, pop 6 -> out 6
```

**Iterative postorder.** Two options. Easy: do a preorder that goes node, *right*, left, then reverse
the output (that reversed is left, right, node). Purist: one stack plus a `prev` pointer, and only
record a node once you come back up from its right child. The easy one is fine in interviews; know the
other exists.

**Complexity.** All six are O(n) time. Extra space is O(h) (stack frames or list entries), which is
O(log n) for a balanced tree and O(n) for a line.

**Stretch (not tested): Morris traversal.** Inorder in O(1) extra space: before going left, make the
rightmost node of the left subtree point back to the current node (a temporary "thread"), and remove
the thread when you come back over it. It mutates the tree during the walk, so it is a party trick more
than a tool, but it is a classic follow-up.

## Your task (`exercise.py`)
`TreeNode(val, left=None, right=None)`, `from_level_order(list)` and `to_level_order(root)` are given
(`[1, None, 2]` means 1 with only a right child 2). Each function takes a root (maybe `None`) and
returns a list of values:
- `preorder(root)`, `inorder(root)`, `postorder(root)`: recursive.
- `preorder_iter(root)`, `inorder_iter(root)`, `postorder_iter(root)`: same output, explicit stack, no
  recursion. The tests run them on 10,000-node lines with the recursion limit at 1000.
- Do not change the tree.

## Interview variants
- "Binary tree inorder traversal, iteratively" (the most asked version of this).
- "Flatten a binary tree to a linked list in preorder."
- "Binary search tree iterator": `next()` / `has_next()` in O(h) memory: the iterative inorder
  stack, paused between calls.
- "Is this tree symmetric / are two trees the same": two traversals in lockstep.

## How this connects
- Builds on 13 recursion (base case, call stack, recursion depth) and 04 stack.
- Inorder of a BST (08) is sorted; 52 uses that to validate a BST and find the kth smallest.
- Postorder is the "return values up the tree" pattern of 51 and 54. Preorder is how 55 serializes.
- 10 graph DFS is the same explicit-stack idea plus a visited set; 50 swaps the stack for a queue.
