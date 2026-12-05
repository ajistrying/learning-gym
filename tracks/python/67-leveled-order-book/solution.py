import heapq
from dataclasses import dataclass

BUY, SELL = "buy", "sell"


@dataclass
class _Order:
    order_id: str
    side: str
    price: int | None  # None for market orders
    quantity: int
    sequence: int  # time priority; a new sequence = back of the queue
    filled: int = 0
    state: str = "open"  # open | filled | cancelled

    @property
    def remaining(self) -> int:
        return self.quantity - self.filled


class OrderBook:
    def __init__(self) -> None:
        self._orders: dict[str, _Order] = {}
        # Heaps of (price key, sequence, order_id); bids use -price so the best is always on top.
        # Entries go stale when an order fills, is cancelled or re-queued; they're skipped lazily.
        self._books: dict[str, list[tuple[int, int, str]]] = {BUY: [], SELL: []}
        self._trades: list[str] = []
        self._sequence = 0

    # ---- level 1 ----

    def place(self, timestamp: int, order_id: str, side: str, price: int, quantity: int) -> bool:
        if order_id in self._orders or side not in self._books or price <= 0 or quantity <= 0:
            return False
        order = _Order(order_id, side, price, quantity, self._next_sequence())
        self._orders[order_id] = order
        self._match(order)
        if order.state == "open":
            self._rest(order)
        return True

    def cancel(self, timestamp: int, order_id: str) -> bool:
        order = self._orders.get(order_id)
        if order is None or order.state != "open":
            return False
        order.state = "cancelled"
        return True

    def best_bid(self, timestamp: int) -> int | None:
        best = self._best(BUY)
        return best.price if best else None

    def best_ask(self, timestamp: int) -> int | None:
        best = self._best(SELL)
        return best.price if best else None

    def depth(self, timestamp: int, side: str) -> list[str]:
        levels: dict[int, int] = {}
        for o in self._orders.values():
            if o.side == side and o.state == "open" and o.price is not None:
                levels[o.price] = levels.get(o.price, 0) + o.remaining
        return [f"{p}:{q}" for p, q in sorted(levels.items(), reverse=side == BUY)]

    # ---- level 3 ----

    def trades(self, timestamp: int) -> list[str]:
        return list(self._trades)

    def order_status(self, timestamp: int, order_id: str) -> str | None:
        order = self._orders.get(order_id)
        return f"{order.state} {order.filled}/{order.quantity}" if order else None

    # ---- level 4 ----

    def place_market(self, timestamp: int, order_id: str, side: str, quantity: int) -> int | None:
        if order_id in self._orders or side not in self._books or quantity <= 0:
            return None
        order = _Order(order_id, side, None, quantity, self._next_sequence())
        self._orders[order_id] = order
        self._match(order)
        if order.state == "open":
            order.state = "cancelled"  # market orders never rest
        return order.filled

    def modify(self, timestamp: int, order_id: str, new_price: int, new_quantity: int) -> bool:
        order = self._orders.get(order_id)
        if order is None or order.state != "open" or order.price is None or new_price <= 0 or new_quantity <= order.filled:
            return False
        keeps_priority = new_price == order.price and new_quantity <= order.quantity
        order.price, order.quantity = new_price, new_quantity
        if keeps_priority:
            return True
        order.sequence = self._next_sequence()  # the old heap entry is now stale
        self._match(order)
        if order.state == "open":
            self._rest(order)
        return True

    # ---- helpers ----

    def _match(self, incoming: _Order) -> None:
        """Trade `incoming` against the best opposite orders while prices cross (price, then time)."""
        opposite = SELL if incoming.side == BUY else BUY
        while incoming.remaining > 0:
            resting = self._best(opposite)
            if resting is None or not self._crosses(incoming, resting.price):
                break
            qty = min(incoming.remaining, resting.remaining)
            for o in (incoming, resting):
                o.filled += qty
                if o.remaining == 0:
                    o.state = "filled"
            buy, sell = (incoming, resting) if incoming.side == BUY else (resting, incoming)
            self._trades.append(f"{buy.order_id} {sell.order_id} {qty}@{resting.price}")

    @staticmethod
    def _crosses(incoming: _Order, resting_price: int) -> bool:
        if incoming.price is None:
            return True
        return incoming.price >= resting_price if incoming.side == BUY else incoming.price <= resting_price

    def _best(self, side: str) -> _Order | None:
        heap = self._books[side]
        while heap:
            _, sequence, order_id = heap[0]
            order = self._orders[order_id]
            if order.state == "open" and order.sequence == sequence:
                return order
            heapq.heappop(heap)
        return None

    def _rest(self, order: _Order) -> None:
        heapq.heappush(self._books[order.side], (self._key(order), order.sequence, order.order_id))

    @staticmethod
    def _key(order: _Order) -> int:
        return -order.price if order.side == BUY else order.price

    def _next_sequence(self) -> int:
        self._sequence += 1
        return self._sequence
