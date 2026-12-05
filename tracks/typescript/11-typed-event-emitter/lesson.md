# A typed event emitter

An **event emitter** lets one part of a program announce "something happened" without knowing who
cares. It's the Observer pattern you built in Python, and Node's `EventEmitter` is the famous version.

The classic API is stringly typed: `on("login", (payload) => ...)`. Misspell `"logn"` and nothing ever
fires. Change the payload shape and every listener silently reads `undefined`. Python can't do much
better without a plugin; TypeScript can, because **string literals are types** and `keyof` turns an
object type's keys into a union of literals.

Describe the events once, as a map from name to payload:

```ts
type AppEvents = {
  login: { userId: string }
  logout: { userId: string; reason: "timeout" | "manual" }
}
// keyof AppEvents      = "login" | "logout"
// AppEvents["logout"]  = { userId: string; reason: "timeout" | "manual" }
```

A generic method can then tie the *name* you pass to the *payload* the listener receives:

```ts
on<K extends keyof Events>(event: K, listener: (payload: Events[K]) => void): () => void
```

Call `bus.on("logout", (p) => ...)` and TypeScript infers `K = "logout"`, so `p` is the logout
payload. That one indexed-access type `Events[K]` is the whole trick: the compiler checks every
`emit` and every listener against the same map.

Inside the class you lose that precision: a single `Map` holds listeners for *all* events, so its
value type has to be wider (e.g. `Map<keyof Events, Set<(payload: never) => void>>`). That's fine:
the public signatures are what callers see.
Keep the unavoidable looseness private and small.

## Your task

In `exercise.ts`, make `Emitter<Events extends object>` a typed emitter:

- `on<K extends keyof Events>(event: K, listener: (payload: Events[K]) => void): () => void`:
  registers a listener and returns an **unsubscribe** function (calling it twice is harmless).
- `once(event, listener)`: same signature; the listener runs at most once.
- `emit<K extends keyof Events>(event: K, payload: Events[K]): void`: calls that event's listeners
  in the order they were registered. A listener added *during* an emit is not called by that emit.
- `listenerCount(event: keyof Events): number`.

The stub's signatures use plain `string` and `unknown`. Tighten them: the `// @ts-expect-error`
lines in the test must fail to compile.

## How this connects

- **python/14-observer** built the same pattern with a list of callables; here the compiler checks
  the subject/observer contract too.
- **Generics** and **mapped/indexed types** from the foundations module: `Events[K]` is an indexed
  access on a type parameter.
- **Discriminated unions**: an event map is the "lookup table" twin of a union of
  `{ type: "login"; ... } | { type: "logout"; ... }`. You'll use the union form for state machines next.
