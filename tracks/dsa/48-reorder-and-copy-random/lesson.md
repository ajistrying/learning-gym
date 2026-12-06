# Reorder a list and copy a list with random pointers

**Why this exercise exists.** Real interview problems rarely use one trick. These two are built from the
pieces of 45-47, and the skill being tested is **decomposition**: "this is middle + reverse + merge",
said out loud in the first two minutes.

### Reorder list: `L0 -> L1 -> ... -> Ln` becomes `L0 -> Ln -> L1 -> Ln-1 -> ...`

You need to alternate between the front and the back, but a singly linked list can't walk backwards.
With an array of nodes it's easy (two indices), but that is O(n) extra space. Instead:

1. **Find the middle** with fast/slow (45). Stop on the *first* middle (`while fast.next and
   fast.next.next`) so the first half keeps the extra node when the length is odd.
2. **Cut and reverse** the second half (03/46). Now the back of the list is at the front of half two.
3. **Interleave** the halves (the merge loop from 47, alternating instead of comparing).

```
1 -> 2 -> 3 -> 4 -> 5
middle: slow stops at 3       halves: 1 -> 2 -> 3     4 -> 5
reverse second half:          1 -> 2 -> 3     5 -> 4
interleave:                   1 -> 5 -> 2 -> 4 -> 3
```

Cutting matters: set `slow.next = None`, or the first half still runs into the second and you build a
cycle. In the interleave, save both `next`s before re-pointing anything.

### Copy a list with random pointers

Each node has `next` and `random` (any node or `None`). Make a deep copy: new nodes, same shape.

The hard part is `random`: when you create the copy of node X, X's random target may not have a copy
yet, and even if it does, how do you find it? The standard answer is a **hash map old -> new** (two
passes: create all copies, then wire `next` and `random` through the map). That is O(n) extra space;
it's exactly what Python's `copy.deepcopy` does with its `memo` dict.

**O(1) extra space: weave the copies into the original.**

```
1) weave      A -> A' -> B -> B' -> C -> C'        (A' = copy of A, inserted right after it)
2) randoms    A'.random = A.random.next            (the copy of any node is the node after it)
3) unweave    A -> B -> C   and   A' -> B' -> C'   (restore the original, detach the copy)
```

The insight: the map you need ("where is the copy of X?") can be stored in the structure itself, as
"the node right after X". Step 3 must put the original back exactly as it was; callers don't expect
their input to be modified.

**Complexity.** Reorder: O(n) time, O(1) extra space. Copy: O(n) time, O(1) extra space beyond the n
new nodes (which are the output, so they don't count). Hash-map version: O(n) time, O(n) extra.

## Your task (`exercise.py`)
`ListNode`, `from_list`, `to_list`, plus `RandomNode(val, next=None, random=None)`,
`from_pairs([(val, random_index_or_None), ...])` and `to_pairs(head)` are provided.
- `reorder_list(head) -> None`: reorder in place to `L0, Ln, L1, Ln-1, ...` by re-pointing the existing
  nodes (no new nodes, no swapping `.val`, O(1) extra space).
- `copy_random_list(head) -> RandomNode | None`: return a deep copy; no copied node may be an original
  node or point (`next` or `random`) into the original list. The original must be unchanged afterwards.
  O(1) extra space beyond the copies: no old->new dict (the tests measure memory).

Examples: `[1,2,3,4] -> [1,4,2,3]`, `[1,2,3,4,5] -> [1,5,2,4,3]`;
`to_pairs(copy_random_list(from_pairs([(7, None), (13, 0), (11, 4), (10, 2), (1, 0)])))` gives back the same pairs.

## Interview tips and variants
- In an interview, the hash-map copy is a perfectly good first answer: say its cost, write it, then
  offer the weaving version if asked for O(1) space. For reorder, offer the array-of-nodes version as
  the baseline and move to middle/reverse/merge.
- Name the sub-steps as functions (`middle`, `reverse`, `merge_alternating`): easier to write, easier
  to test, and it shows structure.
- Variants: palindrome linked list (middle + reverse + compare, then restore); clone a graph (the
  hash-map idea generalises; weaving doesn't, because a graph has no single "next"); deep-copy a tree
  with parent pointers; odd-even list (two dummy heads, then join).

## How this connects
Reorder uses 45 (middle), 46 (reversal) and 47 (splicing with saved `next`s) together. The old->new map
in copy is the same "visited/clone map" used in graph cloning and BFS (10). Next module: stacks, where
the "remember what you can't see yet" problem is solved with a stack instead of pointers.
