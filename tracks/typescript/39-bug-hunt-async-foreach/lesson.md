# Bug hunt: the stock cache that's always empty

**Bug report #5210, "Checkout says 'not enough stock' right after a refresh"**

> The checkout service does `await cache.refresh(skus)` and then `cache.reserve(...)`. `refresh`
> resolves with `0` and the reservation fails with `not enough mug: have 0`, yet if we wait a few
> seconds and retry, the stock is there.
>
> Two more reports that may or may not be related:
>
> - The pre-checkout check `await cache.allAvailable(["mug", "cap"])` says `true` even when the
>   warehouse has 0 caps. Customers can order sold-out items.
> - Shutdown does `await cache.close()` and then exits; the last few audit lines are missing from
>   the audit log.
>
> No errors in the logs. Type-checks fine.

**Repro** (the warehouse has `mug: 3, cap: 0, tee: 12`)

```ts
await cache.refresh(["mug", "cap", "tee"])   // resolves 0; expected 3
cache.quantity("mug")                        // undefined right after; expected 3
await cache.allAvailable(["mug", "cap"])     // true; expected false
cache.reserve("mug", 1)
await cache.close()                          // resolves before the audit sink has the lines
```

**Expected**

- `refresh` resolves only once every SKU is cached, with the cached SKU count.
- `allAvailable(skus, min)` is `true` only if every SKU has at least `min` units.
- When `close()` resolves, every pending audit line has been written.

## Your task

Find and fix the bugs in `exercise.ts` without changing the public API. Two tests already pass:
keep them passing.

Talk through the timeline: for each method, what has actually *finished* at the moment it returns?
