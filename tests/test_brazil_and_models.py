import math

import pytest

from hftlab import brazil
from hftlab.signals import imbalance, ofi_increment, weighted_mid
from hftlab.sim import AgentConfig, MarketParams, Simulation
from hftlab.strategies import GLFT, AvellanedaStoikov, Context, JoinBest, Snapshot


def test_contract_tick_values():
    assert brazil.WIN.tick_value == pytest.approx(1.0)
    assert brazil.WDO.tick_value == pytest.approx(5.0)
    assert brazil.IND.tick_value == pytest.approx(5.0)
    assert brazil.DOL.tick_value == pytest.approx(25.0)


def test_breakeven():
    fees = brazil.FeeModel(b3_per_side=0.25)
    assert brazil.breakeven_ticks_per_round_trip(brazil.WIN, fees) == pytest.approx(0.5)


def test_day_trade_tax_gain_month():
    # three days: +1000, -200, +500 -> month +1300; IRRF 1% of 1500 = 15
    m = brazil.monthly_day_trade_tax([1000, -200, 500])
    assert m.tax_due == pytest.approx(260.0)
    assert m.irrf_withheld == pytest.approx(15.0)
    assert m.darf == pytest.approx(245.0)


def test_day_trade_tax_loss_carry():
    m1 = brazil.monthly_day_trade_tax([-800])
    assert m1.darf == 0 and m1.loss_carry_out == pytest.approx(800)
    m2 = brazil.monthly_day_trade_tax([1000], loss_carry_in=m1.loss_carry_out)
    assert m2.taxable_base == pytest.approx(200)
    assert m2.tax_due == pytest.approx(40)
    assert m2.darf == pytest.approx(30)     # 40 - 10 IRRF


def test_small_darf_rolls_over():
    m = brazil.monthly_day_trade_tax([50])     # tax 10 - irrf 0.5 = 9.5 < 10
    assert m.darf == 0 and m.darf_carry_out == pytest.approx(9.5)


def test_signals():
    assert imbalance(30, 10) == pytest.approx(0.5)
    # big bid queue -> fair value closer to the ask
    assert weighted_mid(100, 101, 90, 10) == pytest.approx(100.9)
    # bid size grows at same price: positive OFI
    assert ofi_increment((100, 10, 101, 10), (100, 15, 101, 10)) == pytest.approx(5)
    # ask price drops (sellers more aggressive): negative OFI
    assert ofi_increment((100, 10, 101, 10), (100, 10, 100.5, 4)) < 0


def _snap(bid=100, ask=101, ref=100.5):
    return Snapshot(0.0, bid, 10, ask, 10, ref)


def test_glft_skews_against_inventory():
    s = GLFT(gamma=0.1, sigma=0.8, A=0.5, k=1.3, source="mid")
    flat = s.quotes(_snap(), Context(0, 100, 0))
    long = s.quotes(_snap(), Context(0, 100, 5))
    short = s.quotes(_snap(), Context(0, 100, -5))
    # long inventory -> quotes move down (sell more eagerly, buy less)
    assert long[0] <= flat[0] and long[1] <= flat[1]
    assert short[0] >= flat[0] and short[1] >= flat[1]
    for b, a in (flat, long, short):
        assert b < a and b <= 100 and a >= 101   # post-only, never crosses


def test_avellaneda_stoikov_reservation_price():
    s = AvellanedaStoikov(gamma=0.1, sigma=1.0, k=1.5, tau=10, source="mid")
    b0, a0 = s.quotes(_snap(), Context(0, 100, 0))
    b1, a1 = s.quotes(_snap(), Context(0, 100, 3))
    assert b1 < b0     # reservation price r = s - q*gamma*sigma^2*tau moved down


def test_simulation_accounting_is_consistent():
    r = Simulation(JoinBest(), params=MarketParams(session_seconds=300),
                   agent=AgentConfig(flatten_before_end=20), seed=7).run()
    assert r.final_inventory == 0
    assert r.contracts == r.maker_contracts + r.taker_contracts
    assert r.net == pytest.approx(r.pnl_ticks * 1.0 - r.fees)
    # flat at the end -> P&L is an integer number of ticks (all realized)
    assert math.isclose(r.pnl_ticks, round(r.pnl_ticks))


def test_simulation_is_deterministic():
    a = Simulation(JoinBest(), params=MarketParams(session_seconds=120), seed=3).run()
    b = Simulation(JoinBest(), params=MarketParams(session_seconds=120), seed=3).run()
    assert a.net == b.net and a.contracts == b.contracts
