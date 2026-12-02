# Fewest semesters (topological levels)

**Why this pattern exists.** A topological order tells you a *sequence*. Often you also want to know how
much can happen **in parallel**: how many build stages a CI pipeline needs, how many rounds of
deployments, how many semesters a degree takes if you can take any number of courses at once. That is
Kahn's algorithm processed **level by level**.

```
needs: 1<-0, 2<-0, 3<-1, 3<-2, 4<-3, 5 (no prereqs)

semester 1: 0, 5        (in-degree 0 at the start)
semester 2: 1, 2        (unlocked by finishing 0)
semester 3: 3
semester 4: 4           -> 4 semesters
```

**Level-by-level BFS.** Instead of popping one node at a time, take the *whole* current queue as one
round: everything in it is available simultaneously. Process all of them, collect the nodes that
reach in-degree 0 into the next round, count rounds. (Same trick as counting BFS layers in a grid.)

**Why it is optimal.** A course can't be taken before the semester after its last prerequisite, and
level-by-level scheduling takes every course at exactly that earliest moment. The number of rounds
equals the number of courses on the **longest prerequisite chain**: the critical path. Project managers
know this as the critical path method.

**Cycles** again show up as courses that never become available: if you finish with fewer courses
taken than exist, it is impossible.

## Your task (`exercise.py`)
`min_semesters(n, prereqs) -> int`
- Courses are `0..n-1`; `prereqs` holds pairs `(course, needs)`, as in the previous exercise.
- Any number of courses may be taken in one semester, as long as all their prerequisites were finished
  in **earlier** semesters.
- Return the minimum number of semesters to take all courses, `-1` if impossible, `0` if `n == 0`.

Examples: the graph above (`n = 6`) gives `4`; `min_semesters(3, []) == 1`;
`min_semesters(2, [(0, 1), (1, 0)]) == -1`.
