import inspect
import io
import re
import tokenize
from collections import Counter

import exercise
from exercise import subsets, subsets_with_dups


def norm(lists):
    return sorted(tuple(x) for x in lists)


def reference(nums):
    out = []
    for mask in range(1 << len(nums)):
        out.append([nums[i] for i in range(len(nums)) if mask >> i & 1])
    return out


def code_only(src):
    """The source without comments and strings, so a mention like '# no itertools here' is fine."""
    skip = (tokenize.COMMENT, tokenize.STRING, getattr(tokenize, "FSTRING_MIDDLE", tokenize.STRING))
    return " ".join(t.string for t in tokenize.generate_tokens(io.StringIO(src).readline) if t.type not in skip)


def test_no_itertools():
    assert not re.search(r"\bitertools\b", code_only(inspect.getsource(exercise))), "build it yourself: no itertools"


def test_subsets_small():
    assert norm(subsets([])) == [()]
    assert norm(subsets([1, 2])) == norm([[], [1], [2], [1, 2]])


def test_subsets_keep_input_order_and_are_independent_copies():
    out = subsets([3, 1, 2])
    assert norm(out) == norm(reference([3, 1, 2]))
    assert len(out) == 8 and len({id(x) for x in out}) == 8, "append a copy of the path"


def test_subsets_bigger():
    nums = list(range(12))
    out = subsets(nums)
    assert len(out) == 4096 and norm(out) == norm(reference(nums))


def test_with_dups():
    got = subsets_with_dups([2, 1, 2])
    assert norm(got) == norm([[], [1], [1, 2], [1, 2, 2], [2], [2, 2]])
    assert all(s == sorted(s) for s in got)
    assert max(Counter(map(tuple, got)).values()) == 1


def test_with_dups_all_equal_and_empty():
    assert norm(subsets_with_dups([5, 5, 5])) == [(), (5,), (5, 5), (5, 5, 5)]
    assert norm(subsets_with_dups([])) == [()]


def test_with_dups_matches_reference():
    nums = [4, 1, 4, 2, 1, 4]
    expected = sorted({tuple(sorted(s)) for s in reference(nums)})
    assert norm(subsets_with_dups(nums)) == expected
