# Binary min-heap

**Why this exists.** Often you don't need everything sorted, you just need the **smallest** item, over
and over, while new items keep arriving: a scheduler picking the next job, Dijkstra picking the closest
node, merging sorted streams. A sorted list makes insertion O(n). A **heap** keeps a weaker order
("every parent <= its children") that is cheap to maintain: O(log n) push and pop, O(1) peek.

**A tree stored in an array.** A heap is a *complete* binary tree (every level full except the last,
filled left to right), so it packs into a list with no gaps:

```
          1               index: 0  1  2  3  4  5
        /   \             value: 1  3  2  7  4  5
       3     2
      / \   /             children of i: 2i+1, 2i+2
     7   4 5              parent of i:   (i-1)//2
```

- **push:** append at the end, then **sift up**: swap with the parent while smaller than it.
- **pop:** the min is at index 0. Move the last item to the root, then **sift down**: swap with the
  smaller child while bigger than it.
- **heapify (from_list):** pushing n items one by one is O(n log n). Faster: put them all in the array
  and sift down every non-leaf from the last one (`n//2 - 1`) back to the root. That is O(n).

**The rule for this exercise.** Don't import `heapq` (the tests check). Compare items only with `<`
(the tests use items that count their comparisons).

## Your task (`exercise.py`)
Implement `MinHeap` storing the array in `self._items`:
- `push(x)`, `pop() -> smallest`, `peek() -> smallest`; `pop`/`peek` on empty raise `IndexError`.
- `len(h)`.
- `MinHeap.from_list(items)` (classmethod): build a heap in O(n) with bottom-up heapify. Don't mutate
  the caller's list.
