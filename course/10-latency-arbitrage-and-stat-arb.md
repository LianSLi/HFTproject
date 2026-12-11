# Module 10 — Latency arbitrage, the arms race, and high-frequency statistical arbitrage

## Objectives

- Model a latency race and derive the Budish–Cramton–Shim equilibrium spread.
- Quantify how latency maps into P&L for a market maker (the `hftlab` latency sweep).
- Identify latency-arbitrage and statistical-arbitrage opportunities between related instruments on B3, and their risks.
- Understand market-design responses (frequent batch auctions, speed bumps) and the legal boundary between fast trading and manipulation.

## Readings

**Required**
- E. Budish, P. Cramton & J. Shim, "The high-frequency trading arms race: frequent batch auctions as a market design response", *QJE* 130(4) (2015): 1547–1621. Sections I–V.
- M. Aquilina, E. Budish & P. O'Neill, "Quantifying the high-frequency trading 'arms race'", *QJE* 137(1) (2022): 493–564. Introduction and main results.
- CJP, ch. 11 (pairs trading and statistical arbitrage).

**Further**
- A. Menkveld & M. Zoican, "Need for speed? Exchange latency and liquidity", *Review of Financial Studies* 30(4) (2017).
- J. Brogaard, T. Hendershott & R. Riordan, "High-frequency trading and price discovery", *Review of Financial Studies* 27(8) (2014).
- Harris, ch. 17 (arbitrageurs).

---

## 10.1 Anatomy of a race

A public signal arrives: the S&P 500 futures jump, the IND contract trades through a level, a large WDO trade prints. Every quote in related instruments that was fair a microsecond ago is now **stale**. Two kinds of messages race toward the matching engine:

- **Cancels** from the liquidity providers whose quotes are now stale;
- **Takes** (IOC orders) from snipers who want to hit those quotes before they disappear.

The matching engine processes messages in arrival order. Whoever arrives first wins, and the margin can be a few microseconds. There is no prize for second place.

## 10.2 The Budish–Cramton–Shim model

A security's value $y_t$ is public, and it jumps by $J$ at rate $\lambda_J$. Investors (noise traders) arrive at rate $\lambda_I$ and trade at the quoted half-spread $s/2$. There are $N$ equally fast trading firms: one provides liquidity, and $N-1$ snipe. When $|J|>s/2$, the liquidity provider's cancel races the $N-1$ snipers' orders. With symmetric speed, the provider wins with probability $1/N$.

**Zero-profit condition for the liquidity provider:**

$$\boxed{\,\lambda_I\,\frac s2 \;=\; \lambda_J\ \frac{N-1}{N}\ \mathbb{E}\Big[\big(|J| - \tfrac s2\big)^+\Big]\,}$$

What investors pay in spread exactly covers the provider's expected losses to snipers.

**Consequences.**
1. The spread is a **tax on investors that finances the race**, even with no asymmetric information in the usual sense.
2. **Speed investments don't reduce it.** If everyone gets faster, races still happen, just at smaller time scales. Being slower than the others is fatal, so firms invest anyway. The arms race is individually rational and socially wasteful.
3. **Market design fix:** frequent batch auctions (e.g. every 100 ms) turn races into price competition, because orders arriving within the same batch are treated as simultaneous.

**Evidence.** Aquilina, Budish and O'Neill (2022), using message data from the London Stock Exchange (including the *failed* cancels and IOCs, which normal data doesn't show), find that races are frequent, involve a substantial share of trading volume, are won by margins of microseconds, and are won mostly by a small number of firms. The implied "latency-arbitrage tax" is a significant fraction of the effective spread.

## 10.3 Latency in `hftlab`: the sweep

In the simulator, snipers react $0.8$ ms $+\ \text{Exp}(\text{mean } 1.5\text{ ms})$ after the lead price moves. The GLFT market maker uses the lead price as fair value. Only its latency changes (one way; round trip is twice this):

| one-way latency | net R\$/session | % sessions > 0 | markout 1 s (ticks) |
|---|---|---|---|
| 0.05 ms | +25.2 ± 5.7 | 79% | +0.79 |
| 0.25 ms | +20.4 ± 3.9 | 83% | +0.79 |
| 0.5 ms | +23.7 ± 4.2 | 92% | +0.66 |
| 1.0 ms | +14.5 ± 4.1 | 75% | +0.27 |
| 2.5 ms | −2.1 ± 3.9 | 50% | +0.08 |
| 5.0 ms | −0.9 ± 3.3 | 38% | +0.03 |
| 20 ms | −17.3 ± 5.0 | 21% | −0.13 |

Read it with the race model. While your round trip (2 × one-way) is shorter than the snipers' reaction, you win most races: markouts stay strongly positive. Once you're slower than the snipers, the same information arrives too late to protect your quotes. Your markouts collapse, and fees turn the strategy negative. At 20 ms (a good retail setup), **the information edge is worth nothing**. Below ~0.5 ms, further speed gains don't show up in this simulator because the snipers' minimum delay is 0.8 ms. In the real world the competition is not fixed, so that plateau keeps moving.

**The lesson for you, concretely:** a market-making strategy whose edge is reacting to public information is only viable if you are among the fastest to react. From a home connection or a broker's retail platform you aren't.

![The latency sweep: the same strategy with the same information, at different latencies (24 sessions per point, mean ± standard error).](figures/fig10_latency.svg)

## 10.4 Where races and arbitrages happen on B3

