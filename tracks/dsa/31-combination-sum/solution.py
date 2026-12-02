def combination_sum(candidates: list[int], target: int) -> list[list[int]]:
    cands = sorted(candidates)
    out, path = [], []

    def backtrack(start: int, remaining: int) -> None:
        if remaining == 0:
            out.append(path[:])
            return
        for i in range(start, len(cands)):
            if cands[i] > remaining:
                break
            path.append(cands[i])
            backtrack(i, remaining - cands[i])
            path.pop()

    backtrack(0, target)
    return out


def combination_sum_once(candidates: list[int], target: int) -> list[list[int]]:
    cands = sorted(candidates)
    out, path = [], []

    def backtrack(start: int, remaining: int) -> None:
        if remaining == 0:
            out.append(path[:])
            return
        for i in range(start, len(cands)):
            if cands[i] > remaining:
                break
            if i > start and cands[i] == cands[i - 1]:
                continue
            path.append(cands[i])
            backtrack(i + 1, remaining - cands[i])
            path.pop()

    backtrack(0, target)
    return out
