"""Order pipeline, part 4: legacy checkout rebuilt on the pipeline, plus tax by region.

legacy.py is the old code (read it, don't edit it). domain.py and pricing.py are parts 1 and 2;
add new rules here rather than editing pricing.py.
"""

from dataclasses import dataclass
from decimal import Decimal

from domain import Money, Order
from pricing import Discount, PricingEngine, PricingRule, coupon, percent_off


# TODO: TAX_RATES, COUPONS, bulk_any, rules_for, shipping_for, tax_rate, order_from_cart,
#       CheckoutSummary, price_cart, format_receipt (see lesson.md)