| Pair | Relationship | Notes |
|---|---|---|
| IND ↔ WIN | identical underlying, 5× size | fair-value link is exact (same expiry); race is within B3's matching engine |
| DOL ↔ WDO | identical underlying, 5× size | same |
| WIN ↔ BOVA11 ↔ index basket | cost of carry (Module 2) | ETF creation/redemption, basket execution costs |
| Local stocks ↔ ADRs (PETR4/PBR, VALE3/VALE, ITUB4/ITUB) | ADR = ratio × local share × USD/BRL | needs FX hedge (WDO), different venues, overlapping hours |
| CME (S&P 500, Treasuries) → B3 | statistical lead | Chicago–São Paulo is ~8,000+ km: at least ~40 ms one way in fiber. Everyone at B3 gets US news "late", but some much less late than others. |
| DI1 ↔ WDO | macro link (rates/FX carry) | statistical, not exact |

## 10.5 High-frequency statistical arbitrage

When the link is **exact** (IND/WIN), deviations are arbitrage minus execution risk. When it is **statistical**, model the spread $X_t$ between the instruments (e.g. a cointegrating combination) as an Ornstein–Uhlenbeck process:

$$dX_t = \kappa(\theta - X_t)\,dt + \eta\,dW_t,\qquad \text{half-life} = \frac{\ln 2}{\kappa}.$$

Trade when $X$ is far from $\theta$; exit when it reverts. CJP ch. 11 derives optimal entry and exit bands as an optimal stopping problem, including transaction costs. Practical issues:

- **Legging risk**: you fill one leg and the other moves away before you fill it.
- **Costs**: two spreads plus fees on every round trip, on two instruments.
- **Regime changes**: the "constant" ratio or the carry relationship can shift (dividends, rate moves, FX shocks).
- **Capacity**: the square-root law (Module 5) applies to both legs.

## 10.6 Market design and the legal boundary

- **Design responses**: frequent batch auctions (BCS); speed bumps (e.g. IEX's 350 µs delay in the US); randomized delays; minimum resting times; message fees. Each changes which strategies are viable.
- **Legal**: being fast is legal. So is arbitrage. So is cancelling a quote you no longer want.
- **Illegal**: orders you don't intend to execute, placed to mislead others (**spoofing / layering**); trading to create a false impression of price or volume; "quote stuffing" to slow others down. In Brazil, CVM rules (Resolução CVM 62/2022) prohibit market manipulation and fraudulent and unfair practices, and BSM monitors trading. Automated strategies are your legal responsibility, bugs included.

---

## Problem set 10

1. **BCS spread.** Let $|J|\sim\text{Exp}(\text{mean } m)$. Show that $\mathbb{E}[(|J|-s/2)^+] = m\,e^{-s/(2m)}$ and write the equation for $s$. Solve numerically for $\lambda_I=1$/s, $\lambda_J = 1/30$ per s, $m=2$ ticks, $N\in\{2,5,20\}$.
2. **Race probability.** Your cancel takes $L_c$ (deterministic). A sniper's order takes $L_s = a + E$ with $E\sim\text{Exp}(\text{mean } b)$. Compute $\mathbb{P}(\text{you win})$ for $L_c = 1$ ms, $a=0.8$ ms, $b=1.5$ ms (`hftlab`'s values), and for $L_c=2$ ms. With $N$ independent snipers, what is the probability you beat all of them?
3. **Physics.** Compute the minimum one-way latency Chicago → São Paulo through fiber, using a route length of 9,000 km and $2\times10^8$ m/s. What would it be in a straight line in vacuum? Why can't microwave links (used between Chicago and New York) cover this route?
4. **IND/WIN parity.** IND bid/ask = 130,000/130,005 with 3/3 contracts; WIN bid/ask = 130,010/130,015 with 500/500. Fees: R\$0.25/side per WIN, R\$1.25/side per IND (assume). Is there an arbitrage? Size it in contracts and R\$ (remember the 5:1 contract ratio).
5. **OU.** A spread mean-reverts with half-life 30 s and stationary standard deviation 1.5 ticks. Round-trip costs on both legs total 1.2 ticks. Discuss whether entry bands at ±2σ can be profitable, and how you would check.
6. ★ **Value of speed.** Using Problem 2 with $N=3$ snipers, compute the expected loss per jump for a market maker at latencies 0.2, 1, 2 and 5 ms, given that being sniped costs on average 1.5 ticks. Relate the result to the latency sweep in §10.3.

## Lab 10

**Notebook:** [`notebooks/10_latency.ipynb`](../notebooks/10_latency.ipynb) runs this lab step by step, with plots and exercises (open it with `jupyter lab` or in VS Code).

1. Reproduce the latency sweep (`scripts/run_experiments.py`, section 3). Then make the snipers faster (`MarketParams(sniper_base_latency=0.0002, sniper_jitter=0.0003)`) and repeat. Where is the break-even latency now?
2. **Two-instrument simulator.** Extend `hftlab` with a second book for a "big" contract (5× size) sharing the fundamental, and implement a strategy that quotes WIN using the IND book as its lead signal. Measure the lead–lag between the two books.
3. **Race logging.** Instrument `sim.py` to count races: each time the agent's cancel arrives within 2 ms of a sniper's take on the same quote, record who won and by how much. Plot the distribution of winning margins.

## Key takeaways

- Stale quotes create races; the spread pays for the race (BCS). Speed investment is an arms race.
- In `hftlab`, an information-based market maker is profitable below ~1 ms one-way latency and loses money at 20 ms.
- B3 has exact links (IND/WIN, DOL/WDO), carry links (futures/ETF/basket) and statistical links (US markets, ADRs, DI1).
- Fast is legal; misleading orders (spoofing/layering) are not.
