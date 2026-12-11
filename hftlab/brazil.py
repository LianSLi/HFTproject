"""Brazil-specific economics: B3 futures contract specs, fees and day-trade tax.

IMPORTANT: fee and tax numbers change. Every default below is a
*placeholder for learning* that was correct to the best of public sources
in late 2026. Before risking money, check:
  * B3 fee tables ("Tarifação" PDFs and the per-product fee pages at b3.com.br)
  * your broker's cost table (brokerage, platform/DMA fees)
  * Receita Federal rules for day trade (or ask a contador)
"""
from __future__ import annotations

from dataclasses import dataclass, field


# --------------------------------------------------------------------------
# Contracts
# --------------------------------------------------------------------------
@dataclass(frozen=True)
class FuturesContract:
    symbol: str
    description: str
    tick_size: float      # minimum price increment, in price points
    point_value: float    # R$ per 1.0 price point per contract

    @property
    def tick_value(self) -> float:
        """R$ gained/lost per contract when price moves one tick."""
        return self.tick_size * self.point_value


# Mini Ibovespa future: R$0.20 per index point, tick = 5 points -> R$1.00/tick
WIN = FuturesContract("WIN", "Futuro Mini de Ibovespa", 5.0, 0.20)
# Full Ibovespa future: R$1.00 per point, tick = 5 points -> R$5.00/tick
IND = FuturesContract("IND", "Futuro de Ibovespa", 5.0, 1.00)
# Mini dollar future (US$10,000): R$10 per point, tick = 0.5 -> R$5.00/tick
WDO = FuturesContract("WDO", "Futuro Mini de Dólar", 0.5, 10.0)
# Full dollar future (US$50,000): R$50 per point, tick = 0.5 -> R$25.00/tick
DOL = FuturesContract("DOL", "Futuro de Dólar", 0.5, 50.0)

CONTRACTS = {c.symbol: c for c in (WIN, IND, WDO, DOL)}


# --------------------------------------------------------------------------
# Fees
# --------------------------------------------------------------------------
@dataclass(frozen=True)
class FeeModel:
    """Per-contract, per-side costs (R$).

    b3_per_side: exchange + registration fees ("emolumentos" + "taxa de
        registro"). Placeholder ~R$0.25/side for a WIN day trade in the
        first volume band (a round trip ~R$0.50). B3 has progressive
        day-trade discounts by volume, and special programs (e.g. the HFT
        program) for professional flow. CHECK THE CURRENT TABLE.
    brokerage_per_side: many Brazilian brokers advertise "corretagem zero"
        for mini contracts; that does NOT remove B3 fees.
    """
    b3_per_side: float = 0.25
    brokerage_per_side: float = 0.0

    def cost(self, contracts: int) -> float:
        return contracts * (self.b3_per_side + self.brokerage_per_side)


# --------------------------------------------------------------------------
# Day-trade income tax (pessoa física)
# --------------------------------------------------------------------------
@dataclass
class MonthlyTax:
    gross_result: float          # sum of daily net results in the month
    loss_used: float             # carried-forward loss used this month
    taxable_base: float
    tax_due: float               # 20% of base
    irrf_withheld: float         # 1% "dedo-duro" withheld during the month
    irrf_used: float
    darf: float                  # what you pay via DARF code 6015
    loss_carry_out: float        # loss available for next months
    irrf_carry_out: float
    darf_carry_out: float        # DARF below R$10 is not paid; rolls over


def monthly_day_trade_tax(daily_results: list[float],
                          loss_carry_in: float = 0.0,
                          irrf_carry_in: float = 0.0,
                          darf_carry_in: float = 0.0,
                          rate: float = 0.20,
                          irrf_rate: float = 0.01,
                          min_darf: float = 10.0) -> MonthlyTax:
    """Simplified Brazilian day-trade tax for one month.

    Rules modeled (individuals, B3 day trade, as of 2026):
      * 20% on the month's net day-trade gain (no R$20k exemption --
        that exemption is only for swing-trade stock sales).
      * 1% IRRF withheld by the broker on each day's positive day-trade
        result; it is a prepayment, deducted from the monthly tax.
      * Day-trade losses offset only day-trade gains, carried forward
        indefinitely.
      * DARF (code 6015) due by the last business day of the next month;
        amounts under R$10 are carried to the next month.
    `daily_results` should already be net of fees (fees are deductible).
    Simplifications: one broker, no swing trades, no other income.
    """
    gross = sum(daily_results)
    irrf = irrf_rate * sum(max(0.0, d) for d in daily_results)
    if gross <= 0:
        return MonthlyTax(gross, 0.0, 0.0, 0.0, irrf, 0.0, 0.0,
                          loss_carry_in - gross, irrf_carry_in + irrf,
                          darf_carry_in)
    loss_used = min(loss_carry_in, gross)
    base = gross - loss_used
    tax = rate * base
    credits = irrf + irrf_carry_in
    irrf_used = min(credits, tax)
    darf = tax - irrf_used + darf_carry_in
    darf_carry = 0.0
    if darf < min_darf:
        darf_carry, darf = darf, 0.0
    return MonthlyTax(gross, loss_used, base, tax, irrf, irrf_used, darf,
                      loss_carry_in - loss_used, credits - irrf_used,
                      darf_carry)


def breakeven_ticks_per_round_trip(contract: FuturesContract,
                                   fees: FeeModel) -> float:
    """How many ticks a round trip (buy + sell) must earn just to pay fees."""
    return fees.cost(2) / contract.tick_value


@dataclass
class CostSummary:
    contract: str
    tick_value: float
    fee_round_trip: float
    breakeven_ticks: float
    notes: list[str] = field(default_factory=list)


def cost_summary(contract: FuturesContract = WIN,
                 fees: FeeModel = FeeModel()) -> CostSummary:
    be = breakeven_ticks_per_round_trip(contract, fees)
    notes = [
        f"A round trip in {contract.symbol} costs R${fees.cost(2):.2f}; "
        f"one tick is worth R${contract.tick_value:.2f}.",
        f"You must capture {be:.2f} ticks per round trip just to break even "
        "before taxes.",
    ]
    return CostSummary(contract.symbol, contract.tick_value, fees.cost(2),
                       be, notes)
