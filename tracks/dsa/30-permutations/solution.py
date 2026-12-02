def permutations(items: list) -> list[list]:
    out, path, used = [], [], [False] * len(items)

    def backtrack() -> None:
        if len(path) == len(items):
            out.append(path[:])
            return
        for i, x in enumerate(items):
            if used[i]:
                continue
            used[i] = True
            path.append(x)
            backtrack()
            path.pop()
            used[i] = False

    backtrack()
    return out


def unique_permutations(items: list) -> list[list]:
    items = sorted(items)
    out, path, used = [], [], [False] * len(items)

    def backtrack() -> None:
        if len(path) == len(items):
            out.append(path[:])
            return
        for i, x in enumerate(items):
            if used[i] or (i > 0 and items[i] == items[i - 1] and not used[i - 1]):
                continue
            used[i] = True
            path.append(x)
            backtrack()
            path.pop()
            used[i] = False

    backtrack()
    return out
