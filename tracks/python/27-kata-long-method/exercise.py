"""Legacy invoice generator. It works and customers depend on the exact output.

The tests already pin that output (characterization tests). Your job: change the *structure*,
never the behaviour. See lesson.md for the functions to extract.
"""


def generate_invoice(order):
    # order = {"customer": "Ada", "tier": "gold", "country": "DE",
    #          "items": [{"name": "Widget", "price": 1999, "qty": 2}, ...]}   (prices in cents)
    out = "INVOICE for " + order["customer"] + "\n"
    out += "=" * 36 + "\n"
    subtotal = 0
    for item in order["items"]:
        if item["qty"] <= 0:
            continue
        amount = item["price"] * item["qty"]
        if item["qty"] >= 10:
            amount = amount - amount * 5 // 100  # bulk discount
        subtotal += amount
        out += (item["name"].ljust(20)[:20] + str(item["qty"]).rjust(4) + " "
                + (str(amount // 100) + "." + str(amount % 100).zfill(2)).rjust(11) + "\n")
    out += "-" * 36 + "\n"
    out += "Subtotal".ljust(24) + (str(subtotal // 100) + "." + str(subtotal % 100).zfill(2)).rjust(12) + "\n"
    discount = 0
    if order["tier"] == "gold":
        discount = subtotal * 10 // 100
    elif order["tier"] == "silver":
        if subtotal >= 5000:
            discount = subtotal * 5 // 100
    if discount > 0:
        out += "Discount".ljust(24) + ("-" + str(discount // 100) + "." + str(discount % 100).zfill(2)).rjust(12) + "\n"
    net = subtotal - discount
    if order["country"] == "US":
        if net >= 5000:
            shipping = 0
        else:
            shipping = 799
    elif order["country"] in ("DE", "FR", "NL"):
        if net >= 10000:
            shipping = 0
        else:
            shipping = 1299
    else:
        shipping = 2499
    if shipping == 0:
        out += "Shipping".ljust(24) + "FREE".rjust(12) + "\n"
    else:
        out += "Shipping".ljust(24) + (str(shipping // 100) + "." + str(shipping % 100).zfill(2)).rjust(12) + "\n"
    rate = 0
    if order["country"] == "DE":
        rate = 19
    elif order["country"] == "FR":
        rate = 20
    elif order["country"] == "NL":
        rate = 21
    tax = net * rate // 100
    if rate:
        out += ("VAT " + str(rate) + "%").ljust(24) + (str(tax // 100) + "." + str(tax % 100).zfill(2)).rjust(12) + "\n"
    total = net + shipping + tax
    out += "=" * 36 + "\n"
    out += "TOTAL".ljust(24) + (str(total // 100) + "." + str(total % 100).zfill(2)).rjust(12) + "\n"
    return out


# TODO: extract format_money, line_amount, tier_discount, shipping_cost and vat_rate (see lesson.md),
# then shrink generate_invoice until every function in this file is at most 15 lines.
