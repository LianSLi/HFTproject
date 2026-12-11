# Module 4 — Microstructure I: information and adverse selection

## Objectives

- Decompose the bid–ask spread into order-processing, inventory and adverse-selection components.
- Derive the Glosten–Milgrom spread and the Kyle equilibrium (price impact λ).
- Estimate spreads from trade data (Roll) and measure adverse selection (effective vs realized spread, markouts, PIN/VPIN).
- Explain why a slow market maker loses money even though it "earns the spread".

## Readings

**Required**
- L. Glosten & P. Milgrom, "Bid, ask and transaction prices in a specialist market with heterogeneously informed traders", *Journal of Financial Economics* 14(1) (1985): 71–100.
- A. Kyle, "Continuous auctions and insider trading", *Econometrica* 53(6) (1985): 1315–1335 (sections 1–3).
- Harris, ch. 10 (informed traders) and ch. 14 (bid/ask spreads).

**Further**
- M. O'Hara, *Market Microstructure Theory* (Blackwell, 1995), ch. 3–4.
- FPR, the chapters on asymmetric information.
- R. Roll, "A simple implicit measure of the effective bid–ask spread", *Journal of Finance* 39(4) (1984).
- D. Easley, N. Kiefer, M. O'Hara & J. Paperman, "Liquidity, information, and infrequently traded stocks", *Journal of Finance* 51(4) (1996): the PIN model.
- D. Easley, M. López de Prado & M. O'Hara, "Flow toxicity and liquidity in a high-frequency world", *Review of Financial Studies* 25(5) (2012): VPIN. Read together with T. Andersen & O. Bondarenko's critique, "VPIN and the flash crash", *Journal of Financial Markets* 17 (2014).
- BBDG, ch. 16 (the Kyle model).

---

## 4.1 Why is there a spread?

Even in a perfectly competitive market, a liquidity provider quotes a bid below and an ask above its estimate of value. The classical decomposition (Stoll, 1989; Huang & Stoll, 1997):

1. **Order-processing costs**: fees, technology, labor. In Brazil, B3 fees alone are about half a tick per WIN round trip for an individual (Module 15).
2. **Inventory costs**: holding an unwanted position exposes the market maker to price risk. They need compensation and skew quotes to unload (Module 5, Module 8).
3. **Adverse selection**: some counterparties know more. A market maker who trades with them loses on average and must recover it from the uninformed. *This is the dominant cost for HFT market makers.*

## 4.2 The Glosten–Milgrom model

**Setup.** The asset's value $V\in\{V_L,V_H\}$, with $\pi=\mathbb{P}(V=V_H)$. Traders arrive one at a time. With probability $\mu$ the trader is **informed** (knows $V$, buys if $V_H$, sells if $V_L$). With probability $1-\mu$ the trader is a **noise trader** who buys or sells with probability ½ each. A competitive, risk-neutral market maker posts an ask $a$ and a bid $b$ and makes zero expected profit *conditional on each trade*:

$$a = \mathbb{E}[V \mid \text{buy}], \qquad b = \mathbb{E}[V\mid\text{sell}].$$

**Derivation.** $\mathbb{P}(\text{buy}\mid V_H) = \mu + \tfrac{1-\mu}{2} = \tfrac{1+\mu}{2}$ and $\mathbb{P}(\text{buy}\mid V_L) = \tfrac{1-\mu}{2}$. By Bayes,

$$\pi_{\text{buy}} = \frac{\pi(1+\mu)}{\pi(1+\mu) + (1-\pi)(1-\mu)} = \frac{\pi(1+\mu)}{1+\mu(2\pi-1)},\qquad a = V_L + (V_H-V_L)\,\pi_{\text{buy}}.$$

Symmetrically, $\pi_{\text{sell}} = \dfrac{\pi(1-\mu)}{1-\mu(2\pi-1)}$ and $b = V_L + (V_H-V_L)\,\pi_{\text{sell}}$. At $\pi=\tfrac12$:

$$\boxed{\,a - b = \mu\,(V_H - V_L)\,}$$

**Lessons.**

- The spread is proportional to the **share of informed traders** $\mu$ and to the **size of the information** $V_H - V_L$. It exists even with zero costs and risk-neutral, competitive market makers.
- **Prices learn.** After each trade the market maker updates $\pi \leftarrow \pi_{\text{buy}}$ or $\pi_{\text{sell}}$. The spread narrows as $\pi\to 0$ or 1. Order flow *is* information.
- **The zero-profit condition hides a transfer.** The market maker loses to the informed and wins from noise traders. Noise traders pay the adverse-selection cost. Lab 4 verifies this numerically.
- **Market breakdown.** If $\mu$ is large and the market maker also has costs, the spread can become so wide that noise traders leave and the market shuts down (an early version of the "market for lemons").

