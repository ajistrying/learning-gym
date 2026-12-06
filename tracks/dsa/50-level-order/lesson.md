# Level-order (BFS): levels, right-side view, zigzag

**Why this exists.** Depth-first traversals (49) answer "what is below this node". Some questions are
about *depth* instead: what is on level 3, what is the first node at each depth, what is the minimum
depth of a leaf. Breadth-first search visits the tree one level at a time, which makes those trivial.

```
        1            level 0: [1]           right-side view: 1
      /   \          level 1: [2, 3]                         3
     2     3         level 2: [4, 5, 6]                      6
    / \     \        level 3: [7]                            7   (7 is a *left* child, but it is
   4   5     6                                                    the only node that deep)
      /              zigzag: [1], [3, 2], [4, 5, 6], [7]
     7
```

**First principles.** Replace 49's stack with a **queue** (FIFO). Nodes come out in the order they
were discovered, so everything at depth d comes out before anything at depth d+1.

**The level trick.** To know where one level ends, snapshot `len(queue)` at the start of the level and
pop exactly that many. Everything you enqueue meanwhile belongs to the next level.

```
queue          size  pop -> level      enqueue
[1]            1     1    -> [1]        2, 3
[2, 3]         2     2, 3 -> [2, 3]     4, 5, 6
[4, 5, 6]      3     ...  -> [4, 5, 6]  7
[7]            1     7    -> [7]
```

Then the variants are one-liners on top of the levels: right-side view is the last value of each
level, zigzag reverses every odd level. (You can also zigzag by filling a `deque` with `appendleft` on
odd levels; it does not change the complexity.)

**Python detail.** Use `collections.deque`: `popleft()` is O(1). `list.pop(0)` shifts every remaining
element, so a level-order walk with it is O(n * width).

**Recursion depth.** BFS is a loop, so a 10,000-deep line is no problem. The memory cost moves to the
queue instead: it holds up to one full level, which is about n/2 nodes for the bottom of a perfect
tree. DFS uses O(height), BFS uses O(width). Pick based on the shape you expect.

**Complexity.** O(n) time, O(w) extra space where w is the maximum width.

## Your task (`exercise.py`)
`TreeNode`, `from_level_order` and `to_level_order` are given. Each function takes a root, maybe
`None`:
- `level_order(root) -> list[list]`: values per level, left to right. Empty tree is `[]`.
- `right_side_view(root) -> list`: last value of each level, top to bottom.
- `zigzag(root) -> list[list]`: like `level_order`, but levels 1, 3, 5, ... are right to left.

The tests include a 10,000-deep line and a 65,535-node perfect tree, with a time limit.

## Interview variants
- "Minimum depth of a binary tree": BFS and return at the first leaf (DFS has to see everything).
- "Average of each level", "largest value in each row": same loop, a different reduce per level.
- "Populate next-right pointers": link each node to the next one in its level.
- "Maximum width of a binary tree": carry a position index (2i, 2i+1) with each queued node.
- "Vertical order traversal": BFS carrying a column number, grouped by column.

## How this connects
- Same loop as 10 graph BFS and 28 grid shortest path, minus the visited set (a tree has no cycles).
- 05 queue explains why the deque is O(1) at both ends.
- 55 serializes a tree; level order (like `to_level_order`) is one of the two standard formats.
