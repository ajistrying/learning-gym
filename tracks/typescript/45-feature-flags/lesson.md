# Leveled problem: feature-flag service

Feature flags let a team ship code dark and turn it on for some users: staff first, then Brazil,
then 10% of everyone, then all. Implement `FlagService` in `exercise.ts` over four levels, keeping
the tests for earlier levels green as you go.

Every mutating method takes `timestamp` first; timestamps never decrease between calls (equal is
allowed). Methods return `false` instead of throwing when they can't do what's asked, and a refused
call changes nothing.

## Level 1: on/off flags (~15 min)

- `createFlag(timestamp, name, enabled)`: `false` if a flag with that name currently exists.
- `setEnabled(timestamp, name, enabled)`: the global kill switch. `false` for unknown flags.
- `deleteFlag(timestamp, name)`: `false` for unknown flags. A deleted name can be created again.
- `isEnabled(timestamp, name, userId, attributes)`: the flag's state; unknown or deleted flags are
  `false`. `attributes` is a plain object like `{ country: "BR", plan: "pro" }`.

## Level 2: targeting (~20 min)

- `addRule(timestamp, name, attribute, values, result)` appends a rule: a user matches when
  `attributes[attribute]` exists and is one of `values`. A missing attribute never matches.
- `clearRules(timestamp, name)` removes all rules (not overrides).
- `setOverride(timestamp, name, userId, value)` pins the result for one user, replacing any earlier
  override for that user.
- **Evaluation order** for `isEnabled`, first decisive step wins:
  1. flag unknown, deleted or disabled: `false` (the kill switch beats everything, overrides too)
  2. an override for this user: its value
  3. the **first** rule (in the order added) that matches: its `result`
  4. otherwise: `true` (level 3 changes this step)

## Level 3: percentage rollouts (~15 min)

- `setRollout(timestamp, name, percent)`: an integer 0-100, else `false`. New flags start at 100.
- Step 4 becomes: `bucket(name, userId) < percent`. `bucket` is given in the stub (32-bit FNV-1a of
  `"name:userId"`, mod 100), so a user's answer is **deterministic** and **sticky**: raising the
  percentage only ever adds users. Never use `Math.random()` here; the same user must get the same
  answer on every server and every request.
- Overrides and matching rules are not subject to the rollout.

## Level 4: audit history and rollback (~25 min)

- `history(name)`: every **successful** change to that flag, oldest first, as `"timestamp:action"`.
  Actions: `create`, `enable`, `disable`, `delete`, `add-rule`, `clear-rules`, `override`,
  `rollout`, `rollback`. History survives deletion and re-creation. `[]` for a never-seen name.
- `rollback(timestamp, name, toTimestamp)`: find the **last** change with timestamp `<= toTimestamp`
  and restore the flag's entire configuration (enabled, rules, overrides, rollout) to what it was
  right after that change. If that change was a `delete`, the flag becomes deleted. Records a
  `rollback` entry and returns `true`. Returns `false` (recording nothing) if the flag has no change
  at or before `toTimestamp`, including never-seen names. Rollbacks are ordinary changes, so you can
  roll back to (or past) a rollback.

## Design for later levels

The level 4 requirement is a hint for level 1: if every change produces a **new, immutable
configuration object** and you keep the list of them, the current state is just "the last version",
history is a `map` over the list, and rollback is "append a copy of an old version". No undo logic,
no reverse operations.

```ts
type Config = { enabled: boolean; rules: readonly Rule[]; overrides: ReadonlyMap<string, boolean>; rollout: number }
type Version = { timestamp: number; action: string; config: Config | null } // null = deleted
```

Routing every mutation through one private `update(timestamp, name, action, change)` helper (where
`change: (c: Config) => Config`) keeps "unknown flag returns false" and "record a version" in one
place. If you mutate a shared config in place instead, rollback has to deep-copy and you'll fight
aliasing bugs where an old version changes under you.

## How this connects

- **TS 05 (readonly)**: `readonly` arrays and `ReadonlyMap` make "versions are never mutated" a
  compile-time rule, not a hope.
- **TS 02 (discriminated unions)** and **TS 10 (strategy)**: rules are data evaluated in order, a
  small interpreter; more rule kinds (`semver >= 2.1`, `email ends with`) become a union of rule types.
- **TS 18 (repository)** and event sourcing: storing the change log and deriving state is the same
  move as the inventory project's stock events.
- **Python leveled problems**: the in-memory database problem has the same shape; any "restore to a
  timestamp" requirement there yields to the same snapshot-list trick.
