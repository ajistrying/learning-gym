# Debounce and throttle

Both wrap a function `fn` and decide **when** calls actually reach it. They're the classic answer to
"the user types 40 characters and we fire 40 search requests" or "the scroll handler runs 120 times a
second".

- **Debounce**: wait until calls *stop* for `waitMs`, then run once with the latest arguments.
  Search-as-you-type, autosave, window resize. Every call restarts the timer.
- **Throttle**: run at most once per `waitMs` window, however many calls arrive. Scroll and mousemove
  handlers, rate-limited logging. Calls inside a window only remember their arguments.

Both have two edges:

| option | debounce (default `false` / `true`) | throttle (default `true` / `true`) |
|---|---|---|
| `leading` | run immediately on the first call of a burst | run immediately when a window opens |
| `trailing` | run with the latest args once the burst goes quiet | run with the latest args when the window closes |

With both on, a single call runs **once** (leading), never twice: trailing only fires if another call
came in after the one already delivered. For throttle, a trailing call opens a new window, so even
the trailing calls stay `waitMs` apart.

**First principles.** All the state is a closure: one timer handle and the pending arguments
(`A | undefined`). `setTimeout` returns a handle you can pass to `clearTimeout`; clearing `undefined`
is a harmless no-op. A function is an object, so `Object.assign(wrapper, { cancel })` gives it a
method with a precise type.

**Testing time.** Real timers make tests slow and flaky. `node:test` ships fake timers:
`mock.timers.enable({ apis: ["setTimeout", "Date"] })` freezes the clock, and `mock.timers.tick(100)`
runs every timer due in the next 100ms, synchronously. The tests read `Date.now()` to check *when*
each call happened.

## Your task

In `exercise.ts`, with `type TimingOptions = { leading?: boolean; trailing?: boolean }` and
`type Cancelable<A extends unknown[]> = ((...args: A) => void) & { cancel(): void }`:

1. `debounce(fn, waitMs, options?)`: defaults `leading: false, trailing: true`.
2. `throttle(fn, waitMs, options?)`: defaults `leading: true, trailing: true`.
3. `cancel()` on either drops any pending call and resets it, so the next call behaves like the first.

Both return `Cancelable<A>` with `fn`'s parameter types. Ignore `this` and return values (wrappers
return `void`).

## How this connects

- **TS 03 (generics)**: `A extends unknown[]` captures `fn`'s parameter list, the same trick as
  `promisify` in TS 15.
- **python/21-rate-limiter**: throttling is rate limiting that *delays* (keeps the latest) instead of
  *rejecting*; a token bucket is the "N per window" generalisation.
- **TS 35-37**: the other async utilities interviewers ask for from scratch. All of them keep their
  state in closures or `#private` fields and are tested with injected or fake time.
