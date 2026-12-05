# Leveled interview: task manager

## The format
A progressive assessment: one spec, 4 levels, ~90 minutes, each level unlocked by passing the
previous one. Build them in order. `gym check` stops at the first failing level
(`TestLevel1` .. `TestLevel4`).

## The spec
Implement `TaskManager()`. Every method takes the current `timestamp: int` first; timestamps never
decrease (nothing in this spec depends on their value, but the signatures are fixed).

**One ordering rule everywhere tasks are listed:** priority **descending**, ties by **creation
order** (oldest first). Careful: creation order is numeric, so `task2` comes before `task10`, which
plain string sorting gets wrong.

### Level 1: CRUD (~10 min)
- `add_task(timestamp, name, priority) -> str`: returns `"task1"`, `"task2"`, ... Ids are never reused,
  even after deletes. Names need not be unique.
- `get_task(timestamp, task_id) -> str | None`: `"name(priority)"`, `None` if unknown.
- `update_task(timestamp, task_id, name, priority) -> bool`: replace both. `False` if unknown.
- `delete_task(timestamp, task_id) -> bool`: `False` if unknown.

### Level 2: search and filter (~15 min)
- `search(timestamp, name_filter, max_results) -> list[str]`: ids of tasks whose name **contains**
  `name_filter` (case-sensitive; `""` matches all), in the standard order, at most `max_results`.
- `filter_by_priority(timestamp, low, high) -> list[str]`: ids with `low <= priority <= high`, standard order.

### Level 3: users and quotas (~25 min)
- `add_user(timestamp, user_id, quota) -> bool`: `False` if the user exists. `quota` is the maximum
  number of **active** tasks (assigned and not completed) the user may hold at once.
- `assign_task(timestamp, task_id, user_id) -> bool`: `False` if the task or user is unknown, the task is
  completed or already assigned (to anyone), or the user is at quota.
- `complete_task(timestamp, task_id, user_id) -> bool`: `False` unless the task exists, is assigned to
  `user_id`, and isn't completed yet. Completing frees a quota slot.
- `get_user_tasks(timestamp, user_id) -> list[str]`: the user's active task ids, standard order. `[]` for
  unknown users.
- Completed tasks no longer appear in `search` / `filter_by_priority`, but `get_task` still returns
  them. Deleting an assigned task frees the slot too.

### Level 4: dependencies (~30 min)
- `add_dependency(timestamp, task_id, prerequisite_id) -> bool`: `task_id` can't be completed until
  `prerequisite_id` is. `False` if either is unknown, they're the same task, the dependency already
  exists, `task_id` is already completed, or the new edge would create a **cycle** (directly or through
  other tasks). Depending on an already-completed task is allowed (and already satisfied).
- `complete_task` now also returns `False` while any prerequisite is not completed. Deleting a task
  removes it from every other task's prerequisites.
- `completion_order(timestamp) -> list[str]`: every **uncompleted** task, ordered so each task comes
  after its uncompleted prerequisites. Whenever several tasks are ready, take the one first in the
  standard order (highest priority, then oldest). This is a topological sort with a priority queue.

## Design for the later levels
- Store the creation number on the task, and write the ordering key once (`(-priority, number)`).
  Every list in every level uses it.
- One private `_sorted_ids(predicate)` returns the ids of open tasks matching a predicate in the standard
  order. `search`, `filter_by_priority` and `get_user_tasks` become one-liners, and "completed tasks drop
  out" (level 3) is a change in one place.
- Count a user's active tasks from the tasks themselves (`assignee == user and not completed`) instead
  of keeping a separate counter that completion and deletion must remember to decrement.
- Adding `prerequisite_id` to `task_id` creates a cycle exactly when `prerequisite_id` already
  (transitively) depends on `task_id`: one DFS from the prerequisite.

## How this connects
- **23-task-scheduler** ordered work by priority with a FIFO tie-break; this adds dependencies.
- **18-repository**: tasks live behind an API that returns ids and strings, never the internal objects.
- DSA: topological sort (Kahn's algorithm) and cycle detection with DFS; using a min-heap as Kahn's
  "ready set" is what makes the output deterministic.
- **64-leveled-banking-system** / **67-leveled-order-book**: same lesson, different domain: pick one
  ordering key and one write path early, and later levels stay small.
