"""Storefront checkout text. Everything about a market lives in its one MARKETS entry."""
from dataclasses import dataclass


@dataclass(frozen=True)
class Market:
    currency_symbol: str
    vat_rate: int
    support_email: str
    decimal_comma: bool = False


MARKETS: dict[str, Market] = {
    "us": Market("$", 0, "help@shop.com"),
    "uk": Market("£", 20, "help@shop.co.uk"),
    "de": Market("€", 19, "hilfe@shop.de", decimal_comma=True),
    "ie": Market("€", 23, "help@shop.ie"),
}


def format_price(cents: int, market: str) -> str:
    m = MARKETS[market]
    amount = f"{cents // 100}.{cents % 100:02d}"
    if m.decimal_comma:
        return f"{amount.replace('.', ',')} {m.currency_symbol}"
    return f"{m.currency_symbol}{amount}"


def price_with_tax(cents: int, market: str) -> int:
    return cents + cents * MARKETS[market].vat_rate // 100


def support_email(market: str) -> str:
    return MARKETS[market].support_email


def checkout_summary(cents: int, market: str) -> str:
    gross = price_with_tax(cents, market)
    return f"Total {format_price(gross, market)} (questions: {support_email(market)})"
