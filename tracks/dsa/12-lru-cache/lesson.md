# LRU cache

**Why this exists.** Caches have limited room. When full, something must go. "Least recently used"
is a good bet: data you touched a moment ago is likely to be touched again; data nobody has looked at
for a while probably won't. Browsers, databases and CPUs all use variants of it.

**The challenge is O(1) for everything.**
- Find a key fast: a **dict** `key -> node`.
- Know the recency order and move any item to the "most recent" end fast: a **doubly linked list**.
  With `prev` and `next` pointers you can unlink a node from the middle in O(1) (a singly linked list
  can't: it would need the node before).

```
 head(sentinel) <-> [b] <-> [a] <-> [c] <-> tail(sentinel)
                 least recent       most recent
 map: {a: node_a, b: node_b, c: node_c}
```

- `get(k)`: look up the node, unlink it, re-insert it just before `tail`.
- `put(k, v)`: update and move, or create a node before `tail`; if over capacity, unlink the node
  right after `head` and delete its key from the dict (so each node also stores its key).

**Sentinels** are two dummy nodes that are always present. They remove every "is the list empty / is
this the first node" special case: every real node always has a real `prev` and `next`.

**The rule for this exercise.** Use a plain dict plus your own linked nodes. No
`collections.OrderedDict` and no `functools.lru_cache` (the tests check). Also don't rely on plain
dict insertion order with `pop` + re-insert; the point is to build the list.

## Your task (`exercise.py`)
`LRUCache(capacity)` with `capacity >= 1`:
- `get(key, default=None)`: return the value and mark it most recently used; `default` if missing
  (a miss changes nothing).
- `put(key, value)`: insert or update, mark most recently used, evict the LRU key when over capacity.
- `len(cache)`, and `keys() -> list` from least to most recently used.
