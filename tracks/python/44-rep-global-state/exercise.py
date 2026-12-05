"""Receipt printing for a point-of-sale backend that serves several stores from one process.

Each request handler calls `configure(...)` for its store, then `receipt(...)`. Under load, two
requests interleave and a Berlin customer gets a receipt in dollars with no VAT. The tests also
have to remember to reset the settings, or they break each other.

TODO (see lesson.md): remove the module-level mutable settings and `configure`; pass a frozen
`StoreConfig` explicitly instead.
"""

_settings = {"currency": "$", "tax_rate": 0}


def configure(currency: str | None = None, tax_rate: int | None = None) -> None:
    if currency is not None:
        _settings["currency"] = currency
    if tax_rate is not None:
        _settings["tax_rate"] = tax_rate


def format_money(cents: int) -> str:
    return f"{_settings['currency']}{cents // 100}.{cents % 100:02d}"


def receipt(items: list[tuple[str, int]]) -> str:
    lines = []
    subtotal = 0
    for name, cents in items:
        lines.append(f"{name:<12}{format_money(cents):>10}")
        subtotal += cents
    tax = subtotal * _settings["tax_rate"] // 100
    lines.append(f"{'Tax':<12}{format_money(tax):>10}")
    lines.append(f"{'TOTAL':<12}{format_money(subtotal + tax):>10}")
    return "\n".join(lines)
