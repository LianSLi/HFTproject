"""Estimate model parameters from market data (see course modules 08-09).

The GLFT / Avellaneda-Stoikov models need three numbers:
  sigma : volatility of the fair price, ticks / sqrt(second)
  A, k  : fill intensity lambda(delta) = A * exp(-k * delta), where delta is
          the distance (ticks) of a quote from the mid. Estimated by asking:
          "how often per second does a market order reach at least delta
          ticks away from the mid?" and fitting a line to log(lambda).

`trades` rows: (t, aggressor_side, worst_price_reached, qty, mid_before).
The same functions work on real B3 trade data once you build those rows.
"""
from __future__ import annotations

import math

import numpy as np


def estimate_sigma(times: np.ndarray, mids: np.ndarray, dt: float = 1.0) -> float:
    """Realized volatility of the mid, sampled every `dt` seconds."""
    grid = np.arange(times[0], times[-1], dt)
    idx = np.searchsorted(times, grid, side="right") - 1
    x = mids[np.clip(idx, 0, len(mids) - 1)]
    r = np.diff(x)
    return float(np.sqrt(np.mean(r ** 2) / dt))


def estimate_intensity(trades: list[tuple], duration: float,
                       deltas: np.ndarray | None = None) -> tuple[float, float, np.ndarray, np.ndarray]:
    """Fit lambda(delta) = A exp(-k delta). Returns (A, k, deltas, lambdas)."""
    if deltas is None:
        deltas = np.arange(0.5, 4.01, 0.5)
    dist = []
    for (_, side, price, _, mid) in trades:
        if mid is None:
            continue
        dist.append(side * (price - mid))     # how deep the order reached
    dist = np.asarray(dist)
    lam = np.array([(dist >= d).sum() / duration for d in deltas])
    ok = lam > 0
    slope, intercept = np.polyfit(deltas[ok], np.log(lam[ok]), 1)
    return float(math.exp(intercept)), float(-slope), deltas, lam


def calibrate_from_sim(seed: int = 12345, params=None) -> dict:
    """Run one session with no agent and estimate sigma, A, k from it."""
    from .sim import Simulation
    sim = Simulation(None, params=params, seed=seed, record_trades=True)
    sim.run()
    n = sim._ns
    sigma = estimate_sigma(sim.sample_t[:n], sim.sample_mid[:n])
    A, k, d, lam = estimate_intensity(sim.trades, sim.p.session_seconds)
    return {"sigma": sigma, "A": A, "k": k, "deltas": d, "lambdas": lam}
