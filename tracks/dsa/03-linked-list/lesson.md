# Singly linked list

**Why this exists.** A dynamic array keeps items side by side, so inserting at the front shifts every
element: O(n). A linked list gives up contiguous storage: each item lives in its own **node** that holds
a value and a pointer to the next node. Adding or removing at the front is now just re-pointing, O(1).
The price: no O(1) indexing; to reach item `i` you walk `i` pointers.

```
head                       tail
 |                          |
[3|*]-->[7|*]-->[1|*]-->[9|None]
```

**First principles**
- Keep a `head` pointer (and a `tail`, so appending at the back is O(1) too).
- Most bugs live at the edges: empty list, one node, removing the head, removing the tail. Draw boxes
  and arrows on paper before you code those cases.
- Reversing in place needs three pointers: `prev`, `current`, `next`. At each step save `next`, point
  `current.next` back at `prev`, then move both forward.

**The rule for this exercise.** Store items in `Node` objects only. No Python list inside the class
(the tests check the instance attributes).

## Your task (`exercise.py`)
`Node(value, next=None)` is given. Implement `LinkedList` with attributes `head`, `tail`:
- `push_front(x)`, `push_back(x)`: O(1).
- `pop_front()`: remove and return the first value; `IndexError` if empty.
- `x in ll` (`__contains__`), `len(ll)` (keep a counter so it is O(1)), and iteration from head to tail.
- `remove(x) -> bool`: delete the first node holding `x`; return whether something was removed. Keep
  `tail` correct when the last node goes.
- `reverse()`: reverse the list in place (no new nodes). `head` and `tail` swap roles.

Example: push_back 1, 2, 3; push_front 0 -> `[0, 1, 2, 3]`; reverse -> `[3, 2, 1, 0]`.
