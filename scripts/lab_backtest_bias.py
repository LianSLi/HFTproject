"""Lab (module 12): how a naive backtest lies about market making.

We take the same simulated markets and evaluate the naive "join the best
bid and ask" strategy two ways:

  TRUE  : the agent's orders really sit at the BACK of the FIFO queue inside
          the simulator, with latency (what would really happen).
  NAIVE : replay the recorded trades of a market WITHOUT the agent and assume
          we are filled whenever a market order trades at our price
          ("touch = fill"), with zero latency. This is the most common
          backtest written by beginners.

Run:  python scripts/lab_backtest_bias.py
"""
from __future__ import annotations

import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from hftlab import BUY, SELL, AgentConfig, JoinBest, Simulation  # noqa: E402


def naive_touch_fill(seed: int, max_pos: int = 5, fee: float = 0.25):
    sim = Simulation(None, seed=seed, record_trades=True)
    sim.run()
    inv, cash, contracts = 0, 0.0, 0
    for (t, side, price, qty, mid_before) in sim.trades:
        if mid_before is None or t > sim.p.session_seconds - 30:
            continue
        if side == SELL and inv < max_pos:        # a sell MO hits the bid: we buy
            px = mid_before - 0.5
            inv += 1; cash -= px; contracts += 1
        elif side == BUY and inv > -max_pos:      # a buy MO lifts the ask: we sell
            px = mid_before + 0.5
            inv -= 1; cash += px; contracts += 1
    mid_end = sim.book.mid()
    gross = cash + inv * mid_end - abs(inv) * 0.5   # flatten paying half-spread
    contracts += abs(inv)
    return gross - fee * contracts, contracts


def main() -> None:
    seeds = range(3000, 3012)
    naive = [naive_touch_fill(s) for s in seeds]
    true = [Simulation(JoinBest(), agent=AgentConfig(), seed=s).run() for s in seeds]
    nv = np.array([x[0] for x in naive]); nc = np.mean([x[1] for x in naive])
    tv = np.array([r.net for r in true]); tc = np.mean([r.contracts for r in true])
    print("join_best, 12 sessions of 30 min, fees R$0.25/side\n")
    print(f"{'backtest':38s} {'net R$/session':>16s} {'contracts':>10s}")
    print(f"{'NAIVE replay (touch = fill, no latency)':38s} "
          f"{nv.mean():10.1f} ± {nv.std(ddof=1)/np.sqrt(len(nv)):4.1f} {nc:10.0f}")
    print(f"{'TRUE (back of queue, 0.5 ms latency)':38s} "
          f"{tv.mean():10.1f} ± {tv.std(ddof=1)/np.sqrt(len(tv)):4.1f} {tc:10.0f}")
    print("\nThe naive backtest is filled on trades that would really have been "
          "absorbed by the orders AHEAD of you in the queue -- mostly the benign "
          "ones -- and it is never filled 'late'. Same market, same strategy, "
          "opposite conclusion.")


if __name__ == "__main__":
    main()
