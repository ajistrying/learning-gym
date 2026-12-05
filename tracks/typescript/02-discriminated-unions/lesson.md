# Discriminated unions and exhaustive switches

In 01 you narrowed with `typeof` and `in`. A **discriminated union** makes narrowing trivial: every
member has the same literal field (the *tag*), and checking the tag tells TypeScript which member you have.

The payoff is design, not syntax. Compare two models of a network request:

```ts
// bag of optionals: 4 statuses x data? x error? = 16 shapes, most of them nonsense
type Bad = { status: "idle" | "loading" | "success" | "error"; data?: string[]; error?: string }

// discriminated union: exactly the 4 shapes that can happen
type Good =
  | { status: "idle" }
  | { status: "success"; data: string[] }
  // ...
```

With `Good`, `{ status: "success" }` without `data` doesn't compile, and inside `case "success":` you can
read `state.data` with no `?.` or `!`. That's "make illegal states unrepresentable".

**Exhaustiveness.** In the `default:` branch of a switch over the tag, every case has been handled, so the
value's type is `never` (the empty type). Pass it to a function that only accepts `never`:

```ts
function assertNever(value: never): never { throw new Error(...) }
```

Add a fifth status later and every switch that forgot it stops compiling, pointing at the exact line.

Python comparison: this is `match` over a union of dataclasses (python/03-enums-match), except here the
checker *proves* you covered every case. mypy/pyright can do the same with `assert_never`.

## Your task

In `exercise.ts`:

1. Refactor `FetchState` into a discriminated union on `status` with four members:
   `idle`, `loading`, `success` (with `data: string[]`), `error` (with `error: string`).
   No optional fields.
2. `assertNever(value: never): never` throws an `Error` mentioning the value.
3. `describe(state: FetchState): string` with a `switch` on `status` and `assertNever` in `default`:
   - `"idle"`, `"loading"`, `"loaded 2 items"` (count of `data`), `"failed: boom"` (the error message).

The `@ts-expect-error` lines in the test file must fail to compile, so the bag-of-optionals type won't pass.

## How this connects

Builds on TS 01 (narrowing). Python equivalent: python/03-enums-match. The same "one tag, exact payload"
idea returns in TS 07 (Result is a two-member discriminated union).
