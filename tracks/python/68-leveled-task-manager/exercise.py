class TaskManager:
    """A task tracker. Every method takes the current `timestamp` first (never decreasing).

    Wherever tasks are listed, the order is priority descending, then creation order
    (task2 before task10).
    """

    def __init__(self) -> None:
        raise NotImplementedError

    # ---- level 1 ----

    def add_task(self, timestamp: int, name: str, priority: int) -> str:
        """Create a task and return its id: "task1", "task2", ... (never reused)."""
        raise NotImplementedError

    def get_task(self, timestamp: int, task_id: str) -> str | None:
        """Returns "name(priority)", or None if the task doesn't exist."""
        raise NotImplementedError

    def update_task(self, timestamp: int, task_id: str, name: str, priority: int) -> bool:
        """Replace name and priority. False if the task doesn't exist."""
        raise NotImplementedError

    def delete_task(self, timestamp: int, task_id: str) -> bool:
        """Delete the task. False if it doesn't exist."""
        raise NotImplementedError

    # ---- level 2 ----

    def search(self, timestamp: int, name_filter: str, max_results: int) -> list[str]:
        """Ids of tasks whose name contains `name_filter` (case-sensitive), at most `max_results`."""
        raise NotImplementedError

    def filter_by_priority(self, timestamp: int, low: int, high: int) -> list[str]:
        """Ids of tasks with low <= priority <= high."""
        raise NotImplementedError

    # ---- level 3 ----

    def add_user(self, timestamp: int, user_id: str, quota: int) -> bool:
        """Add a user who may hold at most `quota` active (assigned, not completed) tasks. False if exists."""
        raise NotImplementedError

    def assign_task(self, timestamp: int, task_id: str, user_id: str) -> bool:
        """Assign an unassigned, uncompleted task. False if unknown task/user, taken, or user at quota."""
        raise NotImplementedError

    def complete_task(self, timestamp: int, task_id: str, user_id: str) -> bool:
        """Complete a task assigned to `user_id`. Completed tasks leave search/filter results."""
        raise NotImplementedError

    def get_user_tasks(self, timestamp: int, user_id: str) -> list[str]:
        """Ids of the user's active (not completed) tasks. [] for unknown users."""
        raise NotImplementedError

    # ---- level 4 ----

    def add_dependency(self, timestamp: int, task_id: str, prerequisite_id: str) -> bool:
        """`task_id` can't be completed until `prerequisite_id` is.

        False if either is unknown, they're equal, the edge exists, `task_id` is completed,
        or it would create a cycle.
        """
        raise NotImplementedError

    def completion_order(self, timestamp: int) -> list[str]:
        """All uncompleted tasks in an order that respects dependencies.

        Whenever several tasks are ready, take the highest priority, then the earliest created.
        """
        raise NotImplementedError
