"""Lab (module 09): do order-book signals predict the next price move?

Runs a simulated session with no agent, then measures on 0.1 s snapshots:
  1. Queue imbalance I = (Qb - Qa)/(Qb + Qa) vs the next mid move.
  2. Order flow imbalance (OFI, Cont-Kukanov-Stoikov 2014) over 1 s vs the
     contemporaneous mid move -- linear, slope ~ 1/depth.
  3. Lead-lag: does the lead-market price (V) predict the book's mid?

Run:  python scripts/lab_signals.py
Then repeat the same analysis on REAL data (module 06/12 explain how).
"""
from __future__ import annotations

import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from hftlab.signals import ofi_increment  # noqa: E402
from hftlab.sim import MarketParams, Simulation  # noqa: E402


def collect(seeds=range(5), seconds=1800.0):
    cols = {k: [] for k in ("mid", "V", "bid", "ask", "bq", "aq")}
    for s in seeds:
        sim = Simulation(None, params=MarketParams(session_seconds=seconds), seed=s)
        sim.run()
        n = sim._ns
        cols["mid"].append(sim.sample_mid[:n]); cols["V"].append(sim.sample_V[:n])
        cols["bid"].append(sim.sample_bid[:n]); cols["ask"].append(sim.sample_ask[:n])
        cols["bq"].append(sim.sample_bq[:n]); cols["aq"].append(sim.sample_aq[:n])
    return cols


def main() -> None:
    cols = collect()
    step = 10                      # 10 x 0.1 s = 1 s horizon
    print("== 1. Queue imbalance -> next 1 s mid change (ticks) ==")
    I_all, dm_all = [], []
    for mid, bq, aq in zip(cols["mid"], cols["bq"], cols["aq"]):
        I = (bq - aq) / np.maximum(bq + aq, 1)
        I_all.append(I[:-step]); dm_all.append(mid[step:] - mid[:-step])
    I, dm = np.concatenate(I_all), np.concatenate(dm_all)
    qs = np.quantile(I, [0, .2, .4, .6, .8, 1])
    for lo, hi in zip(qs[:-1], qs[1:]):
        m = (I >= lo) & (I <= hi)
        print(f"  I in [{lo:+.2f},{hi:+.2f}]: mean next move {dm[m].mean():+.3f} "
              f"ticks  (n={m.sum()})")
    print(f"  corr(I, next move) = {np.corrcoef(I, dm)[0, 1]:+.3f}")

    print("\n== 2. OFI over 1 s vs contemporaneous mid change ==")
    X, Y, D = [], [], []
    for mid, b, a, bq, aq in zip(cols["mid"], cols["bid"], cols["ask"], cols["bq"], cols["aq"]):
        e = np.zeros(len(mid))
        for i in range(1, len(mid)):
            e[i] = ofi_increment((b[i-1], bq[i-1], a[i-1], aq[i-1]),
                                 (b[i], bq[i], a[i], aq[i]))
        for j in range(0, len(mid) - step, step):
            X.append(e[j+1:j+step+1].sum()); Y.append(mid[j+step] - mid[j])
            D.append(0.5 * (bq[j] + aq[j]))
    X, Y = np.array(X), np.array(Y)
    slope, icpt = np.polyfit(X, Y, 1)
    r2 = np.corrcoef(X, Y)[0, 1] ** 2
    print(f"  dMid = {icpt:+.3f} + {slope:.4f} * OFI    R^2 = {r2:.2f}")
    print(f"  average top-of-book depth = {np.mean(D):.1f} contracts; "
          f"1/(2*depth) = {1/(2*np.mean(D)):.4f}  (theory: slope ~ c/depth)")

    print("\n== 3. Lead-lag: past 1 s move of V -> next 1 s move of mid ==")
    xs, ys = [], []
    for mid, V in zip(cols["mid"], cols["V"]):
        dv = V[step:-step] - V[:-2*step]
        dmid_next = mid[2*step:] - mid[step:-step]
        xs.append(dv); ys.append(dmid_next)
    xs, ys = np.concatenate(xs), np.concatenate(ys)
    print(f"  corr(dV past, dMid next) = {np.corrcoef(xs, ys)[0, 1]:+.3f}")
    gap = np.concatenate([V - m for m, V in zip(cols["mid"], cols["V"])])
    print(f"  |V - mid| on average = {np.mean(np.abs(gap)):.3f} ticks  "
          "(the book lags the lead market)")


if __name__ == "__main__":
    main()
