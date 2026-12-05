# Leveled interview: order book and matching engine

## The format
A progressive assessment: one spec, 4 levels, ~90 minutes, each level unlocked by passing the
previous one. Build them in order. `gym check` stops at the first failing level
(`TestLevel1` .. `TestLevel4`).

## The spec
Implement `OrderBook()` for a single instrument. Prices and quantities are positive ints; `side` is
`"buy"` or `"sell"`. Every method takes the current `timestamp: int` first; timestamps never decrease.
**Time priority** means arrival order (the order of the calls), not the timestamp value.

### Level 1: resting orders (~15 min)
- `place(timestamp, order_id, side, price, quantity) -> bool`: add a limit order to the book.
  `False` (nothing changes) if the id was **ever** used before (even if that order is cancelled),
  the side is invalid, or `price`/`quantity` is not positive. (Level-1 tests never send crossing
  orders; matching arrives in level 2.)
- `cancel(timestamp, order_id) -> bool`: `True` if the order was open. `False` if unknown or no longer open.
- `best_bid(timestamp) -> int | None` / `best_ask(timestamp) -> int | None`: highest open buy price /
  lowest open sell price; `None` if that side is empty.
- `depth(timestamp, side) -> list[str]`: open **remaining** quantity summed per price level, formatted
  `"price:qty"`, **best price first** (buys: high to low; sells: low to high).

### Level 2: matching (~25 min)
`place` now matches before resting. A buy **crosses** a sell when `buy price >= sell price`.
- The incoming order trades against the best opposite order first: lowest ask for a buy, highest bid
  for a sell. Among orders at the same price, the earliest arrival goes first (**price-time priority**).
- Each trade is for `min(incoming remaining, resting remaining)` at the **resting** order's price.
- Matching continues until the incoming order is fully filled or the best opposite price no longer
  crosses. Whatever is left of the incoming order rests in the book; a resting order that is only
  partly consumed stays in the book with its remaining quantity and its place in line.

### Level 3: fills and trade history (~20 min)
- `trades(timestamp) -> list[str]`: every trade so far in execution order, formatted
  `"<buy_id> <sell_id> <qty>@<price>"`, buyer first regardless of who arrived last.
- `order_status(timestamp, order_id) -> str | None`: `"<state> <filled>/<quantity>"` where state is
  `open` (still in the book, possibly partly filled), `filled`, or `cancelled`. Example: `"open 4/10"`,
  `"cancelled 3/10"`. `None` for unknown ids. Fully filled orders can't be cancelled.

### Level 4: market orders and modification (~30 min)
- `place_market(timestamp, order_id, side, quantity) -> int | None`: matches like a limit order with no
  price limit (it walks the book through as many levels as needed), then any unfilled rest is
  **cancelled**, never rested. Returns the filled quantity (`0` if the other side is empty). Its status
  is `filled q/q` or `cancelled f/q`. `None` (nothing recorded) for a used id, bad side, or `quantity <= 0`.
- `modify(timestamp, order_id, new_price, new_quantity) -> bool`: change an open limit order's price and
  **total** quantity (the already-filled part counts towards it).
  - Same price and quantity not increased: it **keeps** its place in line.
  - Any price change or quantity increase: it **loses** priority, going to the back of the queue at
    the new price as if it had just arrived, and it matches immediately if it now crosses.
  - `False` if the order is unknown or not open, `new_price <= 0`, or `new_quantity <= filled`.

## Design for the later levels
- One order record (`id, side, price, quantity, filled, state, sequence`) from level 1. `remaining` is
  derived; never store it separately.
- Per side, a heap of `(price key, sequence, order_id)`: the key is `-price` for bids so the best bid is
  on top. Removing from the middle of a heap is O(n), so cancel and modify just mark the order (state or
  a new `sequence`) and `_best(side)` pops stale entries when it meets them (**lazy deletion**).
- Write `_match(order)` once. Limit placement, market orders and modify-with-cross all call it; a
  market order is just "an order whose price always crosses".
- `depth` can scan open orders; correctness first. Mention the faster structure in the follow-up.

## How this connects
- **64-leveled-banking-system** and **23-task-scheduler**: the same heap with lazy deletion and a
  sequence number for stable ties.
- **13-strategy**: "does this incoming order cross?" is the only difference between limit and
  market orders; isolate it in one function and the variants stay small.
- DSA heaps: price-time priority is a heap ordered by a tuple. Real engines use a sorted map of
  price -> FIFO queue for O(1) access to each level.
