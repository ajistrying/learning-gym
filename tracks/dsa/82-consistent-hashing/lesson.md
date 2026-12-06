# Consistent hashing ring with virtual nodes

**The problem in a real system.** A key-value store (Dynamo, Cassandra, Riak), a cache tier (memcached
clients, CDN edge selection) or a sharded queue has to answer "which server owns key `k`?" millions of
times a second, with no central lookup table. The obvious answer, `hash(k) % n`, breaks the moment `n`
changes: add one server to nine and about 90% of keys change owner. For a cache that is a cold-cache
stampede on the database; for a database it is moving almost all your data over the network.

**How it works.** Hash both servers and keys onto the same circle of integers (here 0 to 2^64 - 1).
A key belongs to the first server position at or after its hash, walking clockwise and wrapping past
the top back to 0.

```
            0
      C(9e18) . A(1e18)          key k1 hashes to 3e18 -> next position clockwise is B
     .               .           key k2 hashes to 1.7e19 -> past every position, wraps to A
   B(5e18) . . . . .
```

Add a server D between A and B: only the keys on the arc from A up to D move, and they all move to D.
Everyone else stays put. Remove B: only B's keys move, to the next server clockwise. Expected movement
is `1/n` of the keys, which is the whole point.

**Virtual nodes.** With one position per server, arc lengths are random and wildly uneven. Measured
with this exercise's hash, 10 servers and 20,000 keys:

| vnodes per server | busiest / mean | quietest / mean |
|---|---|---|
| 1 | 3.38 | 0.005 |
| 10 | 1.41 | 0.53 |
| 200 | 1.19 | 0.91 |

So each physical server is placed at many positions (`node#0`, `node#1`, ...). Load averages out, a
joining server takes small slices from *every* other server instead of one big slice from one
neighbour, and a heterogeneous fleet is easy: give a bigger box more vnodes.

**The data structure.** A sorted list of positions plus a dict `position -> node`. Lookup is binary
search (`bisect_left`) for the first position `>=` the key's hash, wrapping index `len` to 0.

| operation | cost (`V` = total vnodes) |
|---|---|
| `get_node` | O(log V) |
| `add_node` / `remove_node` | O(vnodes · V) with list `insort` (fine: membership changes are rare) |
| memory | O(V) |

**Replication.** Dynamo stores each key on `N` servers: walk clockwise from the key and take the first
`N` *distinct physical* servers (skipping further vnodes of a server you already have). That list is the
**preference list**. Skipping duplicates matters: two adjacent vnodes of the same box would put two
"replicas" on one machine.

**Why `stable_hash`?** Python's built-in `hash()` of a string is salted per process
(`PYTHONHASHSEED`), so two clients would disagree on placement. Every client must compute the same
ring, so use a deterministic hash (MD5 here; Cassandra uses Murmur3). It need not be cryptographic,
only well-spread.

## What an interviewer would probe
1. Why not `hash(k) % n`? How many keys move when `n` changes, for each scheme?
2. Why virtual nodes? What do they cost? (Answered in the follow-up.)
3. How do you place replicas, and how do you keep two replicas off the same rack or availability zone?
   (Walk the ring skipping nodes in an already-used rack, the same trick as skipping duplicate servers.)
4. A single key is extremely hot. Does consistent hashing help? (No: one key maps to one owner. You need
   key splitting, read replicas or a cache in front.)
5. Alternatives: rendezvous (highest-random-weight) hashing needs no ring and computes `n` hashes per
   lookup; jump consistent hash is O(1) memory but servers can only be added or removed at the end.

## Your task (`exercise.py`)
`stable_hash(key)` is provided. Implement `HashRing(nodes=(), vnodes=100)`:
- Node `name` occupies the positions `stable_hash(f"{name}#{i}")` for `i in range(vnodes)`.
- `add_node(name)`: `ValueError` if already present. `remove_node(name)`: `KeyError` if absent.
- `get_node(key) -> str`: owner of the first position `>= stable_hash(key)`, wrapping to the smallest
  position. `LookupError` on an empty ring.
- `get_nodes(key, count) -> list[str]`: the preference list, first `count` distinct physical nodes
  clockwise from the key (fewer if the ring has fewer nodes). Its first element is `get_node(key)`.
- `nodes() -> list[str]`: physical nodes, sorted.

Lookups must be O(log V): the tests do 40,000 lookups on a ring of 6,000 positions under a time limit.

## How this connects
- **Hash map (06)** is the single-machine version of the same question: `hash % buckets`, and a resize
  moves almost everything. Consistent hashing is what you do when "resize" means copying terabytes.
- **Binary search (14)**: `get_node` is "first element >= target" with wrap-around.
- **LRU cache (12)**: a distributed cache is a ring of servers each running an LRU; the ring decides the
  server, LRU decides what that server evicts.
- **Rate limiter (python/21)**: a distributed rate limiter shards its per-key counters with this ring so
  every request for the same API key hits the same counter.
- **Merkle trees (86)** repair the replicas on the preference list; their key ranges are the ring's arcs.
