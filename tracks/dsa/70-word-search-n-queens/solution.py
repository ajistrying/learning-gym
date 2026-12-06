from collections import Counter


def exist(board: list[list[str]], word: str) -> bool:
    rows, cols = len(board), len(board[0]) if board else 0
    have = Counter(ch for row in board for ch in row)
    if any(have[ch] < need for ch, need in Counter(word).items()):
        return False  # some letter is missing: no search can succeed
    if have[word[0]] > have[word[-1]]:
        word = word[::-1]  # start from the rarer end: fewer starting cells

    def dfs(r, c, i):
        if board[r][c] != word[i]:
            return False
        if i == len(word) - 1:
            return True
        board[r][c] = "#"  # mark as used on this path
        found = any(
            0 <= nr < rows and 0 <= nc < cols and dfs(nr, nc, i + 1)
            for nr, nc in ((r + 1, c), (r - 1, c), (r, c + 1), (r, c - 1))
        )
        board[r][c] = word[i]  # un-choose
        return found

    return any(dfs(r, c, 0) for r in range(rows) for c in range(cols))


def solve_n_queens(n: int) -> list[list[str]]:
    out, cols_of_rows = [], []
    cols, diag, anti = set(), set(), set()

    def place(r):
        if r == n:
            out.append(["." * c + "Q" + "." * (n - c - 1) for c in cols_of_rows])
            return
        for c in range(n):
            if c in cols or r - c in diag or r + c in anti:
                continue
            cols.add(c); diag.add(r - c); anti.add(r + c); cols_of_rows.append(c)
            place(r + 1)
            cols.remove(c); diag.remove(r - c); anti.remove(r + c); cols_of_rows.pop()

    place(0)
    return out


def total_n_queens(n: int) -> int:
    def count(r, cols, diag, anti):
        if r == n:
            return 1
        total = 0
        for c in range(n):
            if c not in cols and r - c not in diag and r + c not in anti:
                total += count(r + 1, cols | {c}, diag | {r - c}, anti | {r + c})
        return total

    return count(0, frozenset(), frozenset(), frozenset())
