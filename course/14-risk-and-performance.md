# Module 14 — Risk management and performance measurement

## Objectives

- Classify the risks of an HFT operation, including operational and technology risk, which are the ones that end firms.
- Design a hierarchy of limits and kill switches.
- Size positions with the Kelly criterion and fractional Kelly; compute drawdown and ruin probabilities.
- Attribute P&L daily and monitor a strategy with the right metrics.

## Readings

**Required**
- Baron, Brogaard, Hagströmer & Kirilenko, "Risk and return in high-frequency trading", *JFQA* 54(3) (2019).
- SEC, administrative proceeding against Knight Capital Americas (2013): read the factual summary of the August 1, 2012 incident.

**Further**
- E. Thorp, "The Kelly criterion in blackjack, sports betting, and the stock market" (2006 handbook chapter).
- B3 rules on circuit breakers, price limits and auctions (current versions).

---

## 14.1 The risks

| Risk | HFT form | Typical control |
|---|---|---|
| Inventory / market | position moves against you; gaps over news, halts, auctions | position limits, skewing, flatten rules |
| Adverse selection | being picked off; toxic flow | markout monitoring, gating, widening |
| **Operational / technology** | bugs, bad deployments, runaway loops, stale data, clock drift | pre-trade checks, kill switches, staged deployment, reconciliation |
| Model | parameters drift; regime change | online recalibration, limits on parameter changes |
| Liquidity | can't exit at a reasonable price | size limits relative to depth |
| Counterparty / broker | broker failure, margin calls, platform outages | multiple brokers, margin buffers |
| Regulatory / legal | manipulation accusations from bugs (e.g. accidental layering) | order-pattern surveillance on your own flow, compliance review |

**The Knight Capital lesson.** On August 1, 2012, a deployment error activated dormant code on one server, which sent millions of unintended orders in about 45 minutes. The firm lost roughly US\$460 million and had to be rescued. No market risk model would have flagged it. The controls that would have stopped it were basic: deployment checks, position and order-rate limits, and an automatic kill switch.

## 14.2 Limits and kill switches

A **hierarchy**, enforced in code at several layers (strategy, gateway, broker, exchange):

1. **Per order:** maximum size; price collar (reject orders too far from a reference price); post-only where intended.
2. **Per instrument:** maximum position (contracts and R\$ notional); maximum open orders.
3. **Per strategy:** intraday loss limit (stop and flatten); drawdown limit across days; maximum fills or volume per minute (runaway detector).
4. **Per account/firm:** margin usage; total notional; total message rate.
5. **Kill switch:** cancels all orders and stops sending new ones, triggered manually *or* automatically (limit breach, stale market data, lost connection, clock drift beyond tolerance, divergence between believed and broker-reported position).

**Fail safe, not fail open:** when in doubt (data gap, unknown order state), cancel everything and stop. In `hftlab`, `AgentConfig.max_position` is a hard limit applied *after* the strategy's wish. Lab 14 adds a loss-based kill switch.

## 14.3 Sizing: Kelly and ruin

For a strategy with per-period mean return $\mu$ and variance $\sigma^2$ on capital (small, roughly normal outcomes), the growth-optimal fraction of capital at risk is

$$f^* \approx \frac{\mu}{\sigma^2}\qquad(\text{Kelly}),$$

which maximizes $\mathbb{E}\log(\text{wealth})$. Full Kelly is very volatile and assumes you know $\mu$ exactly, which you don't. Practitioners use **fractional Kelly** (¼ to ½). Over-betting past $2f^*$ makes long-run growth negative.

**Drawdowns.** For P&L following a Brownian motion with drift $\mu>0$ and volatility $\sigma$ per day, the probability of ever losing $D$ from the start is $e^{-2\mu D/\sigma^2}$. This is a useful way to set a loss limit that a *working* strategy rarely hits.

**For a small WIN account.** Leverage is enormous (Module 2): margin per contract is a tiny fraction of notional. Size by **loss limits**, not by margin. "I will lose at most R\$X today, and at most R\$Y before I stop the project" (the capstone's Gate 3).

## 14.4 Performance measurement

**Daily P&L attribution** (Module 5, §5.6), extended:

$$\text{Net} = \text{spread capture} + \text{adverse selection} + \text{inventory} - \text{fees} + \text{rebates/incentives}.$$

**Metrics to monitor:**
- markout curves by time of day, by side, by trade size and by whether the counterparty was aggressive after a lead-market move;
- fill ratio (fills / orders), order-to-trade ratio, cancel-to-fill latency;
- inventory distribution and time to flatten;
- latency distribution (feed → decision → ack), especially the tail;
- daily Sharpe, max drawdown, worst day, hit rate (% positive days);
- **capacity curve**: P&L against quote size. Where does adding size stop adding P&L?

**Reconciliation.** Every day, compare your believed fills and positions with the broker's statements (and drop copy, if available). Any difference is an incident to investigate before trading resumes.

![Equity curves and drawdown for two versions of the GLFT market maker in `hftlab`, 24 sessions each.](figures/fig14_equity.svg)

## 14.5 B3-specific risk features

- **Price limits and auctions.** Orders outside allowed bands are rejected; large moves trigger volatility auctions. Your strategy must recognize auction states and stop quoting continuously.
- **Circuit breakers.** B3 halts trading in all markets when the Ibovespa falls past set thresholds (historically −10% and −15%, with halts of increasing length). Check the current rules.
- **Forced day-trade close.** Brokers commonly close ("zeragem") open day-trade positions in mini contracts before the end of the session, at market. Know your broker's cut-off time and never rely on it.
- **Daily settlement and margin calls** (Module 2) for any position carried overnight.

---

## Problem set 14

1. **Kelly.** A strategy makes on average 0.05% of capital per day with a daily standard deviation of 0.4%. Compute the Kelly fraction and half-Kelly. Interpret "fraction" in terms of contracts for a R\$100,000 account trading WIN.
2. **Drawdown.** Daily P&L has mean R\$200 and standard deviation R\$1,000. What is the probability of ever experiencing a R\$5,000 drawdown from the starting point? A R\$10,000 drawdown? Use these to propose a stop-loss for the strategy.
3. **Limit design.** Design the limit hierarchy (with numbers) for a 1-contract WIN market maker with a R\$20,000 account. Justify each number.
4. **Knight Capital.** List the controls from §14.2 that would have limited the loss, and at what point each would have triggered.
5. ★ **Position mismatch.** Your strategy believes it is flat; the broker reports +3 WIN. List possible causes (e.g. a fill notice lost during a reconnection, a manual trade, a late fill after a cancel) and design an automated response.

## Lab 14

1. Add `max_loss_per_session` to `AgentConfig`: when the agent's mark-to-market P&L falls below it, cancel all orders, flatten, and stop quoting. Run `join_best` with a R\$50 limit and compare the P&L distribution with the unlimited version.
2. Extend `scripts/lab_pnl_decomposition.py` to report the attribution per 5-minute bucket of the session.
3. Build a one-page daily report (markdown) from a session: P&L attribution, markout curve, inventory histogram, fills by hour, worst trades.

## Key takeaways

- Operational risk ends HFT firms. Kill switches, limits and reconciliation are part of the strategy, not overhead.
- Size by loss limits and fractional Kelly; leverage in mini contracts is not a sizing guide.
- Attribute P&L daily, monitor markouts and latency tails, and measure capacity.
