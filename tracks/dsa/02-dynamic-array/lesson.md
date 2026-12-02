# Dynamic array with amortized growth

**Why this exists.** Memory hands out *fixed-size* blocks. A fixed block gives O(1) indexing (slot `i`
lives at `start + i`), but you cannot grow it in place. A dynamic array (Python's `list`, Java's
`ArrayList`, C++'s `vector`) hides that: it keeps a block with spare room and, when the block is full,
allocates a bigger one and copies everything over.

**First principles**
- `size` is how many items you hold; `capacity` is how many slots the block has.
- Grow by a **factor** (double), never by a constant (+10). Doubling means copies happen at sizes
  1, 2, 4, 8, ... and that series adds up to less than `2n`. So n appends cost O(n) total: **O(1)
  amortized** each, even though one unlucky append is O(n).
- Growing by +10 makes copies happen every 10 appends: total ~ n^2/20, i.e. O(n) per append.

```
cap 4: [a b c d]          append e -> full!
cap 8: [a b c d e _ _ _]  (4 copies, then write e)
```

**The rule for this exercise.** Pretend Python's list is raw memory. You may allocate a block with
`[None] * capacity` and read/write slots by index. You may **not** call `append`, `insert`, `pop`,
`extend` or slicing on it to change its length. The tests check that `len(self._data) == capacity`.

## Your task (`exercise.py`)
Implement `DynamicArray`:
- Starts with `capacity == 1`, `len == 0`, `copies == 0`. Store slots in `self._data`.
- `append(x)`: if full, allocate a block twice as large, copy each element (add 1 to `self.copies` per
  element copied), then write `x`.
- `a[i]` and `a[i] = x` for `0 <= i < len(a)`; anything else raises `IndexError` (no negative indices).
- `pop()`: remove and return the last item; `IndexError` if empty. No need to shrink.
- `len(a)`, iteration in order, and a read-only `capacity` property.
