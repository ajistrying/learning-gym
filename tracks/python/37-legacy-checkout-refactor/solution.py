"""Order pipeline, part 4: legacy checkout rebuilt on the pipeline, plus tax by region."""

from dataclasses import dataclass
from decimal import Decimal

from domain import Money, Order
from pricing import Discount, PricingEngine, PricingRule, coupon, percent_off

FREE_SHIPPING_FROM = Money("50")
SHIPPING_FEE = Money("4.95")

TAX_RATES: dict[str, Decimal] = {
    "DE": Decimal("0.19"),
    "NL": Decimal("0.21"),
    "FR": Decimal("0.20"),
    "US": Decimal("0"),
}

COUPONS: dict[str, PricingRule] = {
    "SAVE10": percent_off(10, "SAVE10"),
    "WELCOME5": coupon("WELCOME5", Money("5"), min_subtotal=Money("20")),
}


def bulk_any(min_qty: int, pct: int | Decimal) -> PricingRule:
    """pct off every line with at least min_qty units. A new rule; pricing.py is untouched."""
    rate = Decimal(pct) / 100

    def rule(order: Order) -> Discount | None:
        # Round per line, exactly as a per-line bulk_discount would.
        amounts = [line.total * rate for line in order.lines if line.quantity >= min_qty]
        return Discount("bulk", sum(amounts, Money.zero(order.currency))) if amounts else None
    return rule


def rules_for(coupon_code: str | None) -> list[PricingRule]:
    rules = [bulk_any(3, 5)]
    if coupon_code in COUPONS:  # unknown codes are ignored, as the legacy code did
        rules.append(COUPONS[coupon_code])
    return rules


def shipping_for(goods: Money) -> Money:
    return Money.zero(goods.currency) if goods >= FREE_SHIPPING_FROM else SHIPPING_FEE


def tax_rate(region: str) -> Decimal:
    try:
        return TAX_RATES[region]
    except KeyError:
        raise ValueError(f"we don't ship to {region!r}") from None


def order_from_cart(cart: list[dict]) -> Order:
    order = Order("cart", "anonymous")
    for item in cart:
        # str() first: Decimal(19.99) would carry the float's binary error
        order.add_line(item["sku"], Money(Decimal(str(item["price"]))), item["qty"])
    return order


@dataclass(frozen=True)
class CheckoutSummary:
    region: str
    subtotal: Money
    discount: Money
    shipping: Money
    tax: Money

    @property
    def total(self) -> Money:
        return self.subtotal - self.discount + self.shipping + self.tax


def price_cart(cart: list[dict], coupon_code: str | None = None, region: str = "DE") -> CheckoutSummary:
    rate = tax_rate(region)  # fail before doing any work
    order = order_from_cart(cart)
    quote = PricingEngine(rules_for(coupon_code)).quote(order)
    shipping = shipping_for(quote.total)
    tax = (quote.total + shipping) * rate
    return CheckoutSummary(region, quote.subtotal, quote.total_discount, shipping, tax)


def format_receipt(s: CheckoutSummary) -> str:
    rows = [("Subtotal  ", s.subtotal)]
    if s.discount > Money.zero(s.discount.currency):
        rows.append(("Discount  ", Money.zero(s.discount.currency) - s.discount))
    rows += [("Shipping  ", s.shipping), (f"Tax {f'({s.region})':<5} ", s.tax), ("Total     ", s.total)]
    return "\n".join(f"{label}{money.amount:>8}" for label, money in rows)
