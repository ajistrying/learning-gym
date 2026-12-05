# Rep: null checks everywhere to one boundary parse

The users API may return `null` (logged out), omit fields, or send `null` at any depth. The profile
card code copes by checking everything in every function: `u && u.avatar && u.avatar.url`. Each new
view repeats the checks, each one can get the fallback slightly different, and the type
(`ApiUser`, optional and nullable all the way down) forces it.

Two complementary fixes:

- **Parse at the boundary.** One function, `parseProfile(raw: unknown): Profile`, turns whatever came
  over the wire into a fully-populated `Profile`: every field present, defaults applied. Code past
  the boundary takes `Profile` and never checks again. (TS 06: parse, don't validate.)
- **Null Object.** "No user" isn't `null`; it's `GUEST`, a real `Profile` with sensible values. Views
  render it like any other profile, with no special case.

Inside `parseProfile`, defensive reads are exactly right: `typeof` checks, optional chaining,
`??`/`||` with defaults. The goal isn't to ban `?.`; it's to have the checks in **one place**
instead of every function.

## Your task

In `exercise.ts`:

- export `type Profile = { readonly name: string; readonly avatarUrl: string; readonly city: string; readonly country: string }`
  (all required) and `GUEST: Profile` = name `"Guest"`, avatar `"/img/default-avatar.png"`, empty
  city and country;
- export `parseProfile(raw: unknown): Profile`: `GUEST` for anything that isn't an object; otherwise
  fill each field, treating `null`, missing and wrongly-typed values alike as absent;
- `displayName`, `avatarUrl`, `locationLine` and `profileCard` take a `Profile` and produce the same
  output as before. Their source (checked via `fn.toString()`) must not contain `null`,
  `undefined`, `?.`, `??` or `&&`;
- **new:** with no name, show the email's **local part** (`"dee"` for `dee@example.com`), decided in
  `parseProfile`, so no view changes.

## How this connects

- **TS 06 (parse, don't validate)** and **TS 16 (eliminate any)**: `unknown` in, precise type out,
  once.
- **TS 41 (bug hunt: truthiness)**: `||` vs `??` matters when `""` or `0` are real values.
- In the Python track, the **Null Object** rep in *Refactoring reps* replaces `if x is None` checks
  with a boundary parse and a default object the same way.
