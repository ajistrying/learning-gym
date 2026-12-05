"""Storefront checkout text for each market we sell in (us, uk, de).

The last time we launched a country, it took four edits in this file (and two more in files you
can't see), and the support email for the new country was wrong for a week. Everything we know
about "a market" is smeared across three dicts and two if-ladders.

TODO (see lesson.md): gather each market's facts into one `Market` dataclass and one `MARKETS`
dict, then launch Ireland with a single new entry.
"""

CURRENCIES = {"us": "USD", "uk": "GBP", "de": "EUR"}
CURRENCY_SYMBOLS = {"USD": "$", "GBP": "£", "EUR": "€"}
VAT_RATES = {"us": 0, "uk": 20, "de": 19}


def format_price(cents: int, market: str) -> str:
    symbol = CURRENCY_SYMBOLS[CURRENCIES[market]]
    amount = f"{cents // 100}.{cents % 100:02d}"
    if market == "de":
        return f"{amount.replace('.', ',')} {symbol}"
    return f"{symbol}{amount}"


def price_with_tax(cents: int, market: str) -> int:
    return cents + cents * VAT_RATES[market] // 100


def support_email(market: str) -> str:
    if market == "uk":
        return "help@shop.co.uk"
    if market == "de":
        return "hilfe@shop.de"
    if market == "us":
        return "help@shop.com"
    raise KeyError(market)


def checkout_summary(cents: int, market: str) -> str:
    gross = price_with_tax(cents, market)
    return f"Total {format_price(gross, market)} (questions: {support_email(market)})"
