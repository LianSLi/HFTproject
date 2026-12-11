"""Event-driven market simulator with latency (see course modules 06, 12, 13).

The world:
  * A hidden *fundamental value* V_t (in ticks) moves as Brownian motion
    plus occasional jumps ("news"). Think of it as the price implied by the
    lead market -- for WIN that would be the full-size IND future, the S&P
    futures, the dollar, ... whatever moves first.
  * Background liquidity providers post limit orders around V.
  * Noise traders send random market orders (uninformed flow -- the flow a
    market maker earns the spread from).
  * Snipers watch V. When a resting quote becomes stale (an ask below V,
    a bid above V, by more than `sniper_edge` ticks) they race to hit it,
    after a random reaction delay. This creates *adverse selection*.
  * Our agent runs a Strategy. It sees the market through a feed delay and
    its orders reach the exchange after an order delay. Its orders sit in
    the same FIFO queues as everyone else's, so queue position is exact.

Everything is in ticks and seconds. Nothing here is calibrated to real B3
data -- the parameters are chosen so the *mechanisms* are visible. Use
real data (module 12) before believing any number.
"""
from __future__ import annotations

import heapq
import math
import random
from dataclasses import dataclass, field

import numpy as np

from .lob import BUY, SELL, Fill, OrderBook
from .strategies import Context, Snapshot, Strategy

# event types
EV_LP, EV_BG_CANCEL, EV_NOISE_MO, EV_FUND, EV_JUMP, EV_SNIPE = range(6)
EV_AGENT_WAKE, EV_AGENT_ARRIVE, EV_AGENT_NOTICE, EV_TIMER, EV_END = range(6, 11)


@dataclass
class MarketParams:
    session_seconds: float = 1800.0   # 30-minute session
    start_ticks: int = 26_000         # 130,000 index points / 5
    sigma: float = 0.35               # diffusion vol of V, ticks/sqrt(s)
    fund_dt: float = 0.1              # V update step (s)
    jump_rate: float = 1 / 30         # jumps per second
    jump_mean: float = 2.0            # mean |jump| in ticks (exponential)
    lp_rate: float = 10.0             # background limit orders/s per side
    lp_offset: float = 0.0            # bg quotes at floor(V-off) / ceil(V+off)
    lp_depth_p: float = 0.45          # geometric: distance (ticks) beyond touch
    lp_size_mean: float = 3.0
    lp_lifetime: float = 6.0          # mean seconds before a bg order is pulled
    noise_mo_rate: float = 1.2        # uninformed market orders per second
    noise_mo_size_mean: float = 2.0
    sniper_edge: float = 0.6          # mispricing (ticks) needed to snipe
    sniper_base_latency: float = 0.0008   # seconds
    sniper_jitter: float = 0.0015         # + exponential with this mean
    sniper_max_qty: int = 60


@dataclass
class AgentConfig:
    feed_latency: float = 0.0005      # exchange -> strategy (s)
    order_latency: float = 0.0005     # strategy -> exchange (s)
    quote_size: int = 1
    max_position: int = 5
    flatten_before_end: float = 30.0  # stop quoting & flatten this early
    timer_interval: float = 0.5
    fee_per_side: float = 0.25        # R$ per contract per side
    tick_value: float = 1.0           # R$ per tick (WIN)


@dataclass
class AgentOrder:
    oid: int
    side: int
    price: int | None     # None for market orders
    qty: int
    status: str           # 'pending_new' | 'pending_cancel' | 'market'


@dataclass
class SessionResult:
    pnl_ticks: float                  # trading P&L before fees, in ticks
    fees: float                       # R$
    net: float                        # R$ after fees
    contracts: int
    maker_contracts: int
    taker_contracts: int
    final_inventory: int
    max_abs_inventory: int
    mean_abs_inventory: float
    markout_1s: float                 # avg ticks/contract, maker fills
    markout_10s: float
    spread_capture: float             # avg ticks/contract vs mid at fill
    fills: list = field(default_factory=list, repr=False)


