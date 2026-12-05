# Result instead of throwing

`throw` is invisible in a TypeScript signature. `function parseAge(s: string): number` might throw, and
the compiler won't remind any caller to handle it. Even when they do, `catch (e)` gives them `unknown`.

For **expected** failures (bad user input, "not found", a business rule saying no), return the failure as
a value instead. A `Result` is a two-member discriminated union (02):

```ts
type Result<T, E> = { ok: true; value: T } | { ok: false; error: E }
```

Now the failure is in the signature, the caller *must* check `ok` before touching `value`, and `E` can be
a precise union like `"negative" | "too-old"` that a `switch` can handle exhaustively.

Two helpers stop the `if (!r.ok) return r` boilerplate from spreading:

- `map(r, f)`: if `r` succeeded, apply `f` to the value; otherwise pass the error through.
- `andThen(r, f)`: like `map`, but `f` can fail too (returns a `Result`). The error types union up.

A chain of `andThen` steps runs until the first failure and skips the rest (the "railway" in the links).

Keep `throw` for bugs and broken invariants, where crashing is right. Python comparison: Python leans on
exceptions for everything (python/06-exceptions); a `Result` is what you'd get with
`int | AgeError` return types plus `match`, made ergonomic.

## Your task

In `exercise.ts` (the `Result` type is given):

1. `ok(value)` and `err(error)` constructors.
2. `map(result, f)` and `andThen(result, f)` as described. A failure is passed through without calling `f`.
3. `parseAge(input: string): Result<number, AgeError>`. Trim, then: not a whole number (`"abc"`, `"4.5"`,
   `""`) is `"not-a-number"`; below 0 is `"negative"`; above 150 is `"too-old"`.
4. `signup(form)`: trim the name (empty is `"empty-name"`, checked first), parse the age, and return
   `{ name, age, adult: age >= 18 }`. Build it with `map`/`andThen`, no `throw`, no try/catch.

## How this connects

The `Result` type is TS 02's discriminated union; `map`/`andThen` use TS 03 generics. TS 06 parsed by
throwing a `ParseError`; try rewriting `parseUser` to return `Result<User, string>` afterwards. Python
equivalent: python/06-exceptions (the throwing side of the same trade-off).
