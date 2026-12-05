# Leveled problem: URL shortener with link analytics

A practice run of the "progressive" coding assessment format: one spec, four levels, each adding
requirements to the **same class**. Read all four levels first (in a real assessment you usually
can't, so it's a luxury here), then implement level 1, run the tests, and keep going. Only the
`describe("level N")` blocks up to the level you're on need to pass before you move on.

You implement `LinkShortener` in `exercise.ts`. Every method takes `timestamp: number` first.
Timestamps never go backwards between calls. Return plain values, never throw on bad input.

## Level 1: create, resolve, delete (~15 min)

- `create(timestamp, userId, url)` stores the url under a generated code and returns it. Codes are
  `"l1"`, `"l2"`, `"l3"`, ... from a counter that starts at 1 and **only moves forward**: deleted
  codes are never generated again. The same url twice gets two codes.
- `resolve(timestamp, code)` returns the url, or `null` for an unknown code.
- `delete(timestamp, userId, code)` removes the link and returns `true` only if it exists and
  `userId` owns it.

## Level 2: custom aliases (~20 min)

- `createAlias(timestamp, userId, url, alias)` stores the url under `alias` and returns `true`.
  A valid alias is 3-30 characters of lowercase `a-z`, digits and `-`. Returns `false` (and changes
  nothing) if the alias is invalid or **any** live link holds that code, generated or alias.
- Generated codes and aliases share one namespace. `create` **skips** a candidate code an alias
  already holds (the counter still advances): with alias `"l10"` taken, the 10th `create` returns
  `"l11"`.
- A deleted alias is free for anyone to take.
- `listByUser(timestamp, userId)`: that user's live codes in creation order (`[]` if none).

## Level 3: expiry (~20 min)

- `setExpiry(timestamp, userId, code, ttl)`: the owner makes a live link expire at `timestamp + ttl`.
  `false` for unknown/expired codes, non-owners, or `ttl <= 0`. Calling it again on a live link
  moves the expiry (longer or shorter).
- A link is **live** while `timestamp < expiresAt`. At exactly `expiresAt` it is expired.
- An expired link behaves like a deleted one everywhere: `resolve` gives `null`, it leaves
  `listByUser`, it can't be deleted or re-expired, and its code is free again for `createAlias`
  and for the generator. Taking the code replaces the old link (and its stats) entirely; a code
  that is taken again counts as created at that moment for ordering.

## Level 4: analytics (~20 min)

- Each successful `resolve` counts one click on that link. Resolving an expired or unknown code
  counts nothing.
- `clicks(timestamp, code)`: click count of a live link, else `null`.
- `topLinks(timestamp, k)`: up to `k` **live** links formatted `"code(clicks)"`, most clicks first,
  ties broken by code ascending (plain string comparison, `"l2" < "zed"`).
- `topUsers(timestamp, k)`: up to `k` users formatted `"user(clicks)"`, ranked by **lifetime**
  clicks on all links they ever created (deleting or expiring a link does not reduce it). Every user
  who ever created a link appears, even with 0. Ties by user id ascending.

## Design for later levels

The trap is scattering "does this code exist?" checks across five methods, then having to teach
each of them about expiry at level 3. Write **one** private `live(code, timestamp)` lookup at level 1
and route every method through it; level 3 then becomes a one-line change to that helper plus
`setExpiry`. Same idea for the namespace: one `Map<string, Link>` keyed by code, holding generated
codes and aliases alike, means level 2 collisions need no special case. And keep the counter for
generated codes separate from the map size, or deletes will hand out duplicate codes.

For ordering, `Map` iterates in insertion order. If you replace a key, delete it first so the new
link lands at the end. Sort with a comparator chain: `b.clicks - a.clicks || byText(a.code, b.code)`.

## How this connects

- **TS 02 (discriminated unions)**: a link's lifecycle (live, expired, deleted) is state; here a
  nullable `expiresAt` plus one helper is enough, but notice when a flag set grows into a union.
- **TS 07 (Result)**: the spec returns `boolean`/`null` like most assessments; in production code a
  `Result<string, "invalid-alias" | "taken">` tells the caller *why*.
- **TS 18 (repository)**: the `Map` is an in-memory repository. Behind an interface, swapping it for
  a database would not touch the ranking logic.
- **Python leveled problems**: the same four-level shape in Python; compare how `sorted(key=...)`
  with a tuple key replaces the comparator chain.
