# Kata: eliminate `any`

`any` isn't a type; it's the checker switched off. A value of type `any` can be called, indexed,
assigned anywhere, and it **spreads**: `groupBy(people, ...)` returning `any` means every line that
touches the result is unchecked too. Typical origin: a JS file renamed to `.ts` with `any` added
until the errors went away. Python has the same thing in `Any` (and in untyped functions under mypy's
defaults).

Typing legacy code is a refactoring: the runtime behaviour stays, the signatures get precise.
The tools, in the order to reach for them:

1. **Generics** link inputs to outputs. `groupBy<T, K extends PropertyKey>(items: Iterable<T>, keyFn: (item: T) => K)`:
   whatever goes in determines what comes out.
2. **`keyof` / indexed access / mapped types** describe objects derived from other objects:
   `Pick<T, K>`, `{ [P in keyof T]: R }`.
3. **`unknown`** at the edges. `JSON.parse` returns `any`; assign it to `unknown` immediately and
   narrow, so bad data fails *at the boundary* instead of three calls later.
4. As a last resort, **one** `as` inside a small function whose signature is precise, with a comment
   saying why it's true. Typical case: building an object key by key (`{} as Pick<T, K>`), or
   `Object.keys`, which returns `string[]` because objects can have extra keys at runtime. A cast
   contained in a well-typed function is very different from `any` leaking out of one.

One subtlety: be honest about absence. A `groupBy` result doesn't have every key, so its type is
`Partial<Record<K, T[]>>`: callers must check `byTeam.red` before using it.

## Your task

Retype `exercise.ts` with no `any` left (comments excluded; a test checks):

- `groupBy<T, K extends PropertyKey>(items: Iterable<T>, keyFn: (item: T) => K): Partial<Record<K, T[]>>`
- `pick<T extends object, K extends keyof T>(obj: T, keys: readonly K[]): Pick<T, K>`
- `mapValues<T extends object, R>(obj: T, fn: (value: T[keyof T], key: keyof T) => R): { [K in keyof T]: R }`
- `type User = { id: number; name: string; email: string | null; tags: string[] }` (exported) and
  `parseUser(json: string): User`. Keep the defaults (`email` -> `null`, `tags` -> `[]`), but throw a
  `TypeError` when the data doesn't fit `User` (not an object, wrong field types, non-string tags).

The test file checks exact result types with an `Equal` helper: `any` doesn't equal anything, so
loose types fail to compile.

## How this connects

- **Generics**, **mapped types** and **unknown vs any** (TS 01) from the foundations module, applied
  to code you didn't write.
- **TS 06 (parse, don't validate)**: `parseUser` turns `unknown` into a `User` once, at the edge.
- **TS 14** was the same kata shape: pin behaviour with tests, then change the code until the types
  tell the truth.
