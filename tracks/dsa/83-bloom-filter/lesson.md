# Bloom filter (and counting Bloom filter)

**The problem in a real system.** A read for a key that does not exist is expensive when "does it
exist?" means a disk seek or a network hop. Some places this bites:
- **LSM-tree databases** (LevelDB, RocksDB, Cassandra, HBase) keep one Bloom filter per SSTable file. A
  `get` skips every file whose filter says "definitely not here", so a miss costs zero disk reads
  instead of one per file.
- **CDNs and caches**: Akamai only caches an object on its *second* request (most URLs are requested
  once, the "one-hit wonders"); a Bloom filter remembers "seen once" without storing every URL.
- **Browsers and crawlers**: "is this URL on the malware list?", "have I crawled this URL already?".

You want a set that fits in memory for billions of items and answers in O(1). You can give up
exactness in one direction.

**How it works.** An array of `m` bits, all 0, and `k` hash functions that map an item to `k` slots.
- `add(x)`: set the `k` bits for `x`.
- `x in f`: true only if **all** `k` bits are set.

```
m = 16, k = 3
add("cat")  -> slots 2, 7, 11      bits: 0010000100010000
add("dog")  -> slots 4, 7, 14      bits: 0010100100010010
"owl"?      -> slots 2, 4, 14      all set -> "maybe" (false positive!)
"emu"?      -> slots 1, 7, 11      bit 1 is 0 -> "definitely not"
```

No false negatives, ever. False positives at a rate you choose up front.

**Sizing (the formulas an interviewer expects you to know exist).** For `n` items and target false
positive rate `p`:
- `m = ceil(-n · ln p / (ln 2)²)` bits, which is about **9.6 bits per item for 1%**, 14.4 for 0.1%.
  Every 10x better costs another ~4.8 bits per item, regardless of how big the items are.
- `k = round((m / n) · ln 2)`: about 7 hashes for 1%. Too few hashes: each check is weak. Too many:
  the array fills with 1s.
- Overfill it (insert far more than `n`) and the FP rate climbs toward 1. It never errs the other way.

**Double hashing.** Computing `k` independent hashes is wasteful. Kirsch and Mitzenmacher showed two
are enough: `g_i(x) = (h1(x) + i · h2(x)) mod m` for `i = 0..k-1`, with the same asymptotic FP rate.
Take one SHA-256 (or Murmur, xxHash in practice) digest and slice two 64-bit numbers out of it. Use a
deterministic hash, never Python's salted built-in `hash()`: the filter is often built in one process
and checked in another.

**Bit packing.** A `list` of bools costs 8 bytes per slot in CPython; a `bytearray` costs 1 bit per
slot: bit `i` is bit `i % 8` of byte `i // 8`. That 64x is the entire reason to use a Bloom filter.

| | cost |
|---|---|
| `add`, `in` | O(k) hashes and memory touches, independent of `n` |
| memory | `m` bits ≈ 1.44 · log2(1/p) bits per item |

**Counting Bloom filter (stretch).** Replace each bit with a small counter. `add` increments, `remove`
decrements, membership checks all counters > 0. Costs ~4x the memory (4-bit counters). Danger: removing
something that was never added (a false positive!) decrements other items' counters and can create false
negatives. Your `remove` must at least refuse when a counter is already 0.

## What an interviewer would probe
1. Which error does it make, and why is that the useful direction for a cache or an SSTable?
2. How do you size it for 100M items at 1%? (~120 MB at 9.6 bits each, k = 7.)
3. Why can't you delete? (Answered in the follow-up.)
4. The set keeps growing past `n`. What now? (Scalable Bloom filters chain new, larger filters with
   tighter `p`; or rebuild.)
5. When would you pick a hash set, a cuckoo filter, or a HyperLogLog instead? (Exact answers needed;
   deletes and lower memory at small `p`; counting distinct items rather than membership.)

## Your task (`exercise.py`)
- `optimal_params(n, p) -> (m, k)` with the formulas above (`math.ceil` for `m`, `round` for `k`, `k`
  at least 1). `ValueError` unless `n >= 1` and `0 < p < 1`.
- `BloomFilter(capacity, error_rate)`: attributes `m`, `k` from `optimal_params`, and `bits`, a
  `bytearray` of `ceil(m / 8)` bytes.
  - `_indexes(item) -> list[int]`: the `k` slots via double hashing over a `hashlib` digest.
  - `add(item)`, `item in f`.
- Stretch, `CountingBloomFilter(capacity, error_rate)`: `add`, `remove`, `in`. `remove` raises
  `KeyError` (and changes nothing) if the item is definitely absent. Its tests are skipped while it
  still raises `NotImplementedError`.

The tests insert 10,000 URLs and measure the false positive rate on 30,000 others; it must land near
the target. The built-in `hash()` is banned.

## How this connects
- **Hash map (06)**: same hashing, opposite trade. The map stores keys and is exact; the filter stores
  only bits and is approximate, for 10-100x less memory.
- **Mini LSM tree (85)**: real engines put one filter per SSTable so a `get` skips files that cannot
  hold the key. That is the main reason point reads on an LSM tree are fast.
- **Count-min sketch (84)** is the same idea for counting instead of membership: `k` hashed slots,
  answer from the least-polluted one.
- **LRU cache (12)**: "cache on second hit" puts a Bloom filter in front of the LRU so one-hit wonders
  never evict useful entries.
