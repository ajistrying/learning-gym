import heapq
from dataclasses import dataclass, field


@dataclass
class _Task:
    number: int  # creation order, the tie-break everywhere
    name: str
    priority: int
    assignee: str | None = None
    completed: bool = False
    prerequisites: set[str] = field(default_factory=set)

    def order_key(self) -> tuple[int, int]:
        return (-self.priority, self.number)


class TaskManager:
    def __init__(self) -> None:
        self._tasks: dict[str, _Task] = {}
        self._quotas: dict[str, int] = {}
        self._created = 0

    # ---- level 1 ----

    def add_task(self, timestamp: int, name: str, priority: int) -> str:
        self._created += 1
        task_id = f"task{self._created}"
        self._tasks[task_id] = _Task(self._created, name, priority)
        return task_id

    def get_task(self, timestamp: int, task_id: str) -> str | None:
        task = self._tasks.get(task_id)
        return f"{task.name}({task.priority})" if task else None

    def update_task(self, timestamp: int, task_id: str, name: str, priority: int) -> bool:
        task = self._tasks.get(task_id)
        if task is None:
            return False
        task.name, task.priority = name, priority
        return True

    def delete_task(self, timestamp: int, task_id: str) -> bool:
        if self._tasks.pop(task_id, None) is None:
            return False
        for task in self._tasks.values():
            task.prerequisites.discard(task_id)
        return True

    # ---- level 2 ----

    def search(self, timestamp: int, name_filter: str, max_results: int) -> list[str]:
        return self._sorted_ids(lambda t: name_filter in t.name)[:max_results]

    def filter_by_priority(self, timestamp: int, low: int, high: int) -> list[str]:
        return self._sorted_ids(lambda t: low <= t.priority <= high)

    # ---- level 3 ----

    def add_user(self, timestamp: int, user_id: str, quota: int) -> bool:
        if user_id in self._quotas:
            return False
        self._quotas[user_id] = quota
        return True

    def assign_task(self, timestamp: int, task_id: str, user_id: str) -> bool:
        task = self._tasks.get(task_id)
        if (task is None or task.completed or task.assignee is not None or user_id not in self._quotas
                or len(self.get_user_tasks(timestamp, user_id)) >= self._quotas[user_id]):
            return False
        task.assignee = user_id
        return True

    def complete_task(self, timestamp: int, task_id: str, user_id: str) -> bool:
        task = self._tasks.get(task_id)
        if task is None or task.completed or task.assignee != user_id:
            return False
        if any(not self._tasks[p].completed for p in task.prerequisites):
            return False
        task.completed = True
        return True

    def get_user_tasks(self, timestamp: int, user_id: str) -> list[str]:
        return self._sorted_ids(lambda t: t.assignee == user_id)

    # ---- level 4 ----

    def add_dependency(self, timestamp: int, task_id: str, prerequisite_id: str) -> bool:
        task, prerequisite = self._tasks.get(task_id), self._tasks.get(prerequisite_id)
        if (task is None or prerequisite is None or task.completed or task_id == prerequisite_id
                or prerequisite_id in task.prerequisites or self._depends_on(prerequisite_id, task_id)):
            return False
        task.prerequisites.add(prerequisite_id)
        return True

    def completion_order(self, timestamp: int) -> list[str]:
        """Kahn's algorithm; the ready set is a heap so ties follow priority, then creation order."""
        pending = {tid: t for tid, t in self._tasks.items() if not t.completed}
        waiting_on = {tid: {p for p in t.prerequisites if p in pending} for tid, t in pending.items()}
        unlocks: dict[str, list[str]] = {tid: [] for tid in pending}
        for tid, prereqs in waiting_on.items():
            for p in prereqs:
                unlocks[p].append(tid)
        ready = [(pending[tid].order_key(), tid) for tid, prereqs in waiting_on.items() if not prereqs]
        heapq.heapify(ready)
        order: list[str] = []
        while ready:
            _, tid = heapq.heappop(ready)
            order.append(tid)
            for nxt in unlocks[tid]:
                waiting_on[nxt].discard(tid)
                if not waiting_on[nxt]:
                    heapq.heappush(ready, (pending[nxt].order_key(), nxt))
        return order

    # ---- helpers ----

    def _sorted_ids(self, keep) -> list[str]:
        """Ids of open (not completed) tasks matching `keep`, by priority desc then creation order."""
        matches = [(t.order_key(), tid) for tid, t in self._tasks.items() if not t.completed and keep(t)]
        return [tid for _, tid in sorted(matches)]

    def _depends_on(self, start: str, target: str) -> bool:
        """True if `start` (transitively) requires `target`: adding target -> start would close a cycle."""
        stack, seen = [start], set()
        while stack:
            current = stack.pop()
            if current == target:
                return True
            if current not in seen:
                seen.add(current)
                stack.extend(self._tasks[current].prerequisites)
        return False
