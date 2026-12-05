# Rep: mutation to immutable updates

The cart functions look pure (`addItem(cart, item): Cart`) but edit their argument in place and
return the same object. Two bugs follow:

- the UI keeps `previousCart` for undo, and it changes along with the new one, because it's the same object;
- `emptyCart()` returns one shared module-level object, so carts leak items into each other.

The refactoring: **every update returns a new value and leaves the input untouched**. The toolkit:

| mutation | immutable version |
| --- | --- |
| `cart.coupon = c` | `{ ...cart, coupon: c }` |
| `lines.push(x)` | `[...lines, x]` |
| `lines.splice(i, 1)` | `lines.filter((l) => l.sku !== sku)` |
| `line.qty += n` | `lines.map((l) => (l.sku === sku ? { ...l, qty: l.qty + n } : l))` |

Unchanged lines keep their identity (`map` returns the same object for them), so updates are cheap
and a UI can tell what changed with `===`. Then make the types say it: `readonly` fields and
`readonly Line[]`, so TypeScript rejects `push`, `splice` and assignment at compile time. (`readonly`
is compile-time only; the tests also deep-freeze inputs to catch mutation at runtime.)

## Your task

In `exercise.ts`:

- `emptyCart()` returns a fresh cart each call;
- `addItem`, `removeItem`, `applyCoupon` return a new cart and never mutate the input (the test
  freezes it, so a mutation throws); lines that didn't change are the same objects as before;
- make `Cart` and `Line` readonly: `lines: readonly Line[]` and every field `readonly`;
- **new:** `setQuantity(cart, sku, qty)` sets a line's quantity, removes it when `qty <= 0`, and
  returns an equal cart for an unknown sku.

## How this connects

- **TS 05 (as const, satisfies and readonly)** introduced `readonly`; here it guards a real API.
- **TS 42 (bug hunt: shallow copy)** is the failure mode of doing this half-way: copying the cart but
  not the line you change.
- In the Python track, the **immutable updates** rep in *Refactoring reps* uses frozen dataclasses
  and `dataclasses.replace` for the same pattern.
