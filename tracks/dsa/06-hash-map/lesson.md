# Hash map with chaining and resize

**Why this exists.** Arrays give O(1) access when the key is a small integer index. Most keys aren't:
names, tuples, URLs. A **hash function** turns any key into an integer; `hash(key) % num_buckets`
picks an array slot. Now lookup by key is "compute a slot, look there": O(1) on average.

**Collisions are guaranteed.** Two keys can land in the same slot. With **separate chaining**, each
bucket is a small list of `(key, value)` pairs; a lookup scans only its own bucket.

```
buckets (4)
0: []
1: [("cat", 3), ("owl", 9)]   <- both hashed to 1
2: [("dog", 5)]
3: []
```

**Load factor** = `size / num_buckets` = average chain length. Keep it below a constant (0.75 here)
by **doubling** the bucket count and re-inserting every pair (their slots change because the modulus
changed). Rehashing is O(n), but like the dynamic array it happens rarely enough to be O(1) amortized.

**The rule for this exercise.** No `dict` or `set` anywhere in the implementation: buckets are a
Python list of lists. Use the built-in `hash()` for the hash function.

## Your task (`exercise.py`)
Implement `HashMap(num_buckets=8)` storing buckets in `self._buckets`:
- `put(key, value)`: insert or overwrite. After inserting a *new* key, if `size / len(buckets) > 0.75`,
  double the buckets and rehash.
- `get(key, default=None)`, `key in m`, `len(m)`.
- `remove(key)`: delete and return the value; `KeyError` if missing. (No shrinking needed.)
- `keys()`: list of all keys, any order.

Keys are compared with `==`, so two different keys with the same hash must still be kept apart.
