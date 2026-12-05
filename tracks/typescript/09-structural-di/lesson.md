# Structural typing and dependency injection

In Python you met `Protocol` (python/10-protocols): a class satisfies it by having the right methods, no
inheritance needed. In TypeScript **every** interface works like that. `interface Clock { now(): Date }`
is satisfied by any value with a `now()` returning a `Date`: a class, an object literal, a mock. The
`implements` keyword exists, but it's only an extra check on the class; it's never required to *use*
one where a `Clock` is expected.

That makes dependency injection nearly free:

1. The service declares **narrow interfaces for what it needs** (owned by the consumer, not by the
   database or email library). `PasswordReset` only ever *looks up* accounts, so it asks for
   `findByEmail`, not a whole repository.
2. It **receives** them in its constructor instead of creating them, and keeps them private
   (`#deps`, erasable and truly private at runtime).
3. Production wires real objects in one place; tests pass fakes, often plain object literals.

```ts
const clock: Clock = { now: () => new Date("2026-01-01") }  // a complete fake
```

Time, randomness (token generation) and I/O are all dependencies. Inject them and the class becomes
deterministic: the test can fast-forward the clock instead of sleeping 15 minutes.

Note the grader's `--erasableSyntaxOnly` rules out constructor parameter properties
(`constructor(private deps: Deps)`); assign the field yourself. You could also skip the class entirely:
`function makePasswordReset(deps: Deps) { ...; return { request, redeem } }` closes over `deps` the same way.

## Your task

The interfaces are given in `exercise.ts`. Implement `PasswordReset`:

1. `constructor(deps: Deps)` stores the dependencies.
2. `request(email)`: normalise (trim, lowercase) and look the account up. Unknown email: do nothing
   (never reveal which emails exist). Known: create a token with `deps.newToken()`, remember it with
   its account id and an expiry of `clock.now() + TOKEN_TTL_MS`, and send one mail to the account's
   email with subject `"Password reset"` and body `"Your reset code: <token>"`.
3. `redeem(token)`: the account id if the token was issued, hasn't been redeemed and `now` is before
   its expiry; otherwise `undefined`. A token works at most once.

Read the fakes at the top of `exercise.test.ts`: none of them mention the interfaces they satisfy.

## How this connects

Python equivalents: python/10-protocols (structural interfaces), python/11-abc-vs-protocol and
python/12-dependency-injection (same pattern, Python spelling). TS 08 showed the downside of structural
typing (same shape means same type); here it's the upside. TS 10 injects behaviour as functions.
