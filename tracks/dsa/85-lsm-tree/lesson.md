# Mini LSM tree: memtable, SSTables, tombstones, compaction

**The problem in a real system.** A metrics pipeline, a message store or a wide-column database takes
hundreds of thousands of writes per second. A B-tree updates pages in place, so every write is a random
disk I/O. Bigtable, LevelDB, RocksDB, Cassandra, HBase and ScyllaDB use a **log-structured merge tree**
instead: never update in place, always write sorted batches sequentially, and clean up later in the
background.

**How it works.**

```
 put/delete ──► memtable (sorted, in memory)          newest
                    │ full? flush
                    ▼
               SSTable 3  [b:2  d:✝  x:9]             immutable, sorted
               SSTable 2  [a:1  d:4]
               SSTable 1  [b:1  c:7  d:3]             oldest
                    │ compaction: k-way merge, newest version wins, drop ✝
                    ▼
               SSTable    [a:1  b:2  c:7  x:9]
```

1. **Write**: append to a write-ahead log on disk (for crash recovery; skipped here), then insert into
   the **memtable**, a sorted in-memory map. Real engines use a skip list or red-black tree; you use two
   parallel lists kept sorted with `bisect`, which is O(n) per insert but tiny `n`.
2. **Flush**: when the memtable reaches its limit, write it out as an **SSTable** (sorted string table):
   an immutable, sorted file. One sequential write, no matter how random the keys were.
3. **Delete**: you cannot delete from an immutable file, so write a **tombstone**, a marker meaning "k
   was deleted at this point". It shadows older values exactly like an overwrite does.
4. **Read**: check the memtable, then SSTables from **newest to oldest**, and stop at the first one that
   has the key. If that entry is a tombstone, the key does not exist. Never keep looking: older tables
   hold stale values.
5. **Compaction**: SSTables pile up and reads slow down, so merge them in the background. All runs are
   already sorted, so this is a **k-way merge** (`heapq.merge`): for each key keep the newest version and
   drop the shadowed ones. Tombstones can be dropped only when the merge includes the oldest data (the
   bottom level), otherwise an older value would come back to life.

**The three amplifications (the vocabulary interviewers use).**

| | LSM tree | B-tree |
|---|---|---|
| write amplification | data rewritten by each compaction (10-30x leveled) | whole page rewritten per update |
| read amplification | memtable + several SSTables per lookup (Bloom filters cut it) | one root-to-leaf path |
| space amplification | stale versions and tombstones until compacted | page fill factor, fragmentation |

Tuning knobs: memtable size (memory vs flush frequency), **size-tiered** compaction (merge similar-size
files: cheap writes, more space and read cost; Cassandra's default) vs **leveled** (each level 10x the
previous, non-overlapping files: better reads and space, more write amplification; LevelDB, RocksDB).

**Complexity here** (`n` keys, `r` SSTables, memtable limit `M`): `put` O(M) (list insert), `get`
O(log M + r log n), `flush` O(M), `compact` and `items` O(N log r) for N entries across runs.

## What an interviewer would probe
1. Why are LSM writes fast, and what do you pay for it later? (Sequential batched writes; compaction.)
2. A `get` for a key that does not exist touches every SSTable. How do real engines avoid that?
   (A Bloom filter per SSTable, exercise 83, plus each file's min/max key and a sparse index.)
3. When is it safe to drop a tombstone? (Predict question; plus Cassandra's `gc_grace_seconds` so a
   replica that missed the delete cannot resurrect the row via repair.)
4. Size-tiered vs leveled compaction: which for write-heavy, which for read-heavy?
5. LSM tree vs B-tree for your workload. (Answered in the follow-up.)

## Your task (`exercise.py`)
`TOMBSTONE` and `MISSING` are provided sentinels.

`SSTable(items)`: `items` is an iterable of `(key, value)` pairs already sorted by key with unique keys;
values may be `TOMBSTONE`. Immutable.
- `get(key)`: the stored value (possibly `TOMBSTONE`), or `MISSING` if the key is not in this table.
  O(log n) with `bisect`.
- `iter(table)` yields `(key, value)` in key order; `len(table)`.

`LSMTree(memtable_limit=4)` (`ValueError` if < 1), with `self.sstables`, a list of `SSTable`, **oldest
first**:
- `put(key, value)`, `delete(key)`: write into the sorted memtable (a delete writes `TOMBSTONE`). An
  overwrite of a key already in the memtable replaces it in place. When the memtable holds
  `memtable_limit` entries, flush.
- `get(key, default=None)`: memtable, then SSTables newest first, stopping at the first hit; a
  tombstone hit returns `default`.
- `flush()`: memtable becomes a new SSTable appended to `sstables`; does nothing if the memtable is empty.
- `compact()`: merge all SSTables into one with `heapq.merge`, keeping the newest version of each key and
  dropping tombstones. The result is `[one SSTable]`, or `[]` if nothing is live. Leave the memtable alone.
- `items() -> list[(key, value)]`: every live pair across memtable and SSTables, sorted by key.

`sorted(` and `.sort(` are banned: the memtable stays sorted by construction and runs combine by merging.

## How this connects
- **Merge k sorted (33)**: compaction and `items` are exactly that algorithm, with a tie-break on age.
- **Binary search (14)**: SSTable lookup, and the memtable insert position.
- **Bloom filter (83)**: the missing piece for fast negative lookups, one filter per SSTable.
- **Hash map (06)**: a hash index (Bitcask) also writes a log, but keeps keys in an unordered in-memory
  map: fast point reads, no range scans, all keys must fit in RAM. Sorted runs are what buy range scans.
- **LRU cache (12)**: engines cache hot SSTable blocks in an LRU block cache to hide read amplification.
- **Merkle trees (86)**: Cassandra builds them over its SSTable data to repair replicas.
