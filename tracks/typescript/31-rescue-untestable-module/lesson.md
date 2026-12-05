# Legacy rescue: an untestable module

`exercise.ts` is a price watcher that works in production and has no tests, because it can't have
normal ones. Read it and list what it reaches for:

- `new PriceApi(API_BASE)` **inside** `checkPrices`, which calls the global `fetch`;
- `Date.now()` in four places (cache expiry, cooldown);
- `console.log` as the way alerts are "sent";
- `watches`, `priceCache`, `lastAlertAt` as **module-level singletons**, so every caller and every
  test shares them, hence the tell-tale `_resetForTests()`.

**Seams.** Michael Feathers defines a *seam* as a place where you can change behaviour without
editing the code there. A hard-coded call has no seam; a parameter does. The rescue is mechanical:

1. **Pin the behaviour first.** The characterization tests in `exercise.test.ts` already do it the
   ugly way (patching `globalThis.fetch`, `console.log`, and faking `Date`). Run them: they pass on
   the legacy code. They are your safety net while you move code.
2. **Name each dependency as a port**: a one-method interface in the module's own terms
   (`PriceSource.priceCents(id)`, not "HTTP GET"), `Clock.now()`, `Notifier.send(email, message)`.
3. **Move the logic into a factory** that receives the ports and owns its state:
   `createPriceWatcher(deps)` returns `{ addWatch, checkPrices }`. State in the closure means two
   watchers never interfere.
4. **Write adapters** for the real world, each the *only* place that touches its global:
   `httpPriceSource(baseUrl, fetchFn)`, a system clock, a console notifier. Parse the HTTP body at the
   boundary instead of trusting `body: any`.
5. **Keep the old entry points as wiring.** `addWatch`, `checkPrices`, `_resetForTests` become
   one-liners over a default watcher built from the real adapters (a *composition root*). Existing
   callers don't change, and the characterization tests keep passing.

Now the logic is tested with five-line fakes, no patching.

## Your task

The bottom of `exercise.ts` declares the target types. Make all tests pass:

- `createPriceWatcher({ prices, clock, notifier }): PriceWatcher`: same rules as today (price cached
  per product for 5 minutes, at most one alert per email+product per 24 hours, targets must be positive
  integers). The alert is `notifier.send(email, "kb-1 is now $49.99 (target $50.00)")`.
- `httpPriceSource(baseUrl, fetchFn?)`: GET `${baseUrl}/products/${encodeURIComponent(id)}`; reject
  with `price API returned <status> for <id>` when not ok, and `bad price payload for <id>` unless the
  body has an integer `priceCents`.
- The legacy functions keep their exact behaviour (the console line is
  `[price-watch] ALERT <email>: <message>`).
- Structure: `Date.now()` at most once, `console.` and `fetch(` at most once each, and no top-level
  `const x = new Map(...)` / `= []` state.

## How this connects

- **python/31-ports-and-adapters** and **python/12-dependency-injection**: the same ports, in Python
  with `Protocol`s.
- **python/37-legacy-checkout-refactor**: the same "characterize, then restructure" workflow.
- **TS 19 (inventory service)**: there the dependencies were already ports; here you discover them.
- **TS 32 / 33**: the other two rescues, at the HTTP handler and report levels.
