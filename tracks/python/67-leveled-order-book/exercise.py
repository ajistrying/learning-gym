class OrderBook:
    """A limit order book for one instrument. Prices and quantities are positive ints.

    Every method takes the current `timestamp` first; timestamps never decrease. Time priority
    means arrival order (the order of calls), not the timestamp value.
    """

    def __init__(self) -> None:
        raise NotImplementedError

    # ---- level 1 ----

    def place(self, timestamp: int, order_id: str, side: str, price: int, quantity: int) -> bool:
        """Place a limit order; `side` is "buy" or "sell". From level 2 it matches first.

        False if the id was ever used, the side is invalid, or price/quantity <= 0.
        """
        raise NotImplementedError

    def cancel(self, timestamp: int, order_id: str) -> bool:
        """Cancel an open order. False if unknown or no longer open."""
        raise NotImplementedError

    def best_bid(self, timestamp: int) -> int | None:
        """Highest open buy price, or None."""
        raise NotImplementedError

    def best_ask(self, timestamp: int) -> int | None:
        """Lowest open sell price, or None."""
        raise NotImplementedError

    def depth(self, timestamp: int, side: str) -> list[str]:
        """Open quantity per price level as "price:qty", best price first."""
        raise NotImplementedError

    # ---- level 3 ----

    def trades(self, timestamp: int) -> list[str]:
        """Every trade so far, in execution order, as "<buy_id> <sell_id> <qty>@<price>"."""
        raise NotImplementedError

    def order_status(self, timestamp: int, order_id: str) -> str | None:
        """Returns "<state> <filled>/<quantity>", state being open | filled | cancelled; None if unknown."""
        raise NotImplementedError

    # ---- level 4 ----

    def place_market(self, timestamp: int, order_id: str, side: str, quantity: int) -> int | None:
        """Match immediately at any price; the unfilled rest is cancelled. Returns the filled quantity.

        None if the id was ever used, the side is invalid, or quantity <= 0.
        """
        raise NotImplementedError

    def modify(self, timestamp: int, order_id: str, new_price: int, new_quantity: int) -> bool:
        """Change an open limit order's price and total quantity.

        Same price and quantity not increased: keeps its place in line. Otherwise it goes to the
        back of the queue at the new price and may match immediately. False if the order isn't
        open, new_price <= 0, or new_quantity <= the quantity already filled.
        """
        raise NotImplementedError