class Simulation:
    def __init__(self, strategy: Strategy | None, params: MarketParams | None = None,
                 agent: AgentConfig | None = None, seed: int = 0,
                 record_trades: bool = False):
        self.p = params or MarketParams()
        self.a = agent or AgentConfig()
        self.strategy = strategy
        self.rnd = random.Random(seed)
        self.book = OrderBook()
        self.t = 0.0
        self.V = float(self.p.start_ticks)
        self._q: list = []
        self._seq = 0
        self._snipe_pending = {BUY: False, SELL: False}
        self._last_top = None
        # agent state ---------------------------------------------------
        self.inv = 0                    # true inventory (exchange view)
        self.cash = 0.0                 # in ticks
        self.contracts = 0
        self.maker_contracts = 0
        self.taker_contracts = 0
        self.agent_fills: list[tuple] = []   # (t, side, price, qty, maker, mid)
        self.believed_inv = 0
        self.working: dict[int, AgentOrder] = {}
        # recording -----------------------------------------------------
        n = int(self.p.session_seconds / self.p.fund_dt) + 2
        self.sample_t = np.zeros(n)
        self.sample_mid = np.zeros(n)
        self.sample_V = np.zeros(n)
        self.sample_inv = np.zeros(n)
        self.sample_bid = np.zeros(n)     # best bid / ask and their sizes
        self.sample_ask = np.zeros(n)
        self.sample_bq = np.zeros(n)
        self.sample_aq = np.zeros(n)
        self._ns = 0
        self.record_trades = record_trades
        self.trades: list[tuple] = []   # (t, aggressor_side, price, qty, mid_before)

    # ----------------------------------------------------------- scheduling
    def _push(self, t: float, ev: int, payload=None) -> None:
        self._seq += 1
        heapq.heappush(self._q, (t, self._seq, ev, payload))

    def _exp(self, rate: float) -> float:
        return self.rnd.expovariate(rate)

    def _geom(self, mean: float) -> int:
        """Geometric on {1,2,...} with the given mean."""
        p = 1.0 / mean
        u = 1.0 - self.rnd.random()
        return 1 + int(math.log(u) / math.log(1.0 - p)) if p < 1 else 1

    # ------------------------------------------------------------ main loop
    def run(self) -> SessionResult:
        p = self.p
        T = p.session_seconds
        self._seed_book()
        self._push(self._exp(2 * p.lp_rate), EV_LP)
        self._push(self._exp(p.noise_mo_rate), EV_NOISE_MO)
        self._push(p.fund_dt, EV_FUND)
        self._push(self._exp(p.jump_rate), EV_JUMP)
        if self.strategy is not None:
            self._push(self.a.timer_interval, EV_TIMER)
        self._push(T, EV_END)
        self._sample()

        while self._q:
            t, _, ev, payload = heapq.heappop(self._q)
            self.t = t
            if ev == EV_END:
                break
            if ev == EV_LP:
                self._on_lp()
                self._push(t + self._exp(2 * p.lp_rate), EV_LP)
            elif ev == EV_BG_CANCEL:
                self.book.cancel(payload)
            elif ev == EV_NOISE_MO:
                side = BUY if self.rnd.random() < 0.5 else SELL
                self._trade(lambda: self.book.submit_market(
                    side, self._geom(p.noise_mo_size_mean), "noise", t))
                self._push(t + self._exp(p.noise_mo_rate), EV_NOISE_MO)
            elif ev == EV_FUND:
                self.V += p.sigma * math.sqrt(p.fund_dt) * self.rnd.gauss(0.0, 1.0)
                self._sample()
                self._after_V_change()
                self._push(t + p.fund_dt, EV_FUND)
            elif ev == EV_JUMP:
                sgn = 1 if self.rnd.random() < 0.5 else -1
                self.V += sgn * self.rnd.expovariate(1.0 / p.jump_mean)
                self._after_V_change()
                self._push(t + self._exp(p.jump_rate), EV_JUMP)
            elif ev == EV_SNIPE:
                self._snipe(payload)
            elif ev == EV_AGENT_WAKE:
                self._agent_decide(payload)
            elif ev == EV_AGENT_ARRIVE:
                self._agent_arrive(payload)
            elif ev == EV_AGENT_NOTICE:
                self._agent_notice(payload)
            elif ev == EV_TIMER:
                self._trigger_agent(force=True)
                self._push(t + self.a.timer_interval, EV_TIMER)
            self._check_top()
        return self._result()

    # ------------------------------------------------------ background flow
    def _seed_book(self) -> None:
        for _ in range(int(4 * self.p.lp_rate * self.p.lp_lifetime)):
            self._on_lp()

    def _on_lp(self) -> None:
        p = self.p
        side = BUY if self.rnd.random() < 0.5 else SELL
        k = self._geom(1.0 / p.lp_depth_p) - 1          # 0, 1, 2, ...
        if side == BUY:
            price = math.floor(self.V - p.lp_offset) - k
        else:
            price = math.ceil(self.V + p.lp_offset) + k
        qty = self._geom(p.lp_size_mean)
        mid_before = self.book.mid()
        oid, fills = self.book.submit_limit(side, price, qty, "lp", self.t)
        self._handle_fills(fills, mid_before)
        if oid is not None:
            self._push(self.t + self._exp(1.0 / p.lp_lifetime), EV_BG_CANCEL, oid)

    def _after_V_change(self) -> None:
        self._maybe_snipe()
        self._trigger_agent(force=True)   # the lead-market price moved

    def _maybe_snipe(self) -> None:
        p = self.p
        for side in (BUY, SELL):
            if self._snipe_pending[side]:
                continue
            if side == BUY:
                a = self.book.best_ask
                stale = a is not None and a < self.V - p.sniper_edge
            else:
                b = self.book.best_bid
                stale = b is not None and b > self.V + p.sniper_edge
            if stale:
                self._snipe_pending[side] = True
                delay = p.sniper_base_latency + self.rnd.expovariate(1.0 / p.sniper_jitter)
                self._push(self.t + delay, EV_SNIPE, side)

    def _snipe(self, side: int) -> None:
        p = self.p
        self._snipe_pending[side] = False
        if side == BUY:
            limit = math.ceil(self.V - p.sniper_edge) - 1
        else:
            limit = math.floor(self.V + p.sniper_edge) + 1
        self._trade(lambda: self.book.submit_ioc(side, limit, p.sniper_max_qty,
                                                 "sniper", self.t))

    def _trade(self, fn) -> None:
        mid_before = self.book.mid()
        fills = fn()
        if self.record_trades and fills:
            tot = sum(f.qty for f in fills)
            last = fills[-1].price
            self.trades.append((self.t, fills[0].aggressor_side, last, tot, mid_before))
        self._handle_fills(fills, mid_before)

    # ----------------------------------------------------- agent: plumbing
    def _check_top(self) -> None:
        b, a = self.book.best_bid, self.book.best_ask
        top = (b, self.book.qty_at(BUY, b), a, self.book.qty_at(SELL, a))
        if top != self._last_top:
            self._last_top = top
            self._trigger_agent()

    def _top_ex_agent(self, side: int) -> tuple[int | None, int]:
        """Best price & size on `side` EXCLUDING the agent's own orders.

        Fair value must be computed from *other* participants' quotes:
        if your own order moves the mid you use to price that order, the
        strategy chases its own tail (quote inside -> mid moves -> re-quote
        -> mid moves back -> ...). Real quoting engines do the same.
        """
        mine: dict[int, int] = {}
        for o in self.working.values():
            if o.side == side and o.oid in self.book.orders:
                rest = self.book.orders[o.oid]
                mine[rest.price] = mine.get(rest.price, 0) + rest.qty
        for price, qty in self.book.depth(side, len(mine) + 1):
            left = qty - mine.get(price, 0)
            if left > 0:
                return price, left
        return None, 0

    def _trigger_agent(self, force: bool = False) -> None:
        if self.strategy is None:
            return
        b, bq = self._top_ex_agent(BUY)
        a, aq = self._top_ex_agent(SELL)
        snap = Snapshot(self.t, b, bq, a, aq, self.V)
        self._push(self.t + self.a.feed_latency, EV_AGENT_WAKE, snap)

    def _handle_fills(self, fills: list[Fill], mid: float | None) -> None:
        """Book-keeping for the agent's fills. `mid` = mid just before the trade."""
        if not fills:
            return
        for f in fills:
            if f.maker_owner == "agent":
                side = -f.aggressor_side
                maker, oid = True, f.maker_oid
            elif f.taker_owner == "agent":
                side = f.aggressor_side
                maker, oid = False, f.taker_oid
            else:
                continue
            self.inv += side * f.qty
            self.cash -= side * f.qty * f.price
            self.contracts += f.qty
            if maker:
                self.maker_contracts += f.qty
            else:
                self.taker_contracts += f.qty
            self.agent_fills.append((self.t, side, f.price, f.qty, maker,
                                     mid if mid is not None else f.price))
            self._push(self.t + self.a.feed_latency, EV_AGENT_NOTICE,
                       ("fill", oid, side, f.qty))

    # ------------------------------------------------- agent: order manager
    def _agent_decide(self, snap: Snapshot) -> None:
        a = self.a
        t_stop = self.p.session_seconds - a.flatten_before_end
        if self.t >= t_stop:
            want_bid = want_ask = None
            self._flatten()
        else:
            ctx = Context(self.t, t_stop, self.believed_inv)
            want_bid, want_ask = self.strategy.quotes(snap, ctx)
            # risk layer: hard position limit
            if self.believed_inv + a.quote_size > a.max_position:
                want_bid = None
            if self.believed_inv - a.quote_size < -a.max_position:
                want_ask = None
        for side, want in ((BUY, want_bid), (SELL, want_ask)):
            active = [o for o in self.working.values()
                      if o.side == side and o.status == "pending_new"]
            keep = None
            for o in active:
                if want is not None and keep is None and o.price == want:
                    keep = o
                else:
                    o.status = "pending_cancel"
                    self._push(self.t + a.order_latency, EV_AGENT_ARRIVE,
                               ("cancel", o.oid))
            if want is not None and keep is None:
                oid = self.book.new_oid()
                self.working[oid] = AgentOrder(oid, side, want, a.quote_size,
                                               "pending_new")
                self._push(self.t + a.order_latency, EV_AGENT_ARRIVE,
                           ("new", oid, side, want, a.quote_size))

    def _flatten(self) -> None:
        pending = sum(o.side * o.qty for o in self.working.values()
                      if o.status == "market")
        need = -(self.believed_inv + pending)
        if need != 0:
            oid = self.book.new_oid()
            side = BUY if need > 0 else SELL
            self.working[oid] = AgentOrder(oid, side, None, abs(need), "market")
            self._push(self.t + self.a.order_latency, EV_AGENT_ARRIVE,
                       ("market", oid, side, abs(need)))

    def _agent_arrive(self, msg) -> None:
        kind = msg[0]
        if kind == "new":
            _, oid, side, price, qty = msg
            rest, fills = self.book.submit_limit(side, price, qty, "agent",
                                                 self.t, oid=oid, post_only=True)
            self._handle_fills(fills, None)
            if rest is None and not fills:   # rejected by post-only
                self._push(self.t + self.a.feed_latency, EV_AGENT_NOTICE,
                           ("gone", oid))
            else:
                self._maybe_snipe()          # a stale quote may have just arrived
        elif kind == "cancel":
            if self.book.cancel(msg[1]) is not None:
                self._push(self.t + self.a.feed_latency, EV_AGENT_NOTICE,
                           ("gone", msg[1]))
        elif kind == "market":
            _, oid, side, qty = msg
            self._trade(lambda: self.book.submit_market(side, qty, "agent",
                                                         self.t, oid=oid))
            # whatever didn't fill (empty book) is dropped
            self._push(self.t + self.a.feed_latency, EV_AGENT_NOTICE, ("gone", oid))

    def _agent_notice(self, msg) -> None:
        if msg[0] == "fill":
            _, oid, side, qty = msg
            self.believed_inv += side * qty
            o = self.working.get(oid)
            if o is not None:
                o.qty -= qty
                if o.qty <= 0:
                    del self.working[oid]
        else:   # gone: cancelled, rejected, or market order finished
            self.working.pop(msg[1], None)
        self._trigger_agent()

    # ------------------------------------------------------------ recording
    def _sample(self) -> None:
        if self._ns >= len(self.sample_t):
            return
        m = self.book.mid()
        self.sample_t[self._ns] = self.t
        self.sample_mid[self._ns] = m if m is not None else self.V
        self.sample_V[self._ns] = self.V
        self.sample_inv[self._ns] = self.inv
        b, a = self.book.best_bid, self.book.best_ask
        self.sample_bid[self._ns] = b if b is not None else np.nan
        self.sample_ask[self._ns] = a if a is not None else np.nan
        self.sample_bq[self._ns] = self.book.qty_at(BUY, b)
        self.sample_aq[self._ns] = self.book.qty_at(SELL, a)
        self._ns += 1

    def fills_for_decomposition(self) -> list[tuple]:
        """Agent fills as (t, side, price, qty, is_maker, mid_before_fill)."""
        return list(self.agent_fills)

    def _mid_at(self, t: float) -> float:
        i = int(np.searchsorted(self.sample_t[:self._ns], t, side="right")) - 1
        return float(self.sample_mid[max(i, 0)])

    def _result(self) -> SessionResult:
        mid = self.book.mid() or self.V
        pnl = self.cash + self.inv * mid
        fees = self.contracts * self.a.fee_per_side
        net = pnl * self.a.tick_value - fees
        mk1, mk10, cap, wsum = 0.0, 0.0, 0.0, 0
        for (t, side, price, qty, maker, m) in self.agent_fills:
            cap += side * (m - price) * qty
            if maker:
                mk1 += side * (self._mid_at(t + 1.0) - price) * qty
                mk10 += side * (self._mid_at(t + 10.0) - price) * qty
                wsum += qty
        inv = self.sample_inv[:self._ns]
        return SessionResult(
            pnl_ticks=pnl, fees=fees, net=net, contracts=self.contracts,
            maker_contracts=self.maker_contracts,
            taker_contracts=self.taker_contracts, final_inventory=self.inv,
            max_abs_inventory=int(np.max(np.abs(inv))) if len(inv) else 0,
            mean_abs_inventory=float(np.mean(np.abs(inv))) if len(inv) else 0.0,
            markout_1s=mk1 / wsum if wsum else float("nan"),
            markout_10s=mk10 / wsum if wsum else float("nan"),
            spread_capture=cap / self.contracts if self.contracts else float("nan"),
            fills=self.agent_fills,
        )
