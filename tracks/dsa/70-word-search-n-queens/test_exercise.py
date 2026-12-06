import copy
import inspect
import io
import random
import re
import signal
import tokenize
from contextlib import contextmanager

import exercise
from exercise import exist, solve_n_queens, total_n_queens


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


def code_only(src):
    """The source without comments and strings, so a mention in a comment is fine."""
    skip = (tokenize.COMMENT, tokenize.STRING, getattr(tokenize, "FSTRING_MIDDLE", tokenize.STRING))
    return " ".join(t.string for t in tokenize.generate_tokens(io.StringIO(src).readline) if t.type not in skip)


def grid(*rows):
    return [list(r) for r in rows]


BOARD = ("ABCE", "SFCS", "ADEE")


def test_no_itertools():
    assert not re.search(r"\bitertools\b", code_only(inspect.getsource(exercise))), "backtrack yourself"


# --- word search -------------------------------------------------------------

def test_word_search_examples():
    assert exist(grid(*BOARD), "ABCCED")
    assert exist(grid(*BOARD), "SEE")
    assert not exist(grid(*BOARD), "ABCB"), "a cell can't be used twice"


def test_word_search_board_is_restored():
    board = grid(*BOARD)
    before = copy.deepcopy(board)
    exist(board, "ABCCED")
    exist(board, "ABCB")
    exist(board, "ZZZ")
    assert board == before, "undo your marks when you backtrack"


def test_word_search_tiny_and_no_wraparound():
    assert exist([["a"]], "a")
    assert not exist([["a"]], "aa")
    assert not exist(grid("ab", "cd"), "ad"), "no diagonal moves"
    assert not exist(grid("abc"), "ca"), "no wrapping around the row"
    assert exist(grid("abc"), "cba")


def test_word_search_turns_and_revisit_after_backtrack():
    # The first path from the top-left A dead-ends; the cell must be usable again from another start.
    assert exist(grid("AAB", "ACA", "AAA"), "AAAAAAC")
    assert exist(grid("CAA", "AAA", "BCD"), "AAB")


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


def test_word_search_random_against_brute_force():
    rng = random.Random(70)
    for _ in range(300):
        rows, cols = rng.randint(1, 4), rng.randint(1, 4)
        board = [[rng.choice("ab") for _ in range(cols)] for _ in range(rows)]
        word = "".join(rng.choice("ab") for _ in range(rng.randint(1, 7)))
        assert exist(copy.deepcopy(board), word) == brute_exist(board, word), (board, word)


def test_word_search_prunes_impossible_words():
    # Every self-avoiding walk of A's matches until the last letter: millions of paths.
    board = [["A"] * 6 for _ in range(6)]
    with time_limit(1, "check letter counts first: if the board lacks a letter, answer at once"):
        assert not exist(board, "A" * 14 + "B")
        assert not exist(board, "A" * 37)


# --- n-queens ----------------------------------------------------------------

def assert_valid_board(n, b):
    assert len(b) == n and all(len(row) == n and set(row) <= {"Q", "."} for row in b)
    queens = [(r, row.index("Q")) for r, row in enumerate(b)]
    assert all(row.count("Q") == 1 for row in b)
    assert len({c for _, c in queens}) == n
    assert len({r - c for r, c in queens}) == n and len({r + c for r, c in queens}) == n


def test_n_queens_four():
    got = solve_n_queens(4)
    assert sorted(got) == sorted([[".Q..", "...Q", "Q...", "..Q."], ["..Q.", "Q...", "...Q", ".Q.."]])


def test_n_queens_small_and_impossible():
    assert solve_n_queens(1) == [["Q"]]
    assert solve_n_queens(2) == [] and solve_n_queens(3) == []
    assert total_n_queens(1) == 1 and total_n_queens(2) == 0 and total_n_queens(3) == 0


def test_n_queens_boards_are_valid_and_distinct():
    for n, expected in [(5, 10), (6, 4), (7, 40), (8, 92)]:
        boards = solve_n_queens(n)
        assert len(boards) == expected
        assert len({tuple(b) for b in boards}) == expected
        for b in boards:
            assert_valid_board(n, b)


def test_total_matches_known_counts():
    assert [total_n_queens(n) for n in range(1, 10)] == [1, 0, 0, 2, 10, 4, 40, 92, 352]


def test_total_n_queens_prunes():
    # Placing all queens first and checking at the end is n^n = 10^10 boards.
    with time_limit(3, "one queen per row; O(1) column/diagonal checks with sets; prune early"):
        assert total_n_queens(10) == 724
