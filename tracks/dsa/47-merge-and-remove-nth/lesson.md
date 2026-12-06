# Merge two sorted lists and remove the nth node from the end

**Why this pattern exists.** Two small problems, two tricks you will reuse forever:
- **Dummy node**: build a result list without an "is this the first node?" branch.
- **Two pointers with a fixed gap**: find a position measured from the *end* of a list you can only
  walk forward, in one pass.

### Merge two sorted lists (dummy node + splicing)

With arrays you'd allocate an output and copy. With linked lists the nodes already exist: you only
**re-point** them. Keep a `tail` pointer to the last node of the result; at each step attach the smaller
head and advance that input. When one input runs out, attach the **whole remainder** of the other in
one assignment (it's already linked and sorted).

```
a: 1 -> 3 -> 7          dummy
b: 2 -> 3 -> 8           tail
step 1: 1 <= 2 take a    dummy -> 1
step 2: 2 <  3 take b    dummy -> 1 -> 2
step 3: 3 vs 3 tie: a    dummy -> 1 -> 2 -> 3(a)
step 4: 3 <  7 take b    ...  -> 3(a) -> 3(b)
step 5: 7 <  8 take a    ...  -> 7
a is empty: tail.next = b (8)   result = dummy.next
```

The `dummy` node exists only so that "append to the result" is always `tail.next = node`, even for the
very first node. Return `dummy.next`.

**Stability.** On ties take from `a` first (`if b.val < a.val: take b else: take a`). Merge sort relies
on this to be a stable sort.

**Don't recurse.** The textbook recursive merge (`a.next = merge(a.next, b)`) is elegant but uses one
stack frame per node: O(n) space, and Python stops at ~1000 frames by default. The tests merge 200,000 nodes.

### Remove the nth node from the end (gap of n)

Counting the length first and walking again works (two passes, still O(n)). The pattern interviewers
want: start two pointers at a dummy node, move `lead` n steps ahead, then move both until `lead` is on
the **last** node. The gap is constant, so `trail` is now on the node **before** the one to delete.

```
remove n=2 from 1 -> 2 -> 3 -> 4 -> 5
D=dummy
lead moves 2:      trail=D, lead=2
move both until lead.next is None:
                   trail=1, lead=3
                   trail=2, lead=4
                   trail=3, lead=5   (lead is last)
trail.next = trail.next.next      1 -> 2 -> 3 -> 5
```

Starting at the dummy (not head) is what makes "remove the head" (`n == length`) work: `trail` stays
on the dummy and `dummy.next` skips the old head.

**Complexity.** Merge: O(len(a) + len(b)) time, O(1) extra space. Remove: O(n) time, O(1) space.

## Your task (`exercise.py`)
`ListNode`, `from_list(values)` and `to_list(head)` are provided.
- `merge_two_sorted(a, b) -> head`: both inputs are sorted ascending; return one sorted list made of the
  **same nodes** (no new nodes, no copying values into a Python list). Ties: nodes from `a` first.
- `remove_nth_from_end(head, n) -> head`: remove the n-th node from the end (`1 <= n <= length`) and
  return the head (which may change, or become `None`).

Examples: `merge([1,2,4], [1,3,4]) -> [1,1,2,3,4,4]`; `remove_nth_from_end([1,2,3,4,5], 2) -> [1,2,3,5]`;
`remove_nth_from_end([1], 1) -> None`.

## Interview tips and variants
- Say "I'll use a dummy node so the head isn't a special case." It signals fluency and avoids bugs.
- For remove-nth, state the invariant: "lead is n nodes ahead of trail, so when lead is the last node,
  trail is just before the target."
- Variants: merge k sorted lists (exercise 33, a heap of heads, or merge pairs); sort a linked list
  (merge sort: split with fast/slow, merge with this function, O(1) extra space bottom-up); find the
  k-th node from the end; delete all nodes with a given value (dummy node again); intersection of two
  lists (walk both, switching to the other head at the end: the pointers meet after len(a)+len(b) steps).

## How this connects
The fast/slow idea from 45 is a *speed* difference; here it is a *position* difference. The merge is the
combine step of merge sort (15) and the inner loop of merging k lists (33). Reorder list (48) uses
middle-finding, reversal and an interleaving merge together.
