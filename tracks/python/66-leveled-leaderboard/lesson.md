# Leveled interview: leaderboard service

## The format
A progressive assessment: one spec, 4 levels, ~90 minutes, each level unlocked by passing the
previous one. This one is built to punish the "obvious" level-1 design: read level 3 and 4 before
deciding what to store. `gym check` stops at the first failing level (`TestLevel1` .. `TestLevel4`).

## The spec
Implement `Leaderboard()`. Every method takes the current `timestamp: int` first; timestamps never
decrease between calls.

### Level 1: scores (~10 min)
- `add_score(timestamp, player, points) -> int`: add `points` (may be negative or zero) to the
  player's total, creating the player on first use. Returns the new total.
- `get_score(timestamp, player) -> int | None`: the total, `None` if the player doesn't exist. A
  player whose total is 0 still exists.
- `remove_player(timestamp, player) -> bool`: delete the player and all their points; `False` if
  unknown. A removed player who scores again starts from 0.

### Level 2: rankings with ties (~15 min)
- `top(timestamp, n) -> list[str]`: `"player(score)"` for the first `n` players. **Order:** score
  descending, ties by player name ascending. Fewer than `n` players: all of them.
- `rank(timestamp, player) -> int | None`: **competition ranking** ("1224"): 1 + the number of
  players with a strictly higher score. Tied players share a rank and the next rank is skipped.
  `None` if unknown.

### Level 3: seasons (~25 min)
- `add_season(timestamp, name, start, end) -> bool`: define a season covering points **scored at
  timestamps in `[start, end)`**. Seasons may be defined before, during or after the scoring happens.
  `False` if the name is taken, `start >= end`, or the window overlaps another season's
  (touching is fine: `[10, 20)` and `[20, 30)` don't overlap).
- `season_top(timestamp, name, n) -> list[str] | None`: like `top`, but each player's score is the
  sum of their points inside the season, and only players with at least one scoring event inside it
  are listed. Removed players are not listed. `None` for an unknown season.

### Level 4: undo and audit (~30 min)
- `undo(timestamp) -> bool`: revert the most recent **successful** `add_score` or `remove_player` that
  hasn't been undone yet (a stack: calling it repeatedly walks backwards). Undoing an add removes
  exactly those points (and the player, if it was their only event). Undoing a remove brings the
  player back with all their points and their scoring times (so seasons see them again). `False` if
  there is nothing left to undo. Failed calls and `add_season` are not undoable.
- `audit(timestamp, player) -> list[str]`: every action ever applied to this player, oldest first,
  **including** undos (the audit log is append-only; undo never erases it). Formats:
  `"<t> add <points>"`, `"<t> remove"`, `"<t> undo add <points>"`, `"<t> undo remove"`, where `<t>` is
  the timestamp of the call that did it. `[]` for a player with no history.

## Design for the later levels
- If level 1 stores only `player -> total`, level 3 forces a rewrite: a total can't tell you which
  points were scored inside a window. Store the **events** `(timestamp, points)` per player and
  derive totals from them. This is event sourcing in miniature.
- One private `_ranked(totals, n)` serves both `top` and `season_top`; the tie-break rule then lives
  in one place.
- Undo is the Command pattern: each successful action pushes what it needs to revert itself. A
  removal must keep the removed events so the undo can put them back.
- An audit log and an undo stack are different things: the stack shrinks on undo, the log only grows.

## How this connects
- **26-text-editor-undo**: the same undo stack, applied to a service instead of a text buffer.
- **14-observer** and **32-domain-events-uow**: events as the source of truth; here the scoring
  events are the data, and totals are a projection of them.
- **64-leveled-banking-system** needed balance history; this needs score history. Both are easy only
  if you kept the history from the start.
- DSA sorting: `sorted` with a key of `(-score, name)`; for a huge board you'd keep a sorted structure
  or a heap of size n instead of sorting everyone per query.
