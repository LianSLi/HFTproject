"""Lab (module 07): does queue imbalance predict the direction of the next
price move, and how well does the two-queue diffusion formula fit?

Cont & de Larrard (2013): if the best bid and ask queues (sizes x, y) behave
like independent driftless diffusions, the probability that the ASK empties
first (price ticks UP) is

        P(up | x, y) = (2/pi) * arctan(x / y).

We test it on hftlab data: for each 0.1 s snapshot, find the next change in
the mid and record whether it went up or down.

Run:  python scripts/lab_queue_model.py
"""
from __future__ import annotations

import math
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from hftlab.sim import Simulation  # noqa: E402


def main() -> None:
    xs, ys, ups = [], [], []
    for seed in range(5):
        sim = Simulation(None, seed=seed)
        sim.run()
        n = sim._ns
        mid, bq, aq = sim.sample_mid[:n], sim.sample_bq[:n], sim.sample_aq[:n]
        spread = sim.sample_ask[:n] - sim.sample_bid[:n]
        # index of the next sample where the mid differs
        nxt = np.full(n, -1)
        j = -1
        for i in range(n - 1, -1, -1):
            if i + 1 < n and mid[i + 1] != mid[i]:
                j = i + 1
            nxt[i] = j
        for i in range(n):
            if nxt[i] < 0 or spread[i] != 1 or bq[i] <= 0 or aq[i] <= 0:
                continue
            xs.append(bq[i]); ys.append(aq[i]); ups.append(mid[nxt[i]] > mid[i])
    x, y, up = np.array(xs), np.array(ys), np.array(ups)
    imb = x / (x + y)
    print(f"{len(up)} snapshots with a 1-tick spread\n")
    print(" bid share x/(x+y)   P(up) observed   (2/pi)arctan(x/y)   n")
    edges = np.linspace(0, 1, 11)
    for lo, hi in zip(edges[:-1], edges[1:]):
        m = (imb >= lo) & (imb < hi)
        if m.sum() < 50:
            continue
        theory = np.mean([2 / math.pi * math.atan(a / b) for a, b in zip(x[m], y[m])])
        print(f"   [{lo:.1f}, {hi:.1f})        {up[m].mean():.3f}            "
              f"{theory:.3f}          {m.sum()}")
    print("\nThe sign is right and the slope is right in the middle; deviations "
          "come from the fact that in hftlab queues are NOT independent "
          "driftless diffusions (the fundamental value drags both, and snipers "
          "wipe stale queues in one shot).")


if __name__ == "__main__":
    main()
