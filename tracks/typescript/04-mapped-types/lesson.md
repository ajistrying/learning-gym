# Mapped and utility types

Don't write the same shape twice. If `User` changes, a hand-copied `UserPatch` silently drifts. Derive
types from other types instead, and the compiler keeps them in sync.

The built-in **utility types** cover the common derivations:

| type | means |
|---|---|
| `Partial<T>` | every key optional |
| `Readonly<T>` | every key `readonly` |
| `Pick<T, "a" \| "b">` | only those keys |
| `Omit<T, "a">` | every key except those |
| `Record<K, V>` | an object with keys `K`, each holding a `V` |

They compose: `Partial<Omit<User, "id">>` is "any subset of User's fields, but never the id".

They're all built from one feature, the **mapped type**: loop over keys and compute each property.

```ts
type MyPartial<T> = { [K in keyof T]?: T[K] }
type Getters<T> = { [K in keyof T]: () => T[K] }
```

Read `[K in keyof T]` as a `for` loop at the type level, with `T[K]` (from 03) as the value at that key.

Python comparison: Python has no way to say "a dict type with the same keys as this TypedDict, but each
value is a function of that field". You'd write the second type by hand. Here it's one line.

## Your task

In `exercise.ts`, replace each `any`:

1. `type UserPatch`: any subset of `User`'s fields except `id`. `updateUser(user, patch)` returns a new
   user with the patch applied (don't mutate).
2. `type UserPreview`: only `id` and `name`, read-only. `toPreview(user)` returns exactly those two keys.
3. Your own mapped type `Validators<T>`: for every key of `T`, a function taking that field's value and
   returning an error message or `null`. Every key is required.
4. `validate(value, validators)` runs each validator and returns an object holding only the failing keys
   with their messages. Its return type should say "some keys of T, each a string" (two utilities combined).

## How this connects

Builds on TS 03 (`keyof`, `T[K]`). The `Readonly` here is a preview of TS 05. In Python,
python/01-dataclasses has `dataclasses.replace`, the closest thing to `updateUser`.
