"""Invoice totals for the billing service.

Unit prices come from the price catalogue as decimal strings and may have more than two decimal
places (metered products are priced per unit, e.g. "0.145" per SMS). Amounts on an invoice are
rounded to the cent, half up, which is what finance and the tax authority expect.
"""
from dataclasses import dataclass
from decimal import ROUND_HALF_UP, Decimal

CENT = Decimal("0.01")
TAX_RATE = Decimal("0.10")


@dataclass(frozen=True)
class Line:
    description: str
    unit_price: str  # decimal string from the catalogue, e.g. "19.99" or "0.145"
    quantity: int


@dataclass(frozen=True)
class InvoiceTotals:
    subtotal: Decimal
    tax: Decimal
    total: Decimal


def to_cents(amount: Decimal | float | str) -> Decimal:
    """Round an amount to the cent, half up."""
    return Decimal(amount).quantize(CENT, rounding=ROUND_HALF_UP)


def line_total(line: Line) -> Decimal:
    if line.quantity < 0:
        raise ValueError("quantity cannot be negative")
    return to_cents(Decimal(line.unit_price) * line.quantity)  # stay in Decimal: floats can't hold 0.145


def invoice_totals(lines: list[Line], tax_exempt: bool = False) -> InvoiceTotals:
    subtotal = sum((line_total(line) for line in lines), Decimal("0.00"))
    tax = Decimal("0.00") if tax_exempt else to_cents(subtotal * TAX_RATE)  # round() on Decimal is half-even
    return InvoiceTotals(subtotal=subtotal, tax=tax, total=subtotal + tax)


def split_evenly(total: Decimal, people: int) -> list[Decimal]:
    """Split a bill into `people` shares that differ by at most one cent and add up to `total`.

    The first shares absorb the leftover cents: 10.00 / 3 -> [3.34, 3.33, 3.33].
    """
    if people < 1:
        raise ValueError("people must be >= 1")
    cents = int(to_cents(total) * 100)
    base, leftover = divmod(cents, people)
    shares = [base] * people
    for i in range(leftover):
        shares[i] += 1
    return [Decimal(share) / 100 for share in shares]


def format_invoice(lines: list[Line], tax_exempt: bool = False) -> str:
    totals = invoice_totals(lines, tax_exempt)
    rows = [f"{line.description:<20}{line.quantity:>6} x {line.unit_price:>8}  {line_total(line):>10}" for line in lines]
    rows.append(f"{'Subtotal':<40}{totals.subtotal:>10}")
    rows.append(f"{'Tax':<40}{totals.tax:>10}")
    rows.append(f"{'Total':<40}{totals.total:>10}")
    return "\n".join(rows)
