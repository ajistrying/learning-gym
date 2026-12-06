# Merkle tree for replica anti-entropy

**The problem in a real system.** Dynamo, Cassandra and Riak replicate each key range to several nodes
(the preference list from exercise 82). Replicas drift: a node is down during writes, a hinted handoff
is lost, a disk silently corrupts a block. **Anti-entropy repair** finds and fixes the differences in
the background. Comparing row by row means shipping the whole dataset across the network to find a
handful of stale rows. You want the cost to scale with *how much differs*, not with how much data
there is.

**How it works.** Split the key space into `n` ranges (Cassandra: token ranges; here `range_of` slices
the 64-bit hash space into `n` equal parts). Hash each range's contents into a leaf. Each internal node
is the hash of its two children. The root summarizes everything.

```
                    root = h(h12 + h34)
                  /                    \
         h12 = h(h1 + h2)          h34 = h(h3 + h4)
          /         \               /          \
   h1 = h(range0) h2 = h(range1) h3 = ...    h4 = ...
```

Two replicas build trees over the same ranges and compare **top-down**:
- Roots equal: replicas agree. One comparison, done. (The common case.)
- Roots differ: compare both children. Recurse only into children that differ; equal subtrees are
  pruned entirely.
- A differing leaf names a range to repair: stream just that range's rows and reconcile them
  (last-write-wins timestamps in Cassandra, vector clocks in Dynamo).

**Cost.** `d` differing ranges among `n`: each costs at most one root-to-leaf path with 2 comparisons per
level, so at most `1 + 2·d·log2(n)` comparisons, and exactly 1 when nothing differs.

**Storing it.** A complete binary tree over a power-of-two number of leaves fits in a flat list, like
the binary heap (07): root at index 1, children of `i` at `2i` and `2i+1`, parent at `i // 2`, leaf `r`
at `n + r`. No node objects needed.

**Leaf hashing pitfalls.** The hash must depend only on the range's contents: hash the items **sorted by
key**, or two replicas with the same data inserted in a different order disagree forever. The encoding
must keep the pairs apart: naively concatenating `"ab" + "c"` and `"a" + "bc"` gives the same bytes.

**Tunables.**

| | more ranges (bigger tree) | fewer ranges |
|---|---|---|
| tree memory and build | more hashes | fewer |
| one changed row streams | a small range | a big range (over-streaming) |
| comparisons per difference | `2·log2(n)`, grows slowly | fewer |

Cassandra builds trees of up to 2^15 leaves per range during a "validation compaction", which reads all
the data: repair is expensive, so it is scheduled, and incremental repair only covers data written since
the last repair.

| operation | cost |
|---|---|
| build | O(N) hashing of all rows + O(n) internal nodes |
| `set` / `delete` | rehash one leaf (its range's rows) + O(log n) path |
| `diff` | O(1) if equal; O(d·log n) comparisons for `d` differing ranges |

## What an interviewer would probe
1. Why a tree instead of one hash, or a list of range hashes? (Answered in the follow-up.)
2. What happens to the tree on every write? (A path goes stale: rebuild per repair, or update
   incrementally, which is what `set` does.)
3. Two replicas own slightly different ranges after a node joins. Can they still compare trees? (Only
   over a range both own, with the same layout; Cassandra repairs range by range.)
4. A differing leaf is found. How do you decide which replica is right? (Timestamps, vector clocks,
   or ship both versions to the client as siblings.)
5. Where else do Merkle trees show up? (Git commits and trees, BitTorrent and IPFS piece verification,
   Certificate Transparency logs, blockchains, ZFS checksums.)

## Your task (`exercise.py`)
`h(bytes) -> 32-byte SHA-256 digest` and `range_of(key, num_ranges)` are provided.

`MerkleTree(data, num_ranges)`: `data` is a `dict[str, str]`; `num_ranges` must be a power of two
(`ValueError` otherwise, 1 allowed).
- Bucket every key into `range_of(key, num_ranges)`. Leaf hash = `h(...)` of an order-independent,
  unambiguous encoding of the range's items; internal node = `h(left + right)`.
- `root -> bytes`.
- `set(key, value)`, `delete(key)`: update in O(rows in that range + log n), rehashing one path.

`diff(a, b) -> (ranges, comparisons)`: the sorted list of range numbers whose leaves differ, and how many
node-hash comparisons you made. Comparing the roots counts as 1; each child comparison counts 1.
`ValueError` if the trees have different `num_ranges`. The tests check exact counts: identical trees
cost 1, a single difference among 1,024 ranges costs 21, all ranges differing costs `2n - 1`.

## How this connects
- **Binary heap (07)**: same array layout of a complete binary tree.
- **Hash map (06)**: hashing as a fingerprint of content rather than as an address.
- **Consistent hashing (82)**: decides which replicas own a range; Merkle trees keep those replicas
  equal. The ranges you hash are the ring's arcs.
- **Mini LSM tree (85)**: Cassandra builds the tree by reading its SSTables, and it is the data a repair
  writes back into.
- **Binary search (14)**: the top-down descent is a search that keeps both halves only when both differ.
