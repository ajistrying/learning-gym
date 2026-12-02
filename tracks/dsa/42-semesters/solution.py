def min_semesters(n: int, prereqs: list[tuple[int, int]]) -> int:
    after = [[] for _ in range(n)]
    indegree = [0] * n
    for course, needs in prereqs:
        after[needs].append(course)
        indegree[course] += 1
    level = [i for i in range(n) if indegree[i] == 0]
    taken = semesters = 0
    while level:
        semesters += 1
        taken += len(level)
        nxt = []
        for u in level:
            for v in after[u]:
                indegree[v] -= 1
                if indegree[v] == 0:
                    nxt.append(v)
        level = nxt
    return semesters if taken == n else -1
