from exercise import OrderBook


class TestLevel1:
    def test_empty_book(self):
        book = OrderBook()
        assert book.best_bid(1) is None and book.best_ask(1) is None
        assert book.depth(1, "buy") == [] and book.depth(1, "sell") == []

    def test_place_and_best_prices(self):
        book = OrderBook()
        assert book.place(1, "b1", "buy", 99, 10) is True
        assert book.place(2, "b2", "buy", 100, 5) is True
        assert book.place(3, "s1", "sell", 105, 7) is True
        assert book.place(4, "s2", "sell", 103, 1) is True
        assert book.best_bid(5) == 100
        assert book.best_ask(5) == 103

    def test_depth_aggregates_levels_best_first(self):
        book = OrderBook()
        book.place(1, "b1", "buy", 99, 10)
        book.place(2, "b2", "buy", 100, 5)
        book.place(3, "b3", "buy", 99, 1)
        book.place(4, "s1", "sell", 105, 7)
        book.place(5, "s2", "sell", 103, 2)
        assert book.depth(6, "buy") == ["100:5", "99:11"]
        assert book.depth(6, "sell") == ["103:2", "105:7"]

    def test_invalid_orders_rejected(self):
        book = OrderBook()
        book.place(1, "b1", "buy", 99, 10)
        assert book.place(2, "b1", "buy", 98, 1) is False  # duplicate id
        assert book.place(3, "x", "hold", 98, 1) is False
        assert book.place(4, "y", "buy", 0, 1) is False
        assert book.place(5, "z", "buy", 98, 0) is False
        assert book.depth(6, "buy") == ["99:10"]

    def test_cancel(self):
        book = OrderBook()
        book.place(1, "b1", "buy", 100, 5)
        book.place(2, "b2", "buy", 99, 5)
        assert book.cancel(3, "b1") is True
        assert book.best_bid(4) == 99
        assert book.cancel(5, "b1") is False
        assert book.cancel(6, "ghost") is False

    def test_cancelled_id_cannot_be_reused(self):
        book = OrderBook()
        book.place(1, "b1", "buy", 100, 5)
        book.cancel(2, "b1")
        assert book.place(3, "b1", "buy", 100, 5) is False

    def test_cancel_last_order_at_level_removes_level(self):
        book = OrderBook()
        book.place(1, "s1", "sell", 101, 5)
        book.cancel(2, "s1")
        assert book.best_ask(3) is None
        assert book.depth(3, "sell") == []


class TestLevel2:
    def test_crossing_buy_fills_completely(self):
        book = OrderBook()
        book.place(1, "s1", "sell", 100, 5)
        book.place(2, "b1", "buy", 100, 5)
        assert book.best_bid(3) is None and book.best_ask(3) is None

    def test_non_crossing_orders_rest(self):
        book = OrderBook()
        book.place(1, "s1", "sell", 101, 5)
        book.place(2, "b1", "buy", 100, 5)
        assert (book.best_bid(3), book.best_ask(3)) == (100, 101)

    def test_best_price_first(self):
        book = OrderBook()
        book.place(1, "s1", "sell", 102, 5)
        book.place(2, "s2", "sell", 101, 5)
        book.place(3, "b1", "buy", 105, 5)
        assert book.depth(4, "sell") == ["102:5"]

    def test_time_priority_at_same_price(self):
        book = OrderBook()
        book.place(1, "s1", "sell", 100, 5)
        book.place(2, "s2", "sell", 100, 5)
        book.place(3, "b1", "buy", 100, 5)
        assert book.cancel(4, "s1") is False  # s1 was first in line and is gone
        assert book.cancel(4, "s2") is True

    def test_incoming_sweeps_several_levels_and_rests_remainder(self):
        book = OrderBook()
        book.place(1, "s1", "sell", 100, 3)
        book.place(2, "s2", "sell", 101, 3)
        book.place(3, "s3", "sell", 103, 3)
        book.place(4, "b1", "buy", 102, 10)
        assert book.depth(5, "sell") == ["103:3"]
        assert book.depth(5, "buy") == ["102:4"]

    def test_resting_order_partially_consumed(self):
        book = OrderBook()
        book.place(1, "b1", "buy", 100, 10)
        book.place(2, "s1", "sell", 99, 4)
        assert book.depth(3, "buy") == ["100:6"]
        assert book.best_ask(3) is None

    def test_cancelled_orders_do_not_match(self):
        book = OrderBook()
        book.place(1, "s1", "sell", 100, 5)
        book.cancel(2, "s1")
        book.place(3, "b1", "buy", 100, 5)
        assert book.depth(4, "buy") == ["100:5"]


