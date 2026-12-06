# Segment tree: range queries with point updates

**Why this exists.** The Fenwick tree (78) answers range *sums* because sums can be subtracted:
`sum(lo, hi) = prefix(hi) - prefix(lo)`. Range **min** cannot: knowing the min of `a[0:10]` and of
`a[0:4]` tells you nothing about `a[4:10]`. A segment tree stores the answer for a set of
**canonical ranges** so that any `[lo, hi)` is the union of O(log n) of them. It works for any
**associative** operation with an identity: sum (0), min (+inf), max (-inf), gcd (0), string concat ("").

**Layout (iterative, "bottom-up").** Put the n leaves at `tree[n:2n]`; node `i` (for `i < n`) is
`combine(tree[2i], tree[2i+1])`. Build from `i = n-1` down to 1: O(n). Node 1 is the root.

```
n = 4, values 5 3 8 6, combine = min
index   1    2   3    4 5 6 7
        3    3   6    5 3 8 6      tree[2] = min(5,3), tree[3] = min(8,6), tree[1] = min(3,6)
```

**Point update `a[i] = v`:** set the leaf `i + n`, then walk to the root (`i //= 2`) recomputing each
parent. O(log n).

**Range query `[lo, hi)`:** move `lo += n`, `hi += n` and climb both edges together. If `lo` is a right
child (odd) its parent covers stuff left of the range, so take `tree[lo]` now and step `lo += 1`. If `hi`
is odd, the node `hi - 1` is inside the range on the right edge: take it. Then halve both. O(log n).

**Order matters.** Combine must be associative but need not be commutative (concatenation, matrix
product). Keep **two** accumulators: `left = combine(left, tree[lo])` grows rightwards, `right =
combine(tree[hi], right)` grows leftwards, answer `combine(left, right)`. The tests check this with
string concatenation.

A recursive version (node covers `[l, r)`, recurse into halves, `tree` of size 4n) is just as valid and
easier to extend; pick whichever you can write correctly under pressure.

**Stretch (read, not tested): lazy propagation.** "Add `d` to every element of `a[lo:hi]`" touches up to n
leaves. Instead, when a node's range lies fully inside the update, update the node's own value
(`sum += d * length`) and record a pending tag `lazy[node] += d` without visiting the children. Any
later operation that needs to descend through that node first **pushes** the tag down to its two
children. Every range update and range query stays O(log n). Interview signal: "range update *and*
range query" means lazy segment tree (or, for sums only, two Fenwick trees).

## Your task (`exercise.py`)
`SegmentTree(values, combine, identity)` where `combine(a, b)` is associative and
`combine(identity, x) == combine(x, identity) == x`.
- Store the nodes in `self._tree` (a list). Build in O(n).
- `len(st)`: number of elements.
- `update(i, value)`: `a[i] = value` (assignment, not add). O(log n).
- `query(lo, hi)`: `combine` over `a[lo:hi]` **in index order**; `identity` if `lo == hi`. O(log n).

Tests count `combine` calls (build <= 2n, query and update O(log n)) and run 40,000 updates and queries
on two trees of 100,000 elements under a time limit.

## How this connects
Same problem shape as the Fenwick tree (**78**), broader operation set; the array layout with
children at `2i, 2i+1` is the binary heap's (**07**). Range-min queries over a *static* array also come
up as "sliding window maximum" (**62**), where a monotonic deque is cheaper because the windows only
slide. The same tree-of-precomputed-aggregates idea is how databases and metrics stores answer range
rollups without scanning raw rows.
