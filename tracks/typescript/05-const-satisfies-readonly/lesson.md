# `as const`, `satisfies` and readonly

TypeScript **widens** literals when it infers: `["admin", "editor"]` becomes `string[]`, because arrays
can be pushed to. Usually that's what you want. For fixed configuration it throws information away.

**`as const`** says "this value will never change": arrays become readonly tuples and strings stay literal.

```ts
const ROLES = ["admin", "editor"] as const   // readonly ["admin", "editor"]
type Role = (typeof ROLES)[number]          // "admin" | "editor"
```

One list of values, and the type is derived from it (04's idea again), so they can't drift apart.

**Annotation vs `satisfies`.** An annotation *replaces* the inferred type:

```ts
const routes: Record<string, string | ((id: string) => string)> = { user: (id) => `/u/${id}` }
routes.user("1")  // error: might be a string
routes.typo       // compiles: any string key is allowed
```

`satisfies` *checks* the value against a type but keeps the precise inferred one. You get the error if the
object is wrong, and `routes.user` stays a function and `routes.typo` stays an error.

**`readonly`** marks a property as not reassignable; `readonly T[]` (or `ReadonlyArray<T>`) removes `push`,
`splice` and friends. It's compile-time only (nothing is frozen at runtime), so it's a promise the
compiler checks for you: "this function won't mutate what you give it". Write updates as new values
(`[...items, item]`, `{ ...obj, field }`).

Python comparison: `as const` is like `Final` + `Literal`, `readonly` like `frozen=True` dataclasses and
`tuple` vs `list`, and `Sequence[T]` in a parameter is the Python spelling of `readonly T[]`.

## Your task

In `exercise.ts`:

1. Make `ROLES` a readonly tuple and derive `Role` from it (`"admin" | "editor" | "viewer"`).
   `isRole(value: string): value is Role` is a type guard (a function whose `true` narrows its argument).
2. Make `ROUTES` keep its exact keys and per-key types, while still checked against `Record<string, Route>`.
3. Make `Cart` and `Item` deeply read-only. `addItem(cart, item)` returns a new cart: if the sku is already
   there, add to its `qty`; otherwise append. Never mutate (the test passes a frozen cart).

## How this connects

Uses derived types (TS 04) and type predicates (you'll lean on them heavily in TS 06). Python equivalents:
python/01-dataclasses (`frozen=True`) and python/04-pure-functions (return new values, don't mutate).