class TestLevel3:
    def test_trade_at_resting_price(self):
        book = OrderBook()
        book.place(1, "s1", "sell", 100, 5)
        book.place(2, "b1", "buy", 103, 2)
        assert book.trades(3) == ["b1 s1 2@100"]

    def test_trade_lists_buyer_first_whoever_arrived(self):
        book = OrderBook()
        book.place(1, "b1", "buy", 100, 5)
        book.place(2, "s1", "sell", 97, 5)
        assert book.trades(3) == ["b1 s1 5@100"]

    def test_trades_in_execution_order(self):
        book = OrderBook()
        book.place(1, "s1", "sell", 101, 3)
        book.place(2, "s2", "sell", 100, 3)
        book.place(3, "s3", "sell", 100, 3)
        book.place(4, "b1", "buy", 101, 7)
        assert book.trades(5) == ["b1 s2 3@100", "b1 s3 3@100", "b1 s1 1@101"]

    def test_order_status_progression(self):
        book = OrderBook()
        book.place(1, "s1", "sell", 100, 10)
        assert book.order_status(2, "s1") == "open 0/10"
        book.place(3, "b1", "buy", 100, 4)
        assert book.order_status(4, "s1") == "open 4/10"
        assert book.order_status(4, "b1") == "filled 4/4"
        book.place(5, "b2", "buy", 100, 6)
        assert book.order_status(6, "s1") == "filled 10/10"

    def test_status_after_partial_fill_then_cancel(self):
        book = OrderBook()
        book.place(1, "s1", "sell", 100, 10)
        book.place(2, "b1", "buy", 100, 3)
        book.cancel(3, "s1")
        assert book.order_status(4, "s1") == "cancelled 3/10"

    def test_filled_order_cannot_be_cancelled(self):
        book = OrderBook()
        book.place(1, "s1", "sell", 100, 1)
        book.place(2, "b1", "buy", 100, 1)
        assert book.cancel(3, "s1") is False
        assert book.order_status(3, "s1") == "filled 1/1"

    def test_unknown_status_and_no_trades(self):
        book = OrderBook()
        assert book.order_status(1, "nope") is None
        assert book.trades(1) == []


class TestLevel4:
    def test_market_order_fills_at_any_price(self):
        book = OrderBook()
        book.place(1, "s1", "sell", 100, 2)
        book.place(2, "s2", "sell", 500, 2)
        assert book.place_market(3, "m1", "buy", 4) == 4
        assert book.trades(4) == ["m1 s1 2@100", "m1 s2 2@500"]
        assert book.order_status(4, "m1") == "filled 4/4"

    def test_market_order_remainder_is_cancelled_not_rested(self):
        book = OrderBook()
        book.place(1, "b1", "buy", 100, 3)
        assert book.place_market(2, "m1", "sell", 5) == 3
        assert book.order_status(3, "m1") == "cancelled 3/5"
        assert book.best_ask(3) is None and book.best_bid(3) is None

    def test_market_order_on_empty_side_and_invalid(self):
        book = OrderBook()
        book.place(1, "b1", "buy", 100, 3)
        assert book.place_market(2, "m1", "buy", 5) == 0
        assert book.place_market(3, "m1", "sell", 1) is None  # duplicate id
        assert book.place_market(4, "m2", "sell", 0) is None
        assert book.place_market(5, "b1", "sell", 1) is None

    def test_reduce_quantity_keeps_priority(self):
        book = OrderBook()
        book.place(1, "s1", "sell", 100, 5)
        book.place(2, "s2", "sell", 100, 5)
        assert book.modify(3, "s1", 100, 2) is True
        book.place(4, "b1", "buy", 100, 2)
        assert book.trades(5) == ["b1 s1 2@100"]

    def test_increase_quantity_loses_priority(self):
        book = OrderBook()
        book.place(1, "s1", "sell", 100, 5)
        book.place(2, "s2", "sell", 100, 5)
        book.modify(3, "s1", 100, 8)
        book.place(4, "b1", "buy", 100, 6)
        assert book.trades(5) == ["b1 s2 5@100", "b1 s1 1@100"]
        assert book.depth(5, "sell") == ["100:7"]

    def test_price_change_requeues_and_can_match(self):
        book = OrderBook()
        book.place(1, "b1", "buy", 98, 5)
        book.place(2, "s1", "sell", 101, 5)
        assert book.modify(3, "b1", 101, 5) is True
        assert book.trades(4) == ["b1 s1 5@101"]
        assert book.order_status(4, "b1") == "filled 5/5"
        assert book.best_bid(4) is None

    def test_price_change_moves_level(self):
        book = OrderBook()
        book.place(1, "b1", "buy", 98, 5)
        book.place(2, "b2", "buy", 99, 5)
        book.modify(3, "b1", 97, 5)
        assert book.depth(4, "buy") == ["99:5", "97:5"]

    def test_modify_rules(self):
        book = OrderBook()
        book.place(1, "s1", "sell", 100, 10)
        book.place(2, "b1", "buy", 100, 4)            # s1 filled 4/10
        assert book.modify(3, "s1", 100, 4) is False  # not above what's already filled
        assert book.modify(3, "s1", 100, 5) is True
        assert book.order_status(4, "s1") == "open 4/5"
        assert book.depth(4, "sell") == ["100:1"]
        assert book.modify(5, "b1", 100, 9) is False  # already filled
        assert book.modify(5, "ghost", 100, 9) is False
        assert book.modify(5, "s1", 0, 9) is False
