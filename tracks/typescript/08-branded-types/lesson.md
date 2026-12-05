# Branded types against primitive obsession

TypeScript is **structural**: two types with the same shape are the same type. So after
`type UserId = string` and `type OrderId = string`, both are just `string`, and swapping them compiles.
The alias documents intent but enforces nothing.

A **brand** adds a fake property that no plain string has:

```ts
type Brand<T, B extends string> = T & { readonly __brand: B }
type UserId = Brand<string, "UserId">
```

At runtime a `UserId` is a plain string (the `__brand` property never exists); at compile time a raw
`string` or an `OrderId` is not assignable to it. A `UserId` still works anywhere a `string` does.

The only way to get one is a cast, so put the casts in **one place per type**, a *smart constructor* that
checks the rule before casting:

```ts
function userId(raw: string): UserId {
  if (!/^u_\w+$/.test(raw)) throw new Error(...)
  return raw as UserId
}
```

Now "this string has been validated" is in the type (TS 06's "parse, don't validate" again), and every
function that takes a `UserId` gets that guarantee for free.

Python comparison: `UserId = NewType("UserId", str)` is the same trick: free at runtime, distinct to the
type checker. Python's kata (python/16-kata-primitive-obsession) replaced primitives with small classes;
brands get you the type safety without a wrapper object.

## Your task

In `exercise.ts`:

1. Define a `Brand<T, B>` helper and make `UserId`, `OrderId` and `Email` distinct branded strings.
2. `userId(raw)`: `"u_"` followed by at least one word character (`\w`), else throw. `orderId(raw)`: same
   with `"o_"`.
3. `parseEmail(raw): Email | undefined`: trim and lowercase; valid if it has exactly one `@` with at least
   one non-space character on each side.
4. `findOrdersFor(customer, orders)`: the orders whose `customer` matches.

`as` is allowed only inside the three constructors.

## How this connects

Builds on TS 06 (parse at the boundary) and TS 03 (generic `Brand<T, B>`). Python equivalent:
python/16-kata-primitive-obsession. The structural typing that makes brands necessary is the same thing
that makes TS 09's dependency injection so easy.
