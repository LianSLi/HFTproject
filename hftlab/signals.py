"""Short-horizon order-book signals (see course module 09).

All prices in ticks. These are the "hello world" signals of HFT:
  * mid price           -- the naive fair value
  * weighted mid        -- tilt toward the side with LESS size
  * imbalance           -- I = (Qb - Qa) / (Qb + Qa), in [-1, 1]
  * order flow imbalance (OFI, Cont-Kukanov-Stoikov 2014)
"""
from __future__ import annotations


def mid(bid: float, ask: float) -> float:
    return 0.5 * (bid + ask)


def imbalance(bid_qty: float, ask_qty: float) -> float:
    tot = bid_qty + ask_qty
    return 0.0 if tot <= 0 else (bid_qty - ask_qty) / tot


def weighted_mid(bid: float, ask: float, bid_qty: float, ask_qty: float) -> float:
    """Size-weighted mid ("microprice" in its simplest form).

    If the bid queue is much bigger than the ask queue, the next price move
    is more likely UP (the small ask queue is easier to consume), so fair
    value sits closer to the ask:  P = ask*w + bid*(1-w), w = Qb/(Qb+Qa).
    Stoikov (2018) refines this into a martingale "micro-price".
    """
    tot = bid_qty + ask_qty
    if tot <= 0:
        return mid(bid, ask)
    w = bid_qty / tot
    return ask * w + bid * (1.0 - w)


def ofi_increment(prev: tuple[float, float, float, float],
                  cur: tuple[float, float, float, float]) -> float:
    """One-step order flow imbalance e_n (Cont, Kukanov & Stoikov 2014).

    prev/cur = (bid_price, bid_qty, ask_price, ask_qty).
    Positive = net buying pressure at the top of the book. Summed over a
    window, OFI explains contemporaneous mid-price changes roughly
    linearly, with slope ~ 1/depth.
    """
    pb, qb, pa, qa = prev
    cb, cqb, ca, cqa = cur
    e = 0.0
    e += cqb if cb >= pb else 0.0
    e -= qb if cb <= pb else 0.0
    e -= cqa if ca <= pa else 0.0
    e += qa if ca >= pa else 0.0
    return e
