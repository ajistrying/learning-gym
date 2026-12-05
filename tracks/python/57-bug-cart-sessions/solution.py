"""Shopping cart service behind the checkout API. One Cart per browser session."""
from dataclasses import dataclass

# coupon code -> percent off the subtotal
COUPONS = {"WELCOME10": 10, "SPRING20": 20}


class CouponError(ValueError):
    """Unknown coupon, or a coupon already applied to this cart."""


@dataclass(frozen=True)
class LineItem:
    sku: str
    quantity: int
    unit_price_cents: int

    @property
    def total_cents(self) -> int:
        return self.quantity * self.unit_price_cents


class Cart:
    def __init__(self, session_id: str, items: list[LineItem] | None = None) -> None:
        self.session_id = session_id
        self.items = list(items) if items else []  # our own list: never share the caller's (or a default's)
        self.applied_coupons: list[str] = []  # per instance, not a class attribute shared by every cart

    def add(self, sku: str, unit_price_cents: int, quantity: int = 1) -> None:
        """Add `quantity` of a SKU; adding a SKU that is already in the cart increases its quantity."""
        if quantity <= 0:
            raise ValueError("quantity must be positive")
        for i, item in enumerate(self.items):
            if item.sku == sku:
                self.items[i] = LineItem(sku, item.quantity + quantity, item.unit_price_cents)
                return
        self.items.append(LineItem(sku, quantity, unit_price_cents))

    def remove(self, sku: str) -> None:
        self.items[:] = [item for item in self.items if item.sku != sku]

    def apply_coupon(self, code: str) -> None:
        if code not in COUPONS:
            raise CouponError(f"unknown coupon {code!r}")
        if code in self.applied_coupons:
            raise CouponError(f"coupon {code!r} already applied")
        self.applied_coupons.append(code)

    def subtotal_cents(self) -> int:
        return sum(item.total_cents for item in self.items)

    def discount_cents(self) -> int:
        percent = min(sum(COUPONS[c] for c in self.applied_coupons), 50)  # stacking capped at 50%
        return self.subtotal_cents() * percent // 100

    def total_cents(self) -> int:
        return self.subtotal_cents() - self.discount_cents()


class CartStore:
    """In-memory carts keyed by session id."""

    def __init__(self) -> None:
        self._carts: dict[str, Cart] = {}

    def get_or_create(self, session_id: str) -> Cart:
        if session_id not in self._carts:
            self._carts[session_id] = Cart(session_id)
        return self._carts[session_id]

    def checkout(self, session_id: str) -> int:
        """Return the amount to charge and forget the cart."""
        cart = self._carts.pop(session_id)
        return cart.total_cents()
