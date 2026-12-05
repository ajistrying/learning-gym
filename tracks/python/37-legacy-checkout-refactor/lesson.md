# Order pipeline, part 4: refactor the legacy checkout, then extend it

**Why this exists.** The most realistic job exercise is not "build X from scratch" but "here is
some ugly code that works, change it". `legacy.py` is the shop's real checkout: floats, one long
function, magic numbers, printing mixed with maths, and a `TODO ask finance`. Finance has now
answered: we ship to the Netherlands and France, and unknown regions must be rejected instead of
silently untaxed. You will move the old behaviour onto the pipeline from parts 1-2 **without
changing what customers see**, and only then add the new requirement.

**First principles**
- **Characterization tests first.** Before touching legacy code, pin down what it *actually* does
  (not what you think it should do) by running it on real inputs and asserting on its output.
  The tests in this exercise do that: they run `legacy.checkout` and your `price_cart` side by
  side, on numbers and on the printed receipt.
- **Refactor, then extend: two different hats.** While refactoring, behaviour must not change and
  every characterization test stays green. Adding NL/FR is a separate, deliberate behaviour change
  with its own tests.
- **Bugs you find are decisions, not accidents.** Legacy computes its total from unrounded floats,
  so a receipt can print lines that don't add up to its total (try 3 mugs at 8.50 with
  `WELCOME5`). The new code fixes that, and a test says so explicitly. A fix that is not written
  down looks exactly like a regression to the next reader.
- **Untangle by responsibility.** The legacy function does five jobs: parse the cart, price it,
  pick shipping, compute tax, print. Each becomes a small, named function; `price_cart` just
  sequences them, and `format_receipt` returns text instead of printing.
- **Turn conditionals into data.** `if coupon == "SAVE10": ... elif ...` becomes a `COUPONS` dict
  of pricing rules; `if region == "DE"` becomes a `TAX_RATES` table. Adding a region is a new
  entry, not a new branch.
- **Extend, don't edit, the engine.** The "3 or more of any item" bulk rule doesn't exist in
  `pricing.py`. Write it here as a new rule; `PricingEngine` runs it unchanged.
- **Floats at the boundary only.** The cart still arrives with float prices (it's what the old
  callers send). Convert once, via `Decimal(str(price))`, and use `Money` from then on.

**Arjan's angle:** refactor in small steps that keep the tests passing, give every magic number
a name, and separate computing from presenting. Most "messy code" exercises reward exactly this.

## Your task (`exercise.py`)
`legacy.py` (don't edit), `domain.py` and `pricing.py` (parts 1-2) are in your folder. Money is
EUR throughout. Read `legacy.checkout` carefully first: it is the spec.

1. `TAX_RATES: dict[str, Decimal]`: `DE` 0.19, `NL` 0.21, `FR` 0.20, `US` 0.
   `tax_rate(region) -> Decimal`: unknown region -> `ValueError`.
2. `bulk_any(min_qty, pct) -> PricingRule`: `pct`% off every line with at least `min_qty` units,
   each line's discount rounded to cents, as one `Discount("bulk", total)`; `None` when no line
   qualifies.
3. `COUPONS: dict[str, PricingRule]`: `"SAVE10"` (10% of the subtotal, labelled `"SAVE10"`) and
   `"WELCOME5"` (5.00 off from a 20.00 subtotal, labelled `"WELCOME5"`), built from `pricing.py`.
   `rules_for(coupon_code) -> list[PricingRule]`: `[bulk_any(3, 5)]` plus the coupon's rule when
   the code is known (unknown or `None`: just the bulk rule).
4. `shipping_for(goods: Money) -> Money`: free from 50.00, else 4.95.
5. `order_from_cart(cart) -> Order`: cart is a list of `{"sku", "price" (float), "qty"}` dicts.
6. `CheckoutSummary`: frozen dataclass `region: str`, `subtotal`, `discount`, `shipping`, `tax`
   (all `Money`), property `total` = subtotal - discount + shipping + tax.
7. `price_cart(cart, coupon_code=None, region="DE") -> CheckoutSummary`: same rules as legacy
   (discounts on the original subtotal, capped at it; shipping on the discounted goods; tax on
   discounted goods + shipping), but rejects unknown regions. It must not print.
8. `format_receipt(summary) -> str`: exactly the lines legacy prints (no trailing newline): the
   `Discount` line only when there is a discount, shown negative; tax label `Tax (DE)` padded
   like legacy's `"%-5s"`.

## How this connects
- **15-17 refactoring katas**: long function, primitive obsession, magic numbers, mixed concerns.
- **13-strategy** and **35-pricing-rules**: coupons and the new bulk rule are strategies in a
  table; the engine stays closed for modification.
- **34-order-domain**: `Money` replaces floats and fixes the rounding bug for free.
- **04-pure-functions**: `price_cart` returns data, `format_receipt` returns text; printing moves
  to the edge.
- **36-order-service**: `price_cart` is what `checkout` would call to get the amount to charge.
