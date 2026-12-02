# Course order (topological sort)

**Why this pattern exists.** Build systems, package managers, spreadsheet recalculation, course
prerequisites, task pipelines: things that must happen *after* other things. Model each "A must come
before B" as a directed edge `A -> B`. A valid schedule is a **topological order**: every edge points
forward. It exists exactly when the graph has **no cycle** (a DAG).

```
prereqs: (algo needs ds), (ds needs intro), (web needs intro)

intro -> ds -> algo         one valid order: intro, ds, web, algo
   \
    -> web
```

**Kahn's algorithm** (BFS flavored):
1. Count each node's **in-degree**: how many prerequisites it still waits for.
2. Put every node with in-degree 0 in a queue: they can be taken now.
3. Pop a node, append it to the order, and "complete" it: decrement the in-degree of each node it
   points to. Any that reach 0 join the queue.
4. If the order ends with fewer than all nodes, the rest are stuck on a **cycle**: no valid order.

Cycle detection comes for free; that is often the real question ("can this build ever finish?").
(A DFS-based version exists too: emit nodes in reverse post-order and detect cycles with a "currently
on the stack" marker.)

**Watch the edge direction.** The input below says `(course, needs)`; the edge goes **from** `needs`
**to** `course`. Getting it backwards produces a perfectly reversed, wrong answer.

## Your task (`exercise.py`)
`course_order(n, prereqs) -> list[int] | None`
- Courses are `0..n-1`. `prereqs` is a list of pairs `(course, needs)`: `needs` must be taken before
  `course`. Duplicate pairs may appear.
- Return any order containing every course once in which each course comes after all its prerequisites,
  or `None` if impossible (a cycle, including a course that requires itself).

Examples: `course_order(2, [(1, 0)]) -> [0, 1]`; `course_order(2, [(1, 0), (0, 1)]) -> None`;
`course_order(3, [])` -> any ordering of 0, 1, 2.
The tests include a prerequisite chain 100,000 courses long, which a recursive DFS cannot follow
(Python's recursion limit is about 1,000): use Kahn's algorithm.
