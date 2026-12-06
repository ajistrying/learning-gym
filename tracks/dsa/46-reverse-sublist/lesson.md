# Reverse a sublist and reverse in k-groups

**Why this pattern exists.** Reversing a whole list (exercise 03) is the warm-up. Interviews ask the
harder cousins: reverse only positions `left..right`, or reverse every block of `k` nodes. These are
**pointer surgery** problems: no clever idea, just four or five pointers that must be re-connected in
the right order. They test whether you can keep a mental picture of the list while you cut it.

**First principles**
- Reversing a run of nodes needs `prev`, `cur`, `nxt`: save `nxt = cur.next`, set `cur.next = prev`,
  advance. After the loop, `prev` is the new front of the run and `cur` is the first node after it.
- A reversed segment has **two loose ends** to re-attach: the node *before* the segment must point to
  the new front, and the old front (now the segment's last node) must point to what came after.
- **Dummy head.** When the segment may start at position 1, "the node before it" doesn't exist. Create
  `dummy = ListNode(None, head)` and work from `dummy`; return `dummy.next`. No special case for the head.

**Worked example: `reverse_between([1,2,3,4,5], 2, 4)`**

```
dummy -> 1 -> 2 -> 3 -> 4 -> 5
         ^before  ^first (will become segment tail)

reverse 3 nodes starting at first:
  2.next = None, 3.next = 2, 4.next = 3      prev = 4, cur = 5

re-attach the loose ends:
  before.next = prev   (1 -> 4)
  first.next  = cur    (2 -> 5)

dummy -> 1 -> 4 -> 3 -> 2 -> 5
```

**k-groups.** Repeat the same surgery group by group:
1. From `group_prev` (starts at dummy), walk `k` steps to find `kth`. If you fall off the end, the
   remaining short group stays as it is: done.
2. `group_next = kth.next`. Reverse the group, starting with `prev = group_next` so the group's new
   tail already points at the rest of the list.
3. `first = group_prev.next` (the old front, now the group's tail); `group_prev.next = kth`;
   `group_prev = first`.

```
k = 2:   d -> 1 -> 2 -> 3 -> 4 -> 5
group 1: d -> 2 -> 1 -> 3 -> 4 -> 5      group_prev = 1
group 2: d -> 2 -> 1 -> 4 -> 3 -> 5      group_prev = 3
group 3: only 5 left, fewer than k -> stop
```

**Complexity.** O(n) time: every node is visited a constant number of times (once to count the group,
once to reverse it). O(1) extra space. A recursive k-group solution is shorter but uses O(n/k) stack;
with `k = 2` and 200,000 nodes that is Python's recursion limit.

**Rules for this exercise.** Re-point `.next`; don't copy values into a Python list, don't create new
nodes, don't swap `.val` fields. The tests check node identity, scan the source, and measure memory.

## Your task (`exercise.py`)
`ListNode`, `from_list(values)` and `to_list(head)` are provided.
- `reverse_between(head, left, right) -> head`: reverse the nodes at 1-indexed positions `left..right`
  inclusive (`1 <= left <= right <= length`) and return the new head.
- `reverse_k_group(head, k) -> head`: reverse each consecutive group of `k` nodes (`k >= 1`); a final
  group shorter than `k` keeps its order.

Examples: `[1,2,3,4,5]`, 2, 4 -> `[1,4,3,2,5]`; k-groups of `[1,2,3,4,5]` with k=2 -> `[2,1,4,3,5]`,
with k=3 -> `[3,2,1,4,5]`.

## Interview tips and variants
- Draw it. Name the pointers (`before`, `first`, `prev`, `cur`) on paper before writing a line; most bugs
  are a lost reference because `nxt` wasn't saved before `cur.next` was overwritten.
- Reach for a dummy head whenever the head might change. It is the most reused trick in this module.
- Test the edges aloud: `left == right`, `left == 1`, `right == length`, `k == 1`, `k == length`, `k > length`.
- Variants: swap nodes in pairs (k = 2), reverse alternate k-groups, rotate a list by k (find the new
  tail, close the ring, cut it), palindrome check (reverse the second half, compare, optionally restore).

## How this connects
The `prev/cur/nxt` loop is from exercise 03. The dummy head reappears in merging and removing nodes (47)
and in reorder list (48), which also reverses the second half of a list. The same re-attach-the-loose-
ends thinking is what an LRU cache (12) does with a doubly linked list.