**HFT reading.** Replace "informed trader" by "a trader who saw the S&P futures move 2 ms ago" and "market maker" by "you, with a quote resting in WIN". Short-lived public information, held for a few milliseconds by the fastest participants, works exactly like private information in Glosten–Milgrom.

![Glosten–Milgrom. Left: the spread is proportional to the share of informed traders. Right: on one simulated path the quotes learn the true value and the spread narrows.](figures/fig04_glosten_milgrom.svg)

## 4.3 The Kyle model (one period)

**Setup.** Value $v\sim N(p_0,\Sigma_0)$. An insider who knows $v$ submits market order $x$. Noise traders submit $u\sim N(0,\sigma_u^2)$ independent of $v$. A competitive market maker sees only the total flow $y = x+u$ and sets $p = \mathbb{E}[v\mid y]$.

**Equilibrium (linear).** Guess $x = \beta(v - p_0)$ and $p = p_0 + \lambda y$.

- *Insider:* maximize $\mathbb{E}[(v-p)x\mid v] = x(v - p_0 - \lambda x)$ ⇒ $x = \dfrac{v-p_0}{2\lambda}$, so $\beta = \dfrac{1}{2\lambda}$.
- *Market maker:* projection theorem gives $\lambda = \dfrac{\mathrm{Cov}(v,y)}{\mathrm{Var}(y)} = \dfrac{\beta\Sigma_0}{\beta^2\Sigma_0 + \sigma_u^2}$.

Solving the two equations:

$$\boxed{\,\lambda = \frac{1}{2}\sqrt{\frac{\Sigma_0}{\sigma_u^2}},\qquad \beta = \sqrt{\frac{\sigma_u^2}{\Sigma_0}}\,}$$

The insider's expected profit is $\tfrac12\sqrt{\Sigma_0}\,\sigma_u$, which the noise traders pay. Half of the private information gets into the price: $\mathrm{Var}(v\mid y) = \Sigma_0/2$.

**Kyle's lambda** is price impact per unit of signed order flow; $1/\lambda$ is the market's **depth**. More noise trading makes the market deeper. More private information makes it shallower. The insider scales up with noise ($\beta\propto\sigma_u$), hiding in the crowd. In the continuous-time version (Kyle 1985, section 4), the insider trades gradually and the price converges to $v$ by the end.

**Empirically**, regressing price changes on signed order flow, $\Delta p = \lambda\cdot\text{OFI} + \varepsilon$, recovers a Kyle-style lambda. Cont, Kukanov and Stoikov (2014) find the slope is inversely proportional to depth (Module 9). Lab 9 reproduces this in `hftlab`.

## 4.4 Estimating the spread from prices: Roll (1984)

If the efficient price is a random walk and trades print at $m_t \pm s/2$ with independent, equally likely signs, then

$$\mathrm{Cov}(\Delta p_t,\Delta p_{t-1}) = -\frac{s^2}{4} \ \Rightarrow\ \hat s = 2\sqrt{-\widehat{\mathrm{Cov}}}.$$

This is useful when you only have trade prices. It fails when the covariance is positive (trade signs are autocorrelated in reality; see Module 6).

## 4.5 Measuring adverse selection in data

For a trade at time $t$ with price $p$, mid $m_t$ just before it and aggressor sign $d=+1$ (buy) or $-1$ (sell), define, for a horizon $h$:

| Measure | Formula | Meaning |
|---|---|---|
| Effective spread | $ES = 2d\,(p - m_t)$ | what the taker paid vs the mid |
| Realized spread | $RS = 2d\,(p - m_{t+h})$ | what the maker kept after $h$ |
| Price impact | $PI = 2d\,(m_{t+h} - m_t)$ | how far the mid moved in the taker's direction |

with the identity $ES = RS + PI$.

**Markouts.** From the market maker's side, the *markout* of a passive fill at horizon $h$ is $s\,(m_{t+h} - p)$ for maker side $s$, in ticks per contract. Plotting markouts against $h$ (100 µs, 1 ms, 10 ms, 100 ms, 1 s, 10 s, ...) is the most important diagnostic an HFT market maker has. A good market maker's markouts start at about +½ spread and stay positive. A picked-off market maker's markouts go negative within milliseconds.

**In `hftlab`** (Module 8 results), the naive strategy captures +0.52 ticks per fill at the moment of the fill, but its 10-second markout is negative. A GLFT quoter using the book mid has 1-second markouts around −0.9 ticks: it is systematically filled just before the price moves against it.

**PIN and VPIN.** Easley et al. (1996) estimate the *probability of informed trading* from daily counts of buys and sells using a mixture model:

$$\text{PIN} = \frac{\alpha\mu}{\alpha\mu + 2\varepsilon},$$

