"""Market-making strategies (see course module 08).

A strategy only decides *where it wants to be quoted*. The simulator's
order manager turns that wish into new/cancel messages, subject to latency
-- exactly the split real trading systems use (strategy -> quoter -> gateway).

Units: prices in ticks, time in seconds, inventory in contracts.
"""
from __future__ import annotations

import math
from dataclasses import dataclass

from .signals import weighted_mid


@dataclass(slots=True)
class Snapshot:
    """What the strategy sees -- already delayed by the feed latency."""
    t_exchange: float      # when this state existed at the exchange
    bid: int | None
    bid_qty: int
    ask: int | None
    ask_qty: int
    ref: float             # lead-market reference price (see sim.py)


@dataclass(slots=True)
class Context:
    t: float               # now (strategy's clock)
    t_end: float           # end of session
    inventory: int         # inventory as the strategy believes it to be


Quote = tuple[int | None, int | None]   # (bid price, ask price); None = don't quote


class Strategy:
    name = "base"

    def quotes(self, snap: Snapshot, ctx: Context) -> Quote:
        raise NotImplementedError

    # helpers -------------------------------------------------------------
    @staticmethod
    def fair_value(snap: Snapshot, source: str) -> float | None:
        if snap.bid is None or snap.ask is None:
            return None
        if source == "mid":
            return 0.5 * (snap.bid + snap.ask)
        if source == "wmid":
            return weighted_mid(snap.bid, snap.ask, snap.bid_qty, snap.ask_qty)
        if source == "ref":
            return snap.ref
        raise ValueError(source)

    @staticmethod
    def round_post_only(bid: float, ask: float, snap: Snapshot) -> Quote:
        """Round to the tick grid *away* from fair value, never cross the book."""
        b = math.floor(bid + 1e-9)
        a = math.ceil(ask - 1e-9)
        if snap.ask is not None:
            b = min(b, snap.ask - 1)
        if snap.bid is not None:
            a = max(a, snap.bid + 1)
        if a <= b:
            a = b + 1
        return b, a


class JoinBest(Strategy):
    """Naive market maker: always join the best bid and best ask.

    No fair-value model, no inventory control (only the hard position
    limit enforced by the risk layer). This is what most people imagine
    "market making" is. Module 08 explains why it bleeds.
    """
    name = "join_best"

    def quotes(self, snap: Snapshot, ctx: Context) -> Quote:
        return snap.bid, snap.ask


class AvellanedaStoikov(Strategy):
    """Avellaneda & Stoikov (2008), finite horizon tau.

    reservation price  r = s - q * gamma * sigma^2 * tau
    total spread       2*delta = gamma*sigma^2*tau + (2/gamma) ln(1 + gamma/k)

    The original paper uses tau = T - t (time to end of session). In
    practice people use a rolling fixed horizon; set `tau` to a number of
    seconds to do that, or tau=None to use the time left in the session.
    """
    def __init__(self, gamma: float, sigma: float, k: float,
                 tau: float | None = 30.0, source: str = "mid"):
        self.gamma, self.sigma, self.k, self.tau, self.source = (
            gamma, sigma, k, tau, source)
        self.name = f"avellaneda_stoikov[{source}]"

    def quotes(self, snap: Snapshot, ctx: Context) -> Quote:
        s = self.fair_value(snap, self.source)
        if s is None:
            return None, None
        tau = self.tau if self.tau is not None else max(ctx.t_end - ctx.t, 0.0)
        g, sig2 = self.gamma, self.sigma ** 2
        r = s - ctx.inventory * g * sig2 * tau
        half = 0.5 * g * sig2 * tau + (1.0 / g) * math.log1p(g / self.k)
        return self.round_post_only(r - half, r + half, snap)


class GLFT(Strategy):
    """Gueant, Lehalle & Fernandez-Tapia (2013): the stationary
    (infinite-horizon) closed-form approximation. Fill intensity at
    distance delta from fair value is modeled as  A * exp(-k * delta).

        c1 = (1/gamma) * ln(1 + gamma/k)
        c2 = sqrt( gamma / (2 A k) * (1 + gamma/k)^(1 + k/gamma) )
        bid = s - c1 - sigma*c2*(q + 1/2)
        ask = s + c1 + sigma*c2*(1/2 - q)       (equivalently, skew = sigma*c2*q)

    Lower gamma -> tighter, less inventory-averse quotes.
    `source` picks the fair value: 'mid', 'wmid' (imbalance-weighted) or
    'ref' (the lead-market reference price -- an information edge).
    """
    def __init__(self, gamma: float, sigma: float, A: float, k: float,
                 source: str = "mid", extra_half_spread: float = 0.0):
        self.gamma, self.sigma, self.A, self.k = gamma, sigma, A, k
        self.source = source
        self.extra = extra_half_spread
        self.c1 = (1.0 / gamma) * math.log1p(gamma / k)
        self.c2 = math.sqrt(gamma / (2.0 * A * k)
                            * (1.0 + gamma / k) ** (1.0 + k / gamma))
        self.name = f"glft[{source}]"

    def quotes(self, snap: Snapshot, ctx: Context) -> Quote:
        s = self.fair_value(snap, self.source)
        if s is None:
            return None, None
        q = ctx.inventory
        skew = self.sigma * self.c2
        half = self.c1 + 0.5 * skew + self.extra
        bid = s - half - skew * q
        ask = s + half - skew * q
        return self.round_post_only(bid, ask, snap)
