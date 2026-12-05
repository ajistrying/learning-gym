# Refactoring rep: shotgun surgery → consolidate a scattered concept

**The smell.** One business change ("launch Ireland") forces many small edits in many places: a
currency dict, a symbol dict, a VAT dict, an `if market == ...` in the formatter, another in the
support-email lookup. The concept "market" exists in everyone's head but nowhere in the code.

**Why it hurts.** Every edit site is a chance to forget one. Nothing tells you the list of places
is complete, so the bug is the one you didn't touch (the week of wrong support emails). It's the
mirror image of a god class: instead of one place doing too much, one idea is spread too thin.

**The move: move fields/functions together, then make the concept a type**
1. List every fact the code knows per market: currency symbol, VAT rate, support email, number
   format. That list is your dataclass.
2. Create `Market` and one registry `MARKETS: dict[str, Market]`, filling each entry from the old
   tables. Facts that are derived from another table (code → currency → symbol) collapse into the
   final value you actually use.
3. Rewrite each function to look the market up once and read fields. An `if market == "de"`
   becomes a *field* (`decimal_comma`) that says what is special, not who.
4. Delete the old tables. A launch is now one line, and `MARKETS` is the complete list.

Contrast with **28-kata-replace-conditional**: there each case had different *behaviour*, so it
became a class per case. Here the cases differ only in *data*, so one dataclass and a dict suffice.

## Your task (`exercise.py`)
`format_price`, `price_with_tax`, `support_email` and `checkout_summary` keep their signatures and
current output (an unknown market raises `KeyError`), and:

1. `Market` is a dataclass with fields, in order, `currency_symbol: str`, `vat_rate: int`,
   `support_email: str`, `decimal_comma: bool = False` (`True` formats as `"14,68 €"`).
2. `MARKETS: dict[str, Market]` holds every market. `CURRENCIES`, `CURRENCY_SYMBOLS` and
   `VAT_RATES` no longer exist.
3. None of the four functions compares anything against a string literal (no `market == "de"`;
   checked with `ast`). A test adds a `"jp"` entry to `MARKETS` and expects all functions to work.
4. **New market:** Ireland, `"ie"`: `€`, 23% VAT, `help@shop.ie`, formatted like `€12.30`.

## How this connects
- **39-rep-named-constants**: naming values was step one; grouping them by the concept they
  describe is step two.
- **28-kata-replace-conditional**: the behaviour-shaped version of this rep.
- **24-plugin-system**: a registry others add to, at a larger scale.
