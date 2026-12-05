# Bug hunt: the leaderboard that reshuffles the roster

**Bug report #3307, "Results page numbers are wrong, roster order keeps changing"**

> Three things from the tournament admins, all on the results page:
>
> 1. After someone opens the leaderboard, the **roster** tab (which should list players in sign-up
>    order) shows them sorted by score instead. Reloading the roster data fixes it until the next
>    leaderboard view.
> 2. "Top 3 scores" for the scores 9, 100, 25, 25, 7 shows `9, 7, 25`.
> 3. The median for scores 10, 9, 80, 200 shows `140`. One admin worked it out by hand: `45`.
>
> The leaderboard itself looks right. Small test tournaments with single-digit scores never showed
> any of this.

**Repro**

```ts
const players = [
  { name: "zoe", score: 9 }, { name: "amir", score: 100 }, { name: "Bea", score: 25 },
  { name: "cy", score: 25 }, { name: "dan", score: 7 },
]
leaderboard(players)
players.map((p) => p.name)   // ["amir", "Bea", "cy", "zoe", "dan"]; expected sign-up order
topScores(players, 3)        // [9, 7, 25]; expected [100, 25, 25]
```

**Expected**

- `leaderboard` returns standings and leaves its input untouched.
- `topScores(players, n)` is the `n` highest scores, highest first.
- `medianScore` is the true numeric median (mean of the two middle values for an even count).

## Your task

Fix the bugs in `exercise.ts` without changing the public API. Two tests already pass: keep them
passing. Note the clue: "single-digit scores never showed any of this."
