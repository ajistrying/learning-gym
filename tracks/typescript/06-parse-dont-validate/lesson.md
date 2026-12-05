# Parse, don't validate

Data from outside (JSON, HTTP bodies, files, env vars) has no type you can trust. `JSON.parse` returns
`any`, which is a lie: it switches the checker off. Treat it as `unknown` and turn it into a real type
**once, at the boundary**.

Two styles:

- **validate**: `isValidUser(x): boolean`, then carry on with the same untyped value. Every later function
  has to wonder whether someone checked, and checks again "just in case".
- **parse**: `parseUser(x: unknown): User`. Either you get a `User` back, or it throws. The type *is* the
  proof that the check happened, so code past the boundary never re-checks.

TypeScript gives you two tools to write parsers without casts:

```ts
// type predicate: true means "value is a Record" in the caller's if-branch
function isRecord(value: unknown): value is Record<string, unknown> { ... }

// assertion function: if it returns at all, value is a string from here on
function assertString(value: unknown, field: string): asserts value is string { ... }
```

Both are trusted by the compiler; it doesn't check that the body matches the claim. Keep them tiny and
obviously correct, and build everything else from them.

Python comparison: it's the difference between `assert isinstance(...)` sprinkled everywhere and a
pydantic model at the edge. `x is T` is Python's `TypeGuard`/`TypeIs`.

## Your task

In `exercise.ts` (`User` and `ParseError` are given):

1. `isRecord(value)`: `true` for non-null, non-array objects.
2. `assertString(value, field)`: throws ``new ParseError(`${field}: expected string`)`` if not a string.
3. `parseUser(input: unknown): User`. Every error is a `ParseError` whose message starts with the field
   name and a colon:
   - not a plain object: `"user: ..."`
   - `id`: a positive integer, else `"id: ..."`
   - `name`: a non-empty string after trimming; store it trimmed. Else `"name: ..."`
   - `tags`: an array of strings, else `"tags: ..."`, or `"tags[1]: ..."` naming the bad element
   - `nickname`: optional; if present it must be a string
   - unknown fields are dropped from the result
4. `parseUsers(json: string): User[]`: invalid JSON or a non-array throws `ParseError`.

No `any` and no `as` casts.

## How this connects

TS 01 narrowed `unknown` inline; this packages narrowing into reusable guards. TS 07 shows how to return
errors instead of throwing them, and TS 08 uses parsers as the only way to create a branded value.
Python equivalent: the boundary validation in python/06-exceptions.
