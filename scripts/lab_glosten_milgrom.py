"""Lab (module 04): the Glosten-Milgrom (1985) sequential trade model.

The asset is worth V_H or V_L. Each period one trader arrives:
  * with prob mu an INFORMED trader: buys if V = V_H, sells if V = V_L
  * with prob 1-mu a NOISE trader: buys or sells with prob 1/2
A competitive, risk-neutral market maker quotes
    ask = E[V | next order is a buy],  bid = E[V | next order is a sell]
and updates her belief pi = P(V = V_H) by Bayes' rule after every trade.

Run:  python scripts/lab_glosten_milgrom.py
Things to observe:
  1. the spread is proportional to mu (the share of informed traders);
  2. the spread shrinks as trades reveal information (pi -> 0 or 1);
  3. the market maker loses to informed traders and wins from noise
     traders -- on average exactly zero (zero-profit condition).
"""
from __future__ import annotations

import random


def quotes(pi: float, mu: float, vl: float, vh: float) -> tuple[float, float]:
    pb_h, pb_l = mu + (1 - mu) / 2, (1 - mu) / 2          # P(buy | V)
    ps_h, ps_l = (1 - mu) / 2, mu + (1 - mu) / 2          # P(sell | V)
    pi_buy = pi * pb_h / (pi * pb_h + (1 - pi) * pb_l)
    pi_sell = pi * ps_h / (pi * ps_h + (1 - pi) * ps_l)
    ask = vl + (vh - vl) * pi_buy
    bid = vl + (vh - vl) * pi_sell
    return bid, ask


def simulate(mu: float, n: int, rng: random.Random, vl=100.0, vh=101.0):
    v_high = rng.random() < 0.5
    v = vh if v_high else vl
    pi = 0.5
    pnl_vs_informed = pnl_vs_noise = 0.0
    path = []
    for i in range(n):
        bid, ask = quotes(pi, mu, vl, vh)
        path.append((i, bid, ask, pi))
        informed = rng.random() < mu
        buy = v_high if informed else rng.random() < 0.5
        price = ask if buy else bid
        mm_pnl = (price - v) if buy else (v - price)       # MM takes other side
        if informed:
            pnl_vs_informed += mm_pnl
        else:
            pnl_vs_noise += mm_pnl
        b_, a_ = bid, ask
        pi = (a_ - vl) / (vh - vl) if buy else (b_ - vl) / (vh - vl)
    return path, pnl_vs_informed, pnl_vs_noise, v


def main() -> None:
    rng = random.Random(7)
    print("Initial spread as a function of mu (pi = 1/2, V_H - V_L = 1):")
    for mu in (0.05, 0.1, 0.2, 0.4, 0.8):
        b, a = quotes(0.5, mu, 100.0, 101.0)
        print(f"  mu={mu:.2f}  bid={b:.3f} ask={a:.3f} spread={a - b:.3f}")

    print("\nOne path with mu = 0.2 (spread narrows as the MM learns):")
    path, _, _, v = simulate(0.2, 40, rng)
    for i, b, a, pi in path[::5]:
        print(f"  trade {i:2d}: pi={pi:.3f} bid={b:.3f} ask={a:.3f} spread={a - b:.3f}")
    print(f"  (true value was {v})")

    print("\nAverage MM P&L over 20,000 markets of 30 trades, mu = 0.2:")
    tot_i = tot_n = 0.0
    N = 20_000
    for _ in range(N):
        _, pi_, pn_, _ = simulate(0.2, 30, rng)
        tot_i += pi_
        tot_n += pn_
    print(f"  vs informed: {tot_i / N:+.4f}   vs noise: {tot_n / N:+.4f}   "
          f"total: {(tot_i + tot_n) / N:+.4f}  (theory: 0)")


if __name__ == "__main__":
    main()
