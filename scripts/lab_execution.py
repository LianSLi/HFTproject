"""Lab (module 11): optimal execution, Almgren & Chriss (2000/2001).

Sell X contracts over horizon T in N steps. Price follows arithmetic
Brownian motion with vol sigma; trading v contracts per unit time costs a
temporary impact eta * v (per contract) and permanent impact gamma.
Minimizing  E[cost] + lambda * Var[cost]  gives the trajectory

    x(t) = X * sinh(kappa (T - t)) / sinh(kappa T),
    kappa ~ sqrt(lambda * sigma^2 / eta)       (continuous-time limit)

lambda -> 0 : TWAP (straight line, minimal expected cost)
lambda big  : sell fast (minimal risk, high impact cost)

Run:  python scripts/lab_execution.py
"""
from __future__ import annotations

import math

import numpy as np


def trajectory(X: float, T: float, N: int, sigma: float, eta: float, lam: float):
    t = np.linspace(0, T, N + 1)
    if lam <= 0:
        return t, X * (1 - t / T)
    kappa = math.sqrt(lam * sigma ** 2 / eta)
    return t, X * np.sinh(kappa * (T - t)) / math.sinh(kappa * T)


def cost_stats(x: np.ndarray, T: float, sigma: float, eta: float, gamma: float):
    N = len(x) - 1
    tau = T / N
    n = -np.diff(x)                      # contracts sold each step
    v = n / tau
    e_cost = 0.5 * gamma * x[0] ** 2 + eta * np.sum(v * n)   # permanent + temporary
    var = sigma ** 2 * tau * np.sum(x[1:] ** 2)
    return e_cost, var


def main() -> None:
    # Toy numbers in WIN units: sell 200 contracts over 30 minutes, 30 slices.
    X, T, N = 200.0, 30.0, 30            # contracts, minutes, slices
    sigma = 20.0                          # ticks / sqrt(minute)
    eta = 0.05                            # ticks per (contract/minute) per contract
    gamma = 0.002                         # permanent impact, ticks per contract
    print("lambda      E[cost] (ticks*contracts)   sd(cost)   first 5 holdings")
    for lam in (0.0, 1e-6, 1e-5, 1e-4, 1e-3):
        t, x = trajectory(X, T, N, sigma, eta, lam)
        e, var = cost_stats(x, T, sigma, eta, gamma)
        print(f"{lam:8.0e}   {e:12.0f}   {math.sqrt(var):18.0f}   "
              + " ".join(f"{v:6.1f}" for v in x[:5]))
    print("\nEach row is a point on the efficient frontier: you buy lower risk "
          "with higher expected impact cost.")


if __name__ == "__main__":
    main()
