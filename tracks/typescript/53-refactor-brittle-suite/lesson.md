# Refactor a brittle suite

A test suite has two jobs: go red when behaviour breaks, and stay green when it doesn't. A
**brittle** suite fails the second job. It breaks on every refactor, so people stop trusting red
builds, or stop refactoring.

Brittleness almost always comes from asserting on *how* the code works instead of *what* it does:

- **Internal state**: reading a field the public API doesn't promise (`cart.lines`).
- **Private steps**: spying on helper methods (`mock.method(co, "computeSubtotal")`) and asserting
  they ran, in order, with certain arguments.
- **Over-mocking queries**: replacing a collaborator that *answers questions* (a price list) with a
  `mock.fn` and asserting how many times it was asked. Whether the code asks once or caches the
  answer is its own business.
- **Exact wording**: matching an error message the spec never promised, when the error *class* is
  the contract.

The fix is to test through the public surface (inputs in, outputs and errors out) and to use a
**fake** for collaborators: a tiny working implementation (`{ priceOf: (sku) => TABLE[sku] }`)
rather than a recording mock. A mock checks the conversation between objects; a fake lets you
check the result.

Brittle suites are often *weak* as well: busy checking internals, they skip the edges where bugs
live (exact thresholds, rounding, ordering, what happens after an error).

## Your task

`exercise.ts` holds a working but brittle suite for `Checkout` (`impl.ts`). `impl_refactored.ts`
is the same class after a refactor: identical behaviour, different internals. The current suite
passes on the first and fails on the second.

Rewrite the suite so it **passes on both** implementations and **fails on each planted bug**. The
grader runs your tests against `impl.ts`, `impl_refactored.ts` and several mutants (all copied in
as `impl.ts`). Pin down the behaviour in `impl.ts`'s doc comment:

- an empty cart; receipt lines with qty, unit price and line total
- re-scanning a SKU, and the order of lines
- quantity validation, and unknown SKUs (both `RangeError`, cart unchanged)
- `remove` with qty above 1, down to 0, and for a SKU not in the cart
- the discount threshold and its rounding

At least 6 tests. Your file is type-checked against `impl.ts`, so stick to what both versions
export: `Checkout`, `PriceList`, `Receipt`.

## How this connects

- Python 79 is the same exercise with pytest and `unittest.mock`; the smells (asserting on
  `assert_called_once_with` for a query, poking at `_private` state) are identical.
- Exercise 49 (test doubles) introduced fakes vs mocks; here you see what over-mocking costs.
- A behaviour-level suite is what makes the refactoring reps (21-30) safe: it's the safety net that
  lets internals change.
