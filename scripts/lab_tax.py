"""Lab (module 15): what Brazilian day-trade costs and taxes do to a strategy.

Simulates one year (12 months x 21 trading days) of daily gross P&L from a
strategy with a given mean and volatility, subtracts B3 fees, then applies
the monthly day-trade tax (20%, 1% IRRF prepayment, loss carry-forward).

Run:  python scripts/lab_tax.py
Change the parameters at the bottom and re-run: the asymmetry of taxes
(gains taxed monthly, losses only carried forward) costs more the more
volatile your monthly results are.
"""
from __future__ import annotations

import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from hftlab.brazil import WIN, FeeModel, cost_summary, monthly_day_trade_tax  # noqa: E402


def year(mean_gross_day: float, sd_day: float, contracts_day: int,
         fees: FeeModel, rng: np.random.Generator):
    loss = irrf = darf_c = 0.0
    total_net = total_tax = 0.0
    for _m in range(12):
        days = rng.normal(mean_gross_day, sd_day, 21) - fees.cost(contracts_day)
        mt = monthly_day_trade_tax(list(days), loss, irrf, darf_c)
        loss, irrf, darf_c = mt.loss_carry_out, mt.irrf_carry_out, mt.darf_carry_out
        total_net += days.sum()
        total_tax += mt.darf + mt.irrf_withheld
    # IRRF withheld is cash taken from you during the year; whatever was not
    # used against tax is a credit for future months -- don't count it as lost.
    return total_net, total_tax - irrf


def main() -> None:
    fees = FeeModel(b3_per_side=0.25)
    s = cost_summary(WIN, fees)
    print("\n".join(s.notes))
    rng = np.random.default_rng(1)
    print("\nOne year (252 days), WIN, 400 contracts traded/day "
          "(= 200 round trips = R$100/day in B3 fees):")
    print(f"{'gross/day':>9s} {'sd/day':>7s} {'avg net pre-tax':>16s} "
          f"{'avg tax':>8s} {'avg after tax':>14s} {'P(losing year)':>15s} "
          f"{'tax paid in losing years':>25s}")
    for mu, sd in ((90, 300), (150, 300), (150, 1500), (250, 1500)):
        nets, taxes = [], []
        for _ in range(400):
            n, t = year(mu, sd, 400, fees, rng)
            nets.append(n); taxes.append(t)
        nets, taxes = np.array(nets), np.array(taxes)
        losing = nets < 0
        lt = taxes[losing].mean() if losing.any() else 0.0
        print(f"{mu:9.0f} {sd:7.0f} {nets.mean():16,.0f} {taxes.mean():8,.0f} "
              f"{(nets - taxes).mean():14,.0f} {losing.mean():15.0%} {lt:25,.0f}")
    print("\nLessons: (1) fees are charged on every contract, win or lose -- a "
          "R$90/day gross edge is a net loser. (2) Tax is paid month by month, "
          "losses only carry forward: a volatile strategy can end the year "
          "losing money AND having paid tax.")


if __name__ == "__main__":
    main()
