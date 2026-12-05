# A builder whose type knows what's been set

A **builder** assembles a complex object step by step through a fluent API:

```ts
const req = request().method("POST").url("/orders").header("Accept", "json").body("{}").build()
```

The usual weakness: `build()` is always callable, so forgetting `.url(...)` is a runtime error, found
by whoever runs that code path first. In Python you'd raise `ValueError` in `build()` and hope a test
covers it.

TypeScript can carry the builder's progress **in its type**. Give the builder a type parameter that
lists the required fields still *missing*:

```ts
class RequestBuilder<Missing extends "url" | "method"> {
  url(u: string): RequestBuilder<Exclude<Missing, "url">> { ... }
  method(m: Method): RequestBuilder<Exclude<Missing, "method">> { ... }
  build(this: RequestBuilder<never>): HttpRequest { ... }
}
```

- `request()` returns `RequestBuilder<"url" | "method">`.
- Each setter returns a builder whose `Missing` has one fewer member (`Exclude` removes it).
- `build` declares a **`this` parameter**: it can only be called on a `RequestBuilder<never>`, i.e.
  when nothing is missing. It's not a real argument; it's erased at runtime.

One catch: TypeScript compares classes **structurally**. If `Missing` isn't used by any member, then
`RequestBuilder<"url">` and `RequestBuilder<never>` have the same shape and are interchangeable, so
the `this` check passes anyway. Make the type parameter part of the shape with a type-only field:

```ts
declare private readonly missing: Missing   // exists only for the checker; erased at runtime
```

Make the builder **immutable**: each call returns a new builder, so a half-built "base" can be shared
and branched safely. Keep the real state in a private field (`#state`).

This is the **typestate** pattern: the type tracks which operations are currently legal, without any
runtime state machine.

## Your task

In `exercise.ts`:

- `type Method = "GET" | "POST" | "PUT" | "DELETE"`
- `type HttpRequest = { url: string; method: Method; headers: Record<string, string>; body?: string }`
- `class RequestBuilder<Missing extends "url" | "method">` with
  `url(u)`, `method(m)`, `header(name, value)` (later values for the same name win),
  `body(text)`, and `build(): HttpRequest`. Every method returns a **new** builder.
  `build()` must only compile once both `url` and `method` have been set, in either order.
  A request with no `.body(...)` has no `body` key at all.
- `function request(): RequestBuilder<"url" | "method">`

## How this connects

- **Generics** and utility types (`Exclude`) from the foundations module.
- **TS 12 (state machine)** encoded states as separate types; here the state is a type parameter.
- **Branded types**: the private phantom field is the same trick (data that exists only for the
  compiler) applied to a class.
- Python's closest relative is `typing.Self`-returning builders; they can't express "build only
  after url and method".
