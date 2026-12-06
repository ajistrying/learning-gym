# Fast and slow pointers: cycles and middles

**Why this pattern exists.** A singly linked list only lets you walk forward, and you often don't know
its length. Two questions come up constantly: *does this list loop back on itself?* and *where is its
middle?* The obvious answers cost memory: remember every node you visited in a set (O(n) space), or
copy the nodes into an array and index it. **Two pointers moving at different speeds** answer both
with O(1) extra space and one pass.

**First principles**
- `slow` moves 1 step, `fast` moves 2 steps per iteration.
- **No cycle:** `fast` reaches `None` first. When it does, `slow` has gone half as far: the middle.
- **Cycle:** both pointers end up going round the loop forever. Inside the loop, `fast` gains exactly
  one node per iteration on `slow`, so the gap shrinks by 1 each step and must hit 0. They meet, and
  they meet within one lap of `slow` (it can't jump over: the gap goes 3, 2, 1, 0).

**Where does the cycle start? (Floyd's second phase).** Let `a` = steps from head to the cycle start,
`L` = cycle length, and say they meet `b` steps into the cycle.

```
head --a steps--> S (cycle start)
                  ^           \
                   \           b steps
                    \           v
                     <-- L-b --- M (meeting point)
```

`slow` walked `a + b`. `fast` walked twice that, `2(a + b)`, which is also `a + b + kL` (it did extra
laps). So `a + b = kL`, i.e. `a = kL - b`. Walking `a` steps forward from `M` is walking `kL - b`:
finish the current lap (`L - b` steps reaches S) then whole laps. **So: put one pointer back at head,
leave the other at M, move both 1 step at a time; they meet exactly at S.**

**Trace** on `3 -> 2 -> 0 -> -4 -> (back to 2)`:

```
step   slow   fast
0      3      3
1      2      0
2      0      2      (fast: 0 -> -4 -> 2)
3      -4     -4     meet at M = -4
phase 2: p = head(3), q = M(-4)
         p=2, q=2    -> cycle starts at node 2
```

**Middle node.** Loop `while fast and fast.next`: when it stops, `slow` is the middle. For even
length this gives the **second** middle (`[1,2,3,4] -> 3`). Use `while fast.next and fast.next.next`
for the first middle (what you want when splitting a list in half for merge sort or reorder).

**Complexity.** O(n) time (the cycle phase is at most `a + L` steps for slow), O(1) extra space.

**Rules for this exercise.** Pointers only: no set/dict/list of visited nodes (checked by a memory
probe and a source scan), and don't modify the list (no re-pointing, no overwriting values as
markers). `ListNode` has `__slots__`, so you can't stick a `visited` flag on nodes either.

## Your task (`exercise.py`)
`ListNode(val, next=None)`, `from_list(values, pos=-1)` (tail links to node `pos` if `pos >= 0`) and
`to_list(head)` are provided.
- `has_cycle(head) -> bool`
- `cycle_start(head) -> ListNode | None`: the node where the cycle begins (the node object itself),
  or `None` if there is no cycle.
- `middle_node(head) -> ListNode | None`: middle node; for even length, the second of the two middles.
  `None` for an empty list.

Examples: `from_list([3, 2, 0, -4], pos=1)` -> `has_cycle` True, `cycle_start` is the node holding 2.
`middle_node(from_list([1, 2, 3, 4, 5, 6]))` -> the node holding 4.

## Interview tips and variants
- Say the invariant out loud: "inside the cycle the gap closes by one per step, so they must meet."
- Check `fast and fast.next` before `fast.next.next`; that single line handles empty, 1 and 2 nodes.
- **Find the duplicate number** (array of n+1 values in 1..n, O(1) space): treat `i -> nums[i]` as a
  linked list; the duplicate is the cycle start. Same two phases.
- **Happy number**: the sequence of digit-square sums is a "list"; detect whether it cycles.
- **Palindrome linked list**: find the middle, reverse the second half (next exercise), compare.
- Cycle length: after meeting, keep one pointer still and count steps until the other returns.

## How this connects
Builds on the singly linked list (03). The middle-finding trick is step one of reorder list (48) and of
merge sort on lists; Floyd's idea reappears anywhere a function maps a finite set to itself
(pseudo-random generators, Pollard's rho). Next: rewiring pointers instead of just reading them (46).