where $\alpha$ is the probability of an information event, $\mu$ the informed arrival rate and $\varepsilon$ the uninformed arrival rate per side. VPIN (Easley, López de Prado & O'Hara, 2012) is a volume-clock version for high-frequency use. It is popular, but read the Andersen–Bondarenko critique before trusting it.

## 4.6 What this means for an HFT market maker

1. **You must price adverse selection.** Your spread must cover expected losses to better-informed counterparties, plus fees and inventory costs.
2. **Speed reduces adverse selection.** The faster you update quotes after public information arrives, the fewer stale quotes you leave for snipers. This is the economic case for colocation (Module 10, Module 13).
3. **Better fair value reduces adverse selection.** If your estimate of value already includes the lead market, the imbalance and the recent flow, fewer trades are "informed relative to you" (Module 9).
4. **The winner's curse of passive fills.** In a large-tick market (WIN, WDO), your bid gets fully filled precisely when the whole queue is consumed, which is often when the price is about to drop. Being filled is bad news, conditionally.
5. **Know your counterparties.** Exchanges and brokers that segment flow (e.g. retail flow internalization in the US) exist because uninformed flow is valuable to market makers. Retail flow is, on average, the least toxic.

---

## Problem set 4

1. **Glosten–Milgrom, general prior.** Derive $a$ and $b$ for general $\pi$ and show that the spread is maximized at $\pi = \tfrac12$. Compute the spread for $\mu=0.3$, $V_H-V_L = 10$ ticks, $\pi = 0.8$.
2. **GM with elastic noise traders.** Suppose noise traders trade only if the half-spread is below $c$. Show there's a threshold $\mu^*$ above which the market breaks down, and compute it.
3. **GM with fees.** The market maker pays a fee $f$ per trade. Show that the zero-profit ask becomes $a = \mathbb{E}[V\mid\text{buy}] + f$. With $V_H - V_L = 2$ ticks, $\mu=0.1$, what is the spread in ticks when $f=0.25$ ticks? Compare with the WIN tick-size constraint (the spread can't be below 1 tick).
4. **Kyle.** Verify the equilibrium. Compute the insider's expected profit and $\mathrm{Var}(v\mid y)$. What happens to $\lambda$ and to insider profits when $\sigma_u$ doubles?
5. **Kyle meets data.** On some market, regressing 1-second mid changes (in ticks) on 1-second signed volume (in contracts) gives slope 0.002 ticks/contract. What depth does that imply? If you need to buy 500 contracts quickly, roughly how much impact do you expect?
6. **Roll.** Show the covariance result of §4.4, and explain why positive autocorrelation of trade signs biases Roll's estimate downward.
7. **Decomposition.** A buy market order trades at 101 when the mid is 100.5. One second later the mid is 101.0; ten seconds later 101.5. Compute ES, RS and PI at both horizons, and the market maker's markouts.
8. ★ **Toxic flow and quote width.** In a GM-style model, a fraction $\mu$ of trades come from snipers who trade only when your quote is stale by more than $\epsilon$. The rest is noise. Your quote becomes stale with probability $p_s$ per event, and your cancellation latency determines $p_s$. Write the market maker's expected profit per trade as a function of the half-spread and $p_s$, and find the minimum half-spread for non-negative profit.

## Lab 4

**Notebook:** [`notebooks/04_glosten_milgrom.ipynb`](../notebooks/04_glosten_milgrom.ipynb) runs this lab step by step, with plots and exercises (open it with `jupyter lab` or in VS Code).

1. Run `python scripts/lab_glosten_milgrom.py`. Confirm that (a) the spread equals $\mu(V_H-V_L)$ at $\pi=\tfrac12$; (b) it narrows with learning; (c) total market-maker P&L ≈ 0, with losses to the informed balanced by gains from noise traders.
2. Modify the script so the market maker charges an extra fee $f$ on each side and show that noise traders' losses grow by exactly $f$ per trade.
3. **Markouts in `hftlab`.** Run
   ```python
   from hftlab import Simulation, JoinBest
   sim = Simulation(JoinBest(), seed=3); r = sim.run()
   import numpy as np
   for h in (0.001, 0.01, 0.1, 1, 5, 10, 30):
       mk = [s*(sim._mid_at(t+h) - p) for (t, s, p, q, maker, m) in sim.agent_fills if maker]
       print(h, np.mean(mk))
   ```
   Plot the markout curve. At which horizon does it turn negative? Repeat for `GLFT(..., source="ref")` (Module 8 shows how to get the parameters) and compare.

## Key takeaways

- Spread = processing + inventory + adverse selection. For HFT market makers, adverse selection dominates.
- Glosten–Milgrom: spread ∝ share of informed × size of information. Kyle: price impact λ = ½√(Σ₀/σᵤ²).
- Effective spread = realized spread + price impact. Markout curves are the key diagnostic.
- Speed and better fair-value estimates are, economically, tools for reducing adverse selection.
