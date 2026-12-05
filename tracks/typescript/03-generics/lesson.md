# Generics and constraints

A function typed with `unknown` is safe but useless to its caller: whatever goes in comes back as
`unknown`, so the caller has to cast. A **type parameter** keeps the link between input and output:

```ts
function first<T>(items: readonly T[]): T | undefined { return items[0] }
const n = first([1, 2]) // n: number | undefined, T inferred as number
```

`T` is a variable for a type, filled in at each call site, usually by inference. You rarely write
`first<number>(...)` yourself.

**Constraints** say what a type parameter must support. `keyof T` is the union of `T`'s keys, and
`T[K]` is the type at key `K`:

```ts
type User = { name: string; age: number }
type Keys = keyof User      // "name" | "age"
type Age = User["age"]      // number
function get<T, K extends keyof T>(obj: T, key: K): T[K] { return obj[key] }
get(user, "age")            // number
get(user, "email")          // compile error
```

Classes take type parameters too: `class Box<T> { constructor(value: T) ... }`. JS private fields
(`#items`) are erasable and truly private at runtime, unlike TS's `private` keyword.

Python comparison: `def first[T](items: Sequence[T]) -> T | None` (PEP 695) and `class Stack[T]` are the same
idea. `K extends keyof T` has no direct Python equivalent; it's what makes a typed `pluck` possible.

## Your task

Make these generic in `exercise.ts`:

1. `pluck(items, key)`: the value at `key` for each item. Calling it with a key the items don't have must
   not compile, and the result type is the type at that key (`pluck(users, "age")` is `number[]`).
2. `groupBy(items, keyOf)`: a `Map` from key to the items with that key, in first-seen order. The key
   type is whatever `keyOf` returns (`Map<"red" | "blue", User[]>` in the test).
3. `class Stack<T>` with `push(item: T): void`, `pop(): T | undefined`, `peek(): T | undefined` and a
   `size` getter. `pop`/`peek` on an empty stack return `undefined`.

Accept arrays as `readonly T[]` so callers can pass frozen arrays too.

## How this connects

Uses TS 01's narrowing (`if (group)`). Python equivalent: python/02-type-hints (TypeVar / generics).
`keyof` and `T[K]` are the raw material for mapped types in TS 04.
