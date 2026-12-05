# Bug hunt: the cart that can't count to zero

**Bug report #2719, "Cart misbehaves for some stores and some items"**

> A batch of tickets against the shared cart module. The code type-checks with `--strict`.
>
> 1. **Nordic store** configures `currencySymbol: ""` (they print "SEK" in the template), but
>    receipts come out as `Total: $12.00`.
> 2. **Catalog-only store** configures `maxQuantity: 0` so nothing can be added, yet customers add
>    up to 10 of anything.
> 3. **Marketing** can't add the free sticker promo (`unitPriceCents: 0`): the cart throws
>    `sticker has no price`.
> 4. **Removing items**: with `[mug, cap]` in the cart, "remove mug" returns `false` and nothing
>    happens. Worse, removing a SKU that isn't in the cart returns `true` and the *cap* disappears.

**Repro**

```ts
new Cart({ currencySymbol: "" })   // then add a $12 mug: "Total: $12.00", expected "Total: 12.00"
new Cart({ maxQuantity: 0 }).add(mug)   // succeeds; expected Error "at most 0 of mug"
new Cart().add({ sku: "sticker", name: "Free sticker", unitPriceCents: 0, quantity: 1 })   // throws

const cart = new Cart(); cart.add(mug); cart.add(cap)
cart.remove("hat")   // true, and cap is gone; expected false, cart unchanged
cart.remove("mug")   // false; expected true
```

**Expected**

- An option that is *set* is used, even if it's `""` or `0`; only a missing option gets the default.
- An item is rejected only when it has *no* price; free (0-cent) items are fine.
- `remove` removes exactly the named line and returns whether it found it.

## Your task

Fix `exercise.ts` without changing the public API. Two tests already pass: keep them passing.
