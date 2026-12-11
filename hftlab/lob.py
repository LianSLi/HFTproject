"""A limit order book (LOB) with price-time priority.

This is the data structure every exchange runs at its core -- B3's PUMA
matching engine included. Prices are integers measured in *ticks* (the
minimum price increment). For the mini-index future (WIN) one tick is
5 index points, worth R$1.00 per contract.

Rules implemented (the same rules B3 uses for its continuous session):
  * Price priority: a better price always trades first
    (higher bids, lower asks).
  * Time priority: at the same price, the order that arrived first
    trades first (FIFO queue per price level).
  * A marketable order (one that crosses the spread) trades immediately
    against resting orders at the *resting* order's price.
"""
from __future__ import annotations

import heapq
from collections import deque
from dataclasses import dataclass

BUY = 1
SELL = -1


@dataclass(slots=True)
class Order:
    oid: int
    side: int      # BUY (+1) or SELL (-1)
    price: int     # in ticks
    qty: int       # remaining quantity (contracts)
    owner: str
    t: float       # arrival time at the exchange (seconds)


@dataclass(slots=True)
class Fill:
    t: float
    price: int
    qty: int
    aggressor_side: int   # side of the taker (the order that crossed)
    maker_oid: int
    maker_owner: str
    taker_oid: int
    taker_owner: str


class OrderBook:
    def __init__(self) -> None:
        self._levels: dict[int, dict[int, deque[Order]]] = {BUY: {}, SELL: {}}
        self._level_qty: dict[int, dict[int, int]] = {BUY: {}, SELL: {}}
        # Heaps of prices for O(log n) best-price lookup (lazy deletion).
        # Bids are stored negated so both heaps are min-heaps.
        self._heaps: dict[int, list[int]] = {BUY: [], SELL: []}
        self.orders: dict[int, Order] = {}
        self._next_oid = 1

    # ------------------------------------------------------------------ ids
    def new_oid(self) -> int:
        oid = self._next_oid
        self._next_oid += 1
        return oid

    # -------------------------------------------------------------- queries
    def best(self, side: int) -> int | None:
        heap = self._heaps[side]
        levels = self._levels[side]
        while heap:
            p = -heap[0] if side == BUY else heap[0]
            if p in levels:
                return p
            heapq.heappop(heap)
        return None

    @property
    def best_bid(self) -> int | None:
        return self.best(BUY)

    @property
    def best_ask(self) -> int | None:
        return self.best(SELL)

    def qty_at(self, side: int, price: int | None) -> int:
        if price is None:
            return 0
        return self._level_qty[side].get(price, 0)

    def mid(self) -> float | None:
        b, a = self.best_bid, self.best_ask
        if b is None or a is None:
            return None
        return 0.5 * (b + a)

    def depth(self, side: int, n_levels: int = 5) -> list[tuple[int, int]]:
        """Top `n_levels` (price, total qty), best first."""
        prices = self._level_qty[side].keys()
        if side == BUY:
            top = heapq.nlargest(n_levels, prices)
        else:
            top = heapq.nsmallest(n_levels, prices)
        return [(p, self._level_qty[side][p]) for p in top]

    def queue_ahead(self, oid: int) -> int:
        """Contracts ahead of order `oid` in its price level's FIFO queue."""
        o = self.orders[oid]
        ahead = 0
        for other in self._levels[o.side][o.price]:
            if other.oid == oid:
                return ahead
            ahead += other.qty
        raise KeyError(oid)

    # ------------------------------------------------------------- actions
    def submit_limit(self, side: int, price: int, qty: int, owner: str,
                     t: float, oid: int | None = None,
                     post_only: bool = False) -> tuple[int | None, list[Fill]]:
        """Submit a limit order. Returns (oid if resting else None, fills).

        post_only: reject (return (None, [])) if the order would cross,
        i.e. guarantee we only ever *provide* liquidity.
        """
        if oid is None:
            oid = self.new_oid()
        if post_only and self._crosses(side, price):
            return None, []
        fills, remaining = self._match(side, qty, price, oid, owner, t)
        if remaining > 0:
            self._rest(Order(oid, side, price, remaining, owner, t))
            return oid, fills
        return None, fills

    def submit_ioc(self, side: int, limit_price: int, qty: int, owner: str,
                   t: float) -> list[Fill]:
        """Immediate-or-cancel: trade what is available up to limit_price."""
        fills, _ = self._match(side, qty, limit_price, self.new_oid(), owner, t)
        return fills

    def submit_market(self, side: int, qty: int, owner: str, t: float,
                      oid: int | None = None) -> list[Fill]:
        if oid is None:
            oid = self.new_oid()
        fills, _ = self._match(side, qty, None, oid, owner, t)
        return fills

    def cancel(self, oid: int) -> Order | None:
        o = self.orders.pop(oid, None)
        if o is None:
            return None
        q = self._levels[o.side][o.price]
        q.remove(o)
        self._dec_level(o.side, o.price, o.qty, q)
        return o

    # ------------------------------------------------------------ internals
    def _crosses(self, side: int, price: int) -> bool:
        if side == BUY:
            a = self.best_ask
            return a is not None and price >= a
        b = self.best_bid
        return b is not None and price <= b

    def _rest(self, o: Order) -> None:
        levels = self._levels[o.side]
        if o.price not in levels:
            levels[o.price] = deque()
            self._level_qty[o.side][o.price] = 0
            heapq.heappush(self._heaps[o.side],
                           -o.price if o.side == BUY else o.price)
        levels[o.price].append(o)
        self._level_qty[o.side][o.price] += o.qty
        self.orders[o.oid] = o

    def _dec_level(self, side: int, price: int, qty: int, q: deque) -> None:
        self._level_qty[side][price] -= qty
        if not q:
            del self._levels[side][price]
            del self._level_qty[side][price]

    def _match(self, side: int, qty: int, limit: int | None, oid: int,
               owner: str, t: float) -> tuple[list[Fill], int]:
        fills: list[Fill] = []
        opp = -side
        while qty > 0:
            best = self.best(opp)
            if best is None:
                break
            if limit is not None:
                if side == BUY and best > limit:
                    break
                if side == SELL and best < limit:
                    break
            q = self._levels[opp][best]
            while qty > 0 and q:
                maker = q[0]
                traded = min(qty, maker.qty)
                maker.qty -= traded
                qty -= traded
                fills.append(Fill(t, best, traded, side, maker.oid,
                                  maker.owner, oid, owner))
                self._level_qty[opp][best] -= traded
                if maker.qty == 0:
                    q.popleft()
                    del self.orders[maker.oid]
            if not q:
                del self._levels[opp][best]
                del self._level_qty[opp][best]
        return fills, qty
