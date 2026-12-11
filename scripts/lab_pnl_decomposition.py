"""Lab (modules 05, 08, 14): where does a market maker's P&L come from?

For fills i (side s_i = +1 buy / -1 sell, qty q_i, price p_i, time t_i),
with m_t the mid price and T the end of the session, the exact identity

  P&L = sum_i s_i q_i (m_T - p_i)
      = sum_i s_i q_i (m_{t_i} - p_i)            [1] spread capture   (>0)
      + sum_i s_i q_i (m_{t_i+h} - m_{t_i})      [2] adverse selection (<0 usually)
      + sum_i s_i q_i (m_T - m_{t_i+h})          [3] inventory / position P&L

holds for any horizon h. This is the most useful diagnostic in market
making: [1] says how much you charge, [2] how much the people you trade
with know, [3] what your leftover inventory did.

Run:  python scripts/lab_pnl_decomposition.py
"""
from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from hftlab import GLFT, JoinBest, Simulation  # noqa: E402
from hftlab.calibrate import calibrate_from_sim  # noqa: E402


def decompose(sim: Simulation, h: float = 1.0) -> dict:
    T = sim.p.session_seconds
    m_T = sim.book.mid()
    out = {"capture": 0.0, "adverse": 0.0, "inventory": 0.0}
    for (t, side, price, qty, maker, m_t) in sim.fills_for_decomposition():
        m_h = sim._mid_at(min(t + h, T))
        out["capture"] += side * qty * (m_t - price)
        out["adverse"] += side * qty * (m_h - m_t)
        out["inventory"] += side * qty * (m_T - m_h)
    out["total"] = sum(out.values())
    out["check"] = sim.cash + sim.inv * m_T
    return out


def main() -> None:
    c = calibrate_from_sim()
    strategies = [JoinBest(),
                  GLFT(0.05, c["sigma"], c["A"], c["k"], source="mid"),
                  GLFT(0.05, c["sigma"], c["A"], c["k"], source="ref")]
    print(f"{'strategy':22s} {'contracts':>9s} {'[1] capture':>12s} "
          f"{'[2] adverse':>12s} {'[3] inventory':>14s} {'= P&L ticks':>12s} {'fees R$':>8s}")
    for strat in strategies:
        tot = {"capture": 0, "adverse": 0, "inventory": 0, "total": 0, "check": 0}
        contracts = fees = 0
        for seed in range(2000, 2008):
            sim = Simulation(strat, seed=seed)
            r = sim.run()
            d = decompose(sim)
            for k in tot:
                tot[k] += d[k]
            contracts += r.contracts
            fees += r.fees
        assert abs(tot["total"] - tot["check"]) < 1e-6, "identity violated"
        n = 8
        print(f"{strat.name:22s} {contracts / n:9.0f} {tot['capture'] / n:12.1f} "
              f"{tot['adverse'] / n:12.1f} {tot['inventory'] / n:14.1f} "
              f"{tot['total'] / n:12.1f} {fees / n:8.1f}")
    print("\n(per 30-minute session, averaged over 8 sessions; h = 1 s; "
          "1 tick = R$1 for WIN)")


if __name__ == "__main__":
    main()
