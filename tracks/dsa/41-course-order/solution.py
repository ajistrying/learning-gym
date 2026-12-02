from collections import deque


def course_order(n: int, prereqs: list[tuple[int, int]]) -> list[int] | None:
    after = [[] for _ in range(n)]
    indegree = [0] * n
    for course, needs in prereqs:
        after[needs].append(course)
        indegree[course] += 1
    queue = deque(i for i in range(n) if indegree[i] == 0)
    order = []
    while queue:
        u = queue.popleft()
        order.append(u)
        for v in after[u]:
            indegree[v] -= 1
            if indegree[v] == 0:
                queue.append(v)
    return order if len(order) == n else None
