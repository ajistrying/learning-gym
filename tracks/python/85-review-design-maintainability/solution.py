"""Reference review of pr.py (wholesale pricing)."""
from review import Comment

REVIEW: list[Comment] = [
    Comment(65, "blocker",
            "Breaking change to a public contract: quote() used to take `items` and return int cents; it "
            "now takes `lines` and returns Decimal dollars. Public API v1 and the mobile app call it with "
            "items= and treat the result as cents, so totals would show as $0.92 instead of $92.01, or "
            "crash on the keyword. Keep quote()'s signature and int-cents return (round once at the "
            "edge), or add a new function and deprecate the old one with a migration plan."),
    Comment(68, "major",
            "Layering: the pricing domain now opens sqlite connections and runs SQL (one query per line, "
            "an N+1), with a production path as a default argument. That makes quote() untestable without "
            "a database and ties pricing rules to storage. Load the customer and prices in the "
            "service/repository layer and pass plain values into a pure price function."),
    Comment(86, "major",
            "Duplicated logic: invoice_total re-implements discount and tax instead of reusing pricing. "
            "It already diverges: it hardcodes 15%/100 units (bypassing the strategy), and quantize() "
            "here uses the default ROUND_HALF_EVEN while quote() uses ROUND_HALF_UP, so a quote and its "
            "invoice can differ by a cent. Extract one pure `price(subtotal, tier, units)` and call it "
            "from both."),
    Comment(21, "minor",
            "Wrong abstraction for one rule: a base class, a class-level registry (global mutable state, "
            "filled at import time) and **context kwargs that nothing type-checks ('tier', 'units' are "
            "magic strings). A typo silently means 'no discount'. A plain function "
            "`wholesale_discount(subtotal, tier, units) -> Decimal` is clearer; introduce a strategy when "
            "a second, different rule actually exists."),
    Comment(55, "minor",
            "Misleading name: get_customer() INSERTs a retail customer when the id is unknown, so a typo'd "
            "id silently creates a customer and quotes at retail. A getter shouldn't write: raise (or "
            "return None) and let the caller decide. Similar: `subtotal_cents` (line 69) holds dollars."),
    Comment(98, "major",
            "One happy-path test for new money logic. Missing: 99 vs 100 units (the boundary), a retail "
            "customer, a rounding case at half a cent, an unknown customer, and a test that quote() and "
            "invoice_total() agree for the same order (it would have caught the rounding divergence)."),
]
