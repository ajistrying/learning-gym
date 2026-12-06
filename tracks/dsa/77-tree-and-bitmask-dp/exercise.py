from dataclasses import dataclass


@dataclass(eq=False)  # identity hashing: nodes can be dict keys or @cache arguments
class TreeNode:
    val: int
    left: "TreeNode | None" = None
    right: "TreeNode | None" = None


def rob_tree(root: TreeNode | None) -> int:
    raise NotImplementedError


def min_assignment_cost(cost: list[list[int]]) -> int:
    raise NotImplementedError
