"""Invoice generator, refactored: same output, small named steps."""

BULK_QTY = 10
EU_COUNTRIES = ("DE", "FR", "NL")
VAT_RATES = {"DE": 19, "FR": 20, "NL": 21}


def format_money(cents: int) -> str:
    return f"{cents // 100}.{cents % 100:02d}"


def line_amount(price: int, qty: int) -> int:
    amount = price * qty
    return amount - amount * 5 // 100 if qty >= BULK_QTY else amount


def tier_discount(subtotal: int, tier: str) -> int:
    if tier == "gold":
        return subtotal * 10 // 100
    if tier == "silver" and subtotal >= 5000:
        return subtotal * 5 // 100
    return 0


def shipping_cost(net: int, country: str) -> int:
    if country == "US":
        return 0 if net >= 5000 else 799
    if country in EU_COUNTRIES:
        return 0 if net >= 10000 else 1299
    return 2499


def vat_rate(country: str) -> int:
    return VAT_RATES.get(country, 0)


def _row(label: str, value: str) -> str:
    return label.ljust(24) + value.rjust(12) + "\n"


def _item_row(name: str, qty: int, amount: int) -> str:
    return name.ljust(20)[:20] + str(qty).rjust(4) + " " + format_money(amount).rjust(11) + "\n"


def generate_invoice(order: dict) -> str:
    items = [(i["name"], i["qty"], line_amount(i["price"], i["qty"])) for i in order["items"] if i["qty"] > 0]
    subtotal = sum(amount for _, _, amount in items)
    discount = tier_discount(subtotal, order["tier"])
    net = subtotal - discount
    shipping = shipping_cost(net, order["country"])
    rate = vat_rate(order["country"])
    tax = net * rate // 100

    out = f"INVOICE for {order['customer']}\n" + "=" * 36 + "\n"
    out += "".join(_item_row(*item) for item in items) + "-" * 36 + "\n"
    out += _row("Subtotal", format_money(subtotal))
    out += _row("Discount", "-" + format_money(discount)) if discount else ""
    out += _row("Shipping", format_money(shipping) if shipping else "FREE")
    out += _row(f"VAT {rate}%", format_money(tax)) if rate else ""
    return out + "=" * 36 + "\n" + _row("TOTAL", format_money(net + shipping + tax))
