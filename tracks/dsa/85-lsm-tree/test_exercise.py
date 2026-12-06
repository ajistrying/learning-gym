import inspect
import io
import random
import tokenize

import pytest

import exercise
from exercise import MISSING, TOMBSTONE, LSMTree, SSTable


def code_only(src):
    """src with comments and string literals blanked, so the ban scan ignores prose and docstrings."""
    starts = [0]
    for line in src.splitlines(keepends=True):
        starts.append(starts[-1] + len(line))
    chars = list(src)
    for t in tokenize.generate_tokens(io.StringIO(src).readline):
        if t.type in (tokenize.COMMENT, tokenize.STRING, tokenize.FSTRING_MIDDLE):
            for i in range(starts[t.start[0] - 1] + t.start[1], starts[t.end[0] - 1] + t.end[1]):
                if chars[i] != "\n":
                    chars[i] = " "
    return "".join(chars)


class Exploding:
    """Stands in for an old SSTable that a correct read must never reach."""

    def get(self, key):
        raise AssertionError("read an older SSTable after a newer one already had the key")

    def __iter__(self):
        raise AssertionError("not expected")


def test_no_sorting_shortcuts():
    src = code_only(inspect.getsource(exercise))
    assert "sorted(" not in src and ".sort(" not in src, "keep the memtable sorted with bisect; merge with heapq"


def test_sstable_lookup():
    t = SSTable([("a", 1), ("c", TOMBSTONE), ("e", 3)])
    assert (t.get("a"), t.get("c"), t.get("e")) == (1, TOMBSTONE, 3)
    assert t.get("b") is MISSING and t.get("z") is MISSING and t.get("0") is MISSING
    assert list(t) == [("a", 1), ("c", TOMBSTONE), ("e", 3)] and len(t) == 3


def test_put_get_overwrite_in_memtable():
    db = LSMTree(memtable_limit=100)
    db.put("k", 1)
    db.put("k", 2)
    assert db.get("k") == 2 and db.get("nope") is None and db.get("nope", -1) == -1
    assert db.sstables == []


def test_flush_writes_one_sorted_immutable_run():
    db = LSMTree(memtable_limit=100)
    for k in ["m", "c", "x", "a"]:
        db.put(k, k.upper())
    db.flush()
    assert len(db.sstables) == 1
    assert list(db.sstables[0]) == [("a", "A"), ("c", "C"), ("m", "M"), ("x", "X")]
    db.flush()  # empty memtable: no empty SSTable
    assert len(db.sstables) == 1
    assert db.get("m") == "M"


def test_auto_flush_at_limit_counts_distinct_keys():
    db = LSMTree(memtable_limit=3)
    db.put("a", 1)
    db.put("a", 2)  # overwrite, still one entry
    db.put("b", 1)
    assert db.sstables == []
    db.delete("c")  # a tombstone is an entry too
    assert len(db.sstables) == 1
    assert list(db.sstables[0]) == [("a", 2), ("b", 1), ("c", TOMBSTONE)]


def test_newer_runs_shadow_older_ones():
    db = LSMTree(memtable_limit=100)
    db.put("k", "v1")
    db.flush()
    db.put("k", "v2")
    db.flush()
    assert db.get("k") == "v2"
    db.put("k", "v3")
    assert db.get("k") == "v3"


def test_tombstone_hides_older_value():
    db = LSMTree(memtable_limit=100)
    db.put("k", "v1")
    db.flush()
    db.delete("k")
    assert db.get("k") is None
    db.flush()
    assert db.get("k") is None
    assert db.items() == []
    db.put("k", "back")
    assert db.get("k") == "back"


def test_reads_go_newest_first_and_stop_at_first_hit():
    db = LSMTree(memtable_limit=100)
    db.put("k", "new")
    db.delete("gone")
    db.flush()
    db.sstables.insert(0, Exploding())  # the oldest table
    assert db.get("k") == "new"
    assert db.get("gone") is None  # a tombstone is a hit too: stop there
    db.put("m", "mem")
    assert db.get("m") == "mem"  # memtable first of all


def test_items_merges_every_level():
    db = LSMTree(memtable_limit=100)
    db.put("b", 1)
    db.put("d", 1)
    db.flush()
    db.put("a", 2)
    db.put("b", 2)
    db.delete("d")
    db.flush()
    db.put("c", 3)
    db.put("a", 3)
    assert db.items() == [("a", 3), ("b", 2), ("c", 3)]


def test_compaction_merges_drops_shadowed_and_tombstones():
    db = LSMTree(memtable_limit=2)
    for i in range(20):
        db.put(f"k{i % 5}", i)
    db.delete("k3")
    db.delete("k3")
    before = db.items()
    db.flush()
    assert len(db.sstables) > 1
    db.compact()
    assert len(db.sstables) == 1
    run = list(db.sstables[0])
    assert run == before
    assert all(v is not TOMBSTONE for _, v in run)
    assert [k for k, _ in run] == ["k0", "k1", "k2", "k4"]


def test_compacting_everything_away():
    db = LSMTree(memtable_limit=1)
    db.put("a", 1)
    db.delete("a")
    db.compact()
    assert db.sstables == [] and db.get("a") is None


def test_against_dict_model():
    rng = random.Random(85)
    db, model = LSMTree(memtable_limit=5), {}
    for step in range(4000):
        k = f"key{rng.randrange(60):02d}"
        r = rng.random()
        if r < 0.55:
            db.put(k, step)
            model[k] = step
        elif r < 0.8:
            db.delete(k)
            model.pop(k, None)
        elif r < 0.98:
            assert db.get(k, "absent") == model.get(k, "absent"), (step, k)
        else:
            db.compact()
            assert len(db.sstables) <= 1
        if step % 250 == 0:
            assert db.items() == [(key, model[key]) for key in sorted(model)]
    assert db.items() == [(key, model[key]) for key in sorted(model)]


def test_rejects_bad_limit():
    with pytest.raises(ValueError):
        LSMTree(memtable_limit=0)
