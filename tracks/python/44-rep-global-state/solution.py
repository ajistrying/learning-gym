"""Receipt printing. Each call gets its store's settings as an argument: nothing shared, nothing to reset."""
from dataclasses import dataclass


@dataclass(frozen=True)
class StoreConfig:
    currency: str = "$"
    tax_rate: int = 0


DEFAULT_CONFIG = StoreConfig()


def format_money(cents: int, currency: str = "$") -> str:
    return f"{currency}{cents // 100}.{cents % 100:02d}"


def receipt(items: list[tuple[str, int]], config: StoreConfig = DEFAULT_CONFIG) -> str:
    def row(label: str, cents: int) -> str:
        return f"{label:<12}{format_money(cents, config.currency):>10}"

    subtotal = sum(cents for _, cents in items)
    tax = subtotal * config.tax_rate // 100
    lines = [row(name, cents) for name, cents in items]
    lines += [row("Tax", tax), row("TOTAL", subtotal + tax)]
    return "\n".join(lines)
