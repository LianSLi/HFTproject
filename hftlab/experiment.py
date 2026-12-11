"""Run a strategy over many simulated sessions and summarize (module 12)."""
from __future__ import annotations

import math
from dataclasses import dataclass, replace
from typing import Callable

import numpy as np

from .sim import AgentConfig, MarketParams, SessionResult, Simulation
from .strategies import Strategy


@dataclass
class Summary:
    name: str
    sessions: int
    mean_net: float          # R$ per session after fees
    stderr_net: float
    mean_gross: float        # R$ per session before fees
    mean_fees: float
    pct_positive: float      # share of sessions with net > 0
    sharpe_session: float    # mean / std of per-session net
    contracts: float         # per session
    maker_share: float
    spread_capture: float    # ticks per contract, vs mid at fill
    markout_1s: float        # ticks per maker contract
    markout_10s: float
    mean_abs_inv: float

    def row(self) -> list[str]:
        return [self.name, f"{self.mean_net:,.1f} ± {self.stderr_net:,.1f}",
                f"{self.mean_gross:,.1f}", f"{self.mean_fees:,.1f}",
                f"{100*self.pct_positive:.0f}%", f"{self.sharpe_session:.2f}",
                f"{self.contracts:,.0f}", f"{self.spread_capture:+.2f}",
                f"{self.markout_1s:+.2f}", f"{self.markout_10s:+.2f}",
                f"{self.mean_abs_inv:.1f}"]

    HEADER = ["strategy", "net R$/session (±se)", "gross R$", "fees R$",
              "% sessions > 0", "Sharpe/session", "contracts", "capture (ticks)",
              "markout 1s", "markout 10s", "avg abs(inv)"]


def summarize(name: str, results: list[SessionResult], tick_value: float) -> Summary:
    net = np.array([r.net for r in results])
    gross = np.array([r.pnl_ticks * tick_value for r in results])
    fees = np.array([r.fees for r in results])
    contracts = np.array([r.contracts for r in results])
    maker = np.array([r.maker_contracts for r in results])

    def wavg(attr: str) -> float:
        vals = np.array([getattr(r, attr) for r in results], dtype=float)
        w = contracts.astype(float)
        ok = ~np.isnan(vals) & (w > 0)
        return float(np.average(vals[ok], weights=w[ok])) if ok.any() else float("nan")

    sd = float(net.std(ddof=1)) if len(net) > 1 else float("nan")
    return Summary(
        name=name, sessions=len(results), mean_net=float(net.mean()),
        stderr_net=sd / math.sqrt(len(net)) if len(net) > 1 else float("nan"),
        mean_gross=float(gross.mean()), mean_fees=float(fees.mean()),
        pct_positive=float((net > 0).mean()),
        sharpe_session=float(net.mean() / sd) if sd and sd > 0 else float("nan"),
        contracts=float(contracts.mean()),
        maker_share=float(maker.sum() / max(contracts.sum(), 1)),
        spread_capture=wavg("spread_capture"), markout_1s=wavg("markout_1s"),
        markout_10s=wavg("markout_10s"),
        mean_abs_inv=float(np.mean([r.mean_abs_inventory for r in results])),
    )


def run_many(make_strategy: Callable[[], Strategy], seeds: range | list[int],
             agent: AgentConfig | None = None,
             params: MarketParams | None = None,
             name: str | None = None) -> Summary:
    agent = agent or AgentConfig()
    results = []
    strat_name = name
    for s in seeds:
        strat = make_strategy()
        strat_name = strat_name or strat.name
        results.append(Simulation(strat, params=params, agent=agent, seed=s).run())
    return summarize(strat_name, results, agent.tick_value)


def markdown_table(rows: list[Summary]) -> str:
    out = ["| " + " | ".join(Summary.HEADER) + " |",
           "|" + "---|" * len(Summary.HEADER)]
    for r in rows:
        out.append("| " + " | ".join(r.row()) + " |")
    return "\n".join(out)


def with_latency(agent: AgentConfig, one_way_seconds: float) -> AgentConfig:
    return replace(agent, feed_latency=one_way_seconds,
                   order_latency=one_way_seconds)
