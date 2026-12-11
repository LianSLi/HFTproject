from hftlab.lob import BUY, SELL, OrderBook


def test_price_time_priority():
    b = OrderBook()
    o1, _ = b.submit_limit(SELL, 101, 5, "a", 0.0)
    o2, _ = b.submit_limit(SELL, 101, 5, "b", 1.0)   # same price, later
    o3, _ = b.submit_limit(SELL, 100, 2, "c", 2.0)   # better price
    fills = b.submit_market(BUY, 8, "taker", 3.0)
    # better price first, then FIFO at 101
    assert [(f.maker_owner, f.price, f.qty) for f in fills] == [
        ("c", 100, 2), ("a", 101, 5), ("b", 101, 1)]
    assert b.best_ask == 101 and b.qty_at(SELL, 101) == 4
    assert o1 not in b.orders and o3 not in b.orders and o2 in b.orders


def test_marketable_limit_trades_at_resting_price_and_rests_remainder():
    b = OrderBook()
    b.submit_limit(SELL, 100, 3, "mm", 0.0)
    oid, fills = b.submit_limit(BUY, 102, 5, "t", 1.0)
    assert [(f.price, f.qty) for f in fills] == [(100, 3)]
    assert oid is not None and b.best_bid == 102 and b.qty_at(BUY, 102) == 2


def test_post_only_rejects_crossing_order():
    b = OrderBook()
    b.submit_limit(SELL, 100, 1, "mm", 0.0)
    oid, fills = b.submit_limit(BUY, 100, 1, "me", 1.0, post_only=True)
    assert oid is None and fills == [] and b.best_bid is None


def test_cancel_and_queue_position():
    b = OrderBook()
    a, _ = b.submit_limit(BUY, 99, 4, "x", 0.0)
    me, _ = b.submit_limit(BUY, 99, 1, "me", 1.0)
    c, _ = b.submit_limit(BUY, 99, 2, "y", 2.0)
    assert b.queue_ahead(me) == 4
    b.cancel(a)
    assert b.queue_ahead(me) == 0 and b.qty_at(BUY, 99) == 3
    b.cancel(me)
    b.cancel(c)
    assert b.best_bid is None


def test_ioc_respects_limit():
    b = OrderBook()
    b.submit_limit(SELL, 100, 1, "a", 0.0)
    b.submit_limit(SELL, 103, 1, "b", 0.0)
    fills = b.submit_ioc(BUY, 101, 10, "s", 1.0)
    assert sum(f.qty for f in fills) == 1 and b.best_ask == 103
    assert b.best_bid is None          # IOC never rests
