"""Legacy sales report generator. Read-only: you pin its behaviour with tests in exercise.py.

Nobody remembers the full spec; the code below IS the spec. Some of what it does may look like a
bug. A characterization test pins it anyway: you are recording what the code does today, so a
later refactor can prove it changed nothing.
"""


def render_report(orders, title="Sales report"):
    """Render a plain-text report. `orders` is a list of dicts: customer, amount, status."""
    totals = {}
    names = {}
    pending = 0
    for o in orders:
        st = o.get("status", "paid")
        if st == "pending":
            pending += 1
            continue
        key = o["customer"].strip().lower()
        names.setdefault(key, o["customer"].strip().title())
        amt = o["amount"]
        if st == "refunded":
            amt = -amt
        totals[key] = totals.get(key, 0.0) + amt
    rows = [(names[k], v) for k, v in totals.items() if round(v, 2) != 0]
    out = [title, "=" * len(title)]
    if not rows:
        out.append("(no sales)")
    else:
        rows.sort(key=lambda r: (-round(r[1], 2), r[0]))
        grand = sum(v for _, v in rows)
        out.append("Customer".ljust(20) + "Amount".rjust(12) + "Share".rjust(8))
        out.append("-" * 40)
        for name, v in rows:
            if len(name) > 20:
                name = name[:19] + "~"
            share = f"{v / grand * 100:.1f}%" if grand > 0 else "n/a"
            out.append(name.ljust(20) + f"{round(v, 1):,.2f}".rjust(12) + share.rjust(8))
        out.append("-" * 40)
        out.append("TOTAL".ljust(20) + f"{grand:,.2f}".rjust(12))
    if pending:
        out.append(f"Pending orders: {pending}")
    return "\n".join(out) + "\n"
