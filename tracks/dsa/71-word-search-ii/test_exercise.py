import copy
import random
import signal
from contextlib import contextmanager

from exercise import find_words


@contextmanager
def time_limit(seconds, why):
    def boom(*_):
        raise TimeoutError(f"took more than {seconds}s: {why}")
    old = signal.signal(signal.SIGALRM, boom)
    signal.setitimer(signal.ITIMER_REAL, seconds)
    try:
        yield
    finally:
        signal.setitimer(signal.ITIMER_REAL, 0)
        signal.signal(signal.SIGALRM, old)


def grid(*rows):
    return [list(r) for r in rows]


def brute_exist(board, word):
    rows, cols = len(board), len(board[0])

    def go(r, c, i, used):
        if not (0 <= r < rows and 0 <= c < cols) or (r, c) in used or board[r][c] != word[i]:
            return False
        if i == len(word) - 1:
            return True
        used = used | {(r, c)}
        return any(go(r + dr, c + dc, i + 1, used) for dr, dc in ((1, 0), (-1, 0), (0, 1), (0, -1)))
    return any(go(r, c, 0, frozenset()) for r in range(rows) for c in range(cols))


BOARD = ("oaan", "etae", "ihkr", "iflv")


def test_example():
    assert sorted(find_words(grid(*BOARD), ["oath", "pea", "eat", "rain"])) == ["eat", "oath"]
    assert find_words(grid("ab", "cd"), ["abcb"]) == []


def test_each_word_once_even_if_found_twice_or_listed_twice():
    got = find_words(grid("aa", "aa"), ["aa", "aa", "aaa", "aaaaa"])
    assert sorted(got) == ["aa", "aaa"], "no duplicates; 'aaaaa' would need a cell twice"


def test_prefix_words_and_single_letters():
    got = find_words(grid("ap", "lp", "ex"), ["a", "ap", "app", "appl", "apple", "z", "x"])
    assert sorted(got) == ["a", "ap", "app", "appl", "apple", "x"]


def test_empty_inputs_and_board_restored():
    board = grid(*BOARD)
    before = copy.deepcopy(board)
    assert find_words(board, []) == []
    find_words(board, ["oath", "eat", "hklf", "zzz"])
    assert board == before, "restore every cell you mark"


def test_random_against_brute_force():
    rng = random.Random(71)
    for _ in range(120):
        rows, cols = rng.randint(1, 4), rng.randint(1, 4)
        board = [[rng.choice("abc") for _ in range(cols)] for _ in range(rows)]
        words = ["".join(rng.choice("abc") for _ in range(rng.randint(1, 6))) for _ in range(rng.randint(0, 12))]
        expected = sorted({w for w in words if brute_exist(board, w)})
        assert sorted(find_words(copy.deepcopy(board), words)) == expected, (board, words)


def test_many_words_share_one_walk():
    # Searching word by word repeats the same grid walks thousands of times.
    rng = random.Random(72)
    board = [[rng.choice("abcd") for _ in range(12)] for _ in range(12)]
    words = list({"".join(rng.choice("abcd") for _ in range(rng.randint(6, 12))) for _ in range(120_000)})
    with time_limit(1.5, "put all words in a trie and walk the grid once, following only trie edges"):
        got = find_words(copy.deepcopy(board), words)
    assert len(got) == len(set(got))
    sample = rng.sample(words, 300)
    assert {w for w in sample if w in set(got)} == {w for w in sample if brute_exist(board, w)}


def test_found_words_are_pruned_from_the_trie():
    # Without deleting exhausted trie branches, every start cell re-walks every path of a's.
    board = [["a"] * 10 for _ in range(10)]
    words = ["a" * k for k in range(1, 16)]
    with time_limit(2, "after finding a word, remove trie nodes that have nothing left below them"):
        got = find_words(board, words)
    assert sorted(got, key=len) == words
