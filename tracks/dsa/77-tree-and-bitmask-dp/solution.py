from dataclasses import dataclass


@dataclass(eq=False)  # identity hashing: nodes can be dict keys or @cache arguments
class TreeNode:
    val: int
    left: "TreeNode | None" = None
    right: "TreeNode | None" = None


def rob_tree(root: TreeNode | None) -> int:
    def go(node):  # -> (best if we rob node, best if we skip node) for node's subtree
        if node is None:
            return 0, 0
        lr, ls = go(node.left)
        rr, rs = go(node.right)
        return node.val + ls + rs, max(lr, ls) + max(rr, rs)
    return max(go(root))


def min_assignment_cost(cost: list[list[int]]) -> int:
    n = len(cost)
    INF = float("inf")
    # dp[mask] = cheapest way to give the first popcount(mask) people exactly the tasks in mask
    dp = [INF] * (1 << n)
    dp[0] = 0
    for mask in range(1 << n):
        if dp[mask] == INF:
            continue
        person = mask.bit_count()
        if person == n:
            continue
        for task in range(n):
            if not mask & (1 << task):
                nxt = mask | (1 << task)
                if dp[mask] + cost[person][task] < dp[nxt]:
                    dp[nxt] = dp[mask] + cost[person][task]
    return dp[-1]
