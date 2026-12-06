from collections import Counter


def can_complete_circuit(gas: list[int], cost: list[int]) -> int:
    if sum(gas) < sum(cost):
        return -1  # not enough fuel in total: no start can work
    start, tank = 0, 0
    for i in range(len(gas)):
        tank += gas[i] - cost[i]
        if tank < 0:  # no station in start..i can be the start either: skip past i
            start, tank = i + 1, 0
    return start


def least_interval(tasks: list[str], n: int) -> int:
    if not tasks:
        return 0
    counts = Counter(tasks).values()
    top = max(counts)
    ties = sum(1 for c in counts if c == top)
    # top-1 full frames of length n+1, plus a last frame holding the tied most-frequent tasks
    return max(len(tasks), (top - 1) * (n + 1) + ties)
