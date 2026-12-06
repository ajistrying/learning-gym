# Gas station and task scheduler: greedy by counting

**Why this pattern exists.** Some greedy problems aren't about *choosing* well at each step; they're
about seeing that the answer is forced by a count. Prove a **lower bound** that no solution can beat,
then show a construction that **meets** it: that is the whole proof. Both problems here also have an
obvious slow solution (try every start; simulate every time slot) that the counting view makes O(n).

### Gas station

`n` stations on a circle. Station `i` gives `gas[i]`; driving from `i` to `i+1` costs `cost[i]`. Start
with an empty tank. Which start lets you drive the full circle (or -1)?

Brute force: simulate from every start, O(n^2). Two facts make it one pass:

1. **Counting:** if `sum(gas) < sum(cost)`, no start works (you can't create fuel). If
   `sum(gas) >= sum(cost)`, some start works (below).
2. **Skipping:** if you start at `s` and the tank first goes negative arriving after station `i`, then
   **no station between `s` and `i` can be a start either**. You arrived at each of them with a tank
   `>= 0` from `s`; starting there instead means arriving with exactly 0, which is no better, so you'd
   run dry at `i` too. So jump straight to `start = i + 1`, tank 0.

```
gas    1  2  3  4  5          diff  -2 -2 -2  3  3
cost   3  4  5  1  2
start 0: tank -2 < 0 -> start 1, tank 0
start 1: tank -2 < 0 -> start 2
start 2: tank -2 < 0 -> start 3
start 3: tank 3, then 6 -> end of array, start = 3
sum(diff) = 0 >= 0, so 3 works (it wraps around: 6 -2 -2 -2 = 0)
```

Why the last surviving `start` is right when the total is non-negative: the segments that failed before
it have negative sums; the part from `start` to the end is `>= 0` at every prefix; and the total is
`>= 0`, so the deficit of the skipped prefix is covered by what you carry around.

**A tempting wrong greedy:** "start where there is the most gas". `gas = [0, 5, 2]`, `cost = [1, 6, 0]`:
station 1 has the most gas but `5 - 6 < 0`; the answer is 2. Gas alone ignores cost.

### Task scheduler with cooldown

Tasks are letters; each takes one time slot; the same letter needs at least `n` other slots (tasks or
idles) between two runs. Minimum total slots?

Simulating slot by slot works but costs O(answer), which can be huge. The counting argument:
- Let `top` be the highest frequency and `ties` how many letters have it. The most frequent letter
  splits time into `top - 1` **frames** of length `n + 1`, plus a last frame:

```
tasks AAABBB, n = 2         top = 3, ties = 2
A B _ | A B _ | A B          (top-1) * (n+1) + ties = 2*3 + 2 = 8
```

- **Lower bound:** the A's alone need `(top-1)*(n+1) + 1` slots, and every other letter tied at `top`
  must also run after the last frame starts: `+ ties`. And you can never use fewer than `len(tasks)` slots.
- **Achievable:** fill the frames round-robin with the other letters. If they fit, idles remain and the
  formula is exact. If they overflow, stretch the frames; there are no idles left, so the answer is
  `len(tasks)`. Answer: `max(len(tasks), (top - 1) * (n + 1) + ties)`.

A simulation also works if it is greedy in the right way: at each slot run the available task with the
**most copies left**. Pick by a different rule and it breaks: alphabetical order on `ABBB`, `n = 1` runs
`A B _ B _ B` (6), but `B A B _ B` takes 5. The frequent task is the bottleneck; schedule it first.

### When greedy fails

Not every "take the biggest piece" problem is greedy. Coin change with coins `[1, 3, 4]` and amount 6:
greedy takes 4 + 1 + 1 (3 coins); the best is 3 + 3 (2 coins). No exchange or counting argument holds,
because using a big coin can force several small ones later. That's DP (exercise 38). The habit to
build: **before coding a greedy, try to break it with a 3-5 element example.** If you can't find one and
can sketch an exchange, stays-ahead or counting argument, go greedy.

**Complexity.** Gas: O(n) time, O(1) space. Scheduler: O(len(tasks)) to count, O(1) extra for a fixed
alphabet (O(k) for k distinct letters).

## Your task (`exercise.py`)
- `can_complete_circuit(gas, cost) -> int`: a start index from which you can drive the full circle, or
  `-1`. (When several starts work any valid one is accepted; LeetCode guarantees uniqueness.)
- `least_interval(tasks, n) -> int`: minimum number of time slots to run all `tasks` (a list of 1-letter
  strings) with cooldown `n >= 0`. `[] -> 0`.

Examples: `can_complete_circuit([1,2,3,4,5], [3,4,5,1,2]) -> 3`; `can_complete_circuit([2,3,4], [3,4,3]) -> -1`;
`least_interval(list("AAABBB"), 2) -> 8`; `least_interval(list("AAAAAABCDEFG"), 2) -> 16`.
Large inputs must not try every start or simulate every slot.

## Interview tips and variants
- For gas station, state both facts separately: "total decides existence; the reset rule finds it".
  Interviewers probe the second one: why can't a station inside the failed stretch work?
- For the scheduler, draw the frames. The formula is easy to forget and easy to rebuild from the picture.
- Variants: reorganise a string so no two adjacent letters match (scheduler with `n = 1`, possible iff
  `top <= (len + 1) // 2`, build with a max-heap); "rearrange with distance k" (heap + cooldown queue);
  candy distribution (two passes, greedy from each side); minimum platforms / meeting rooms (35).

## How this connects
Gas station's running tank with resets is Kadane's maximum subarray in disguise (a running sum restarted
when it goes negative), and its prefix-sum reasoning matches 21. The scheduler's "most remaining first"
simulation uses a heap (07, 32). Together with 56 (stays ahead) and 57 (exchange), you now have the three
standard ways to prove a greedy; coin change (38) is the reminder of what happens without one.
