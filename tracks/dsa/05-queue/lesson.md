# Queues: two stacks and a ring buffer

**Why this exists.** A queue is first in, first out (FIFO): a print spooler, a task queue, the frontier
of a breadth-first search. You add at the back and remove at the front. On a plain array, removing at
the front shifts everything: O(n). Two classic fixes:

**1. Two stacks.** Push new items onto an `inbox` stack. To dequeue, pop from an `outbox` stack; if
the outbox is empty, pour the whole inbox into it first. Pouring reverses the order, so the oldest
item lands on top. Each item is moved at most once, so dequeue is **O(1) amortized**.

```
enqueue 1 2 3      inbox [1 2 3]   outbox []
dequeue            inbox []        outbox [3 2 1] -> pop 1
```

**2. Ring buffer (circular buffer).** A fixed block of `capacity` slots plus a `head` index and a
`size`. The back slot is `(head + size) % capacity`. Indices wrap around instead of shifting, so every
operation is O(1) worst case. Used in audio buffers, network cards, log tails.

```
cap 4, head=2, size=3:   [ c  _  a  b ]     next write goes to (2+3)%4 = 1
                               ^head
```

**The rules.** In `TwoStackQueue` use two Python lists **only as stacks** (`append` and `pop()`).
No `pop(0)`, `insert`, or `collections.deque`; the tests scan your source for those. In `RingBuffer`
allocate `[None] * capacity` once and never change its length.

## Your task (`exercise.py`)
Both classes support `enqueue(x)`, `dequeue() -> x`, `peek() -> x` and `len(q)`. `dequeue`/`peek`
on an empty queue raise `IndexError`.
- `TwoStackQueue()`: unbounded.
- `RingBuffer(capacity)`: `enqueue` on a full buffer raises `OverflowError`; add `is_full()`.
  Store the block in `self._data`.
