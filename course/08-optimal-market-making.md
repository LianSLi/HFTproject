# Module 8 — Optimal market making

## Objectives

- Derive the Avellaneda–Stoikov (A–S) quotes from the HJB equation, including the first-order condition behind the $\frac1\gamma\ln(1+\gamma/k)$ term.
- Derive the Guéant–Lehalle–Fernandez-Tapia (GLFT) reduction to a linear ODE system and its stationary closed-form approximation.
- Extend the model with a drift (alpha) signal, a running inventory penalty, and discrete ticks.
- Calibrate $\sigma$, $A$, $k$ and run the models in `hftlab`; explain every number in the results table.

## Readings

**Required**
- M. Avellaneda & S. Stoikov, "High-frequency trading in a limit order book", *Quantitative Finance* 8(3) (2008): 217–224.
- O. Guéant, C.-A. Lehalle & J. Fernandez-Tapia, "Dealing with the inventory risk: a solution to the market making problem", *Mathematics and Financial Economics* 7(4) (2013): 477–507.
- CJP, ch. 10 (market making).

**Further**
- O. Guéant, "Optimal market making", *Applied Mathematical Finance* 24(2) (2017): general intensities, closed-form approximations.
- Á. Cartea, S. Jaimungal & J. Ricci, "Buy low, sell high: a high frequency trading perspective", *SIAM Journal on Financial Mathematics* 5(1) (2014): adverse selection and short-term alpha.
- F. Guilbaud & H. Pham, "Optimal high-frequency trading with limit and market orders", *Quantitative Finance* 13(1) (2013).
- Guéant, the market-making chapters of *The Financial Mathematics of Market Liquidity*.
- hftbacktest documentation, tutorials on GLFT market making (a practitioner implementation with queue and latency modeling).

---

## 8.1 The model

- **Mid price:** $dS_t = \sigma\,dW_t$ (arithmetic Brownian motion, ticks).
- **Controls:** distances $\delta^b_t,\delta^a_t\ge0$; the agent quotes bid $S_t-\delta^b_t$ and ask $S_t+\delta^a_t$.
- **Fills:** counting processes $N^b, N^a$ with intensities $\lambda(\delta^b_t)$, $\lambda(\delta^a_t)$, where $\lambda(\delta)=Ae^{-k\delta}$ (Module 3, §3.1).
- **Inventory:** $q_t = N^b_t - N^a_t$.
- **Cash:** $dX_t = (S_t+\delta^a_t)\,dN^a_t - (S_t-\delta^b_t)\,dN^b_t$.
- **Objective (CARA):** maximize $\mathbb{E}\left[-\exp\{-\gamma(X_T + q_TS_T)\}\right]$.

## 8.2 HJB and the reservation-price ansatz

Let $u(t,x,s,q)$ be the value function. Using Itô with jumps (Module 3, §3.3):

$$\partial_t u + \tfrac12\sigma^2\partial_{ss}u + \sup_{\delta^b}\lambda(\delta^b)\big[u(t,x-s+\delta^b,s,q+1)-u\big] + \sup_{\delta^a}\lambda(\delta^a)\big[u(t,x+s+\delta^a,s,q-1)-u\big] = 0,$$

with $u(T,x,s,q) = -e^{-\gamma(x+qs)}$.

**Ansatz.** $u = -e^{-\gamma x}e^{-\gamma\theta(t,s,q)}$. Here $\theta$ is the certainty-equivalent value of holding inventory $q$. Define the **reservation prices**

$$r^b = \theta(t,s,q+1)-\theta(t,s,q),\qquad r^a = \theta(t,s,q)-\theta(t,s,q-1).$$

**Bid first-order condition.** Since $u(t,x-s+\delta,s,q+1) - u = u\left(e^{-\gamma(\delta - s + r^b)}-1\right)$ and $u<0$, the bid problem is

$$\max_{\delta}\ Ae^{-k\delta}\left(1-e^{-\gamma(\delta - (s-r^b))}\right).$$

Write $\varepsilon = \delta - (s - r^b)$, the margin over the reservation price. Differentiating: $-k(1-e^{-\gamma\varepsilon}) + \gamma e^{-\gamma\varepsilon} = 0$, so $e^{-\gamma\varepsilon} = \frac{k}{\gamma+k}$:

$$\boxed{\,\delta^{b*} = (s - r^b) + \frac1\gamma\ln\!\Big(1+\frac\gamma k\Big),\qquad \delta^{a*} = (r^a - s) + \frac1\gamma\ln\!\Big(1+\frac\gamma k\Big)\,}$$

The optimal quote is **reservation price ± a constant markup**. The markup $\frac1\gamma\ln(1+\gamma/k)$ falls from $1/k$ (the monopolist markup of Module 3, as $\gamma\to0$) toward $0$ as $\gamma$ grows: a more risk-averse agent accepts thinner margins to get filled and unload risk.

## 8.3 The Avellaneda–Stoikov approximation

Substituting the optimal controls back gives a nonlinear equation for $\theta$. A–S approximate it by its "frozen inventory" solution, i.e. the value of holding $q$ without trading until $T$:

$$\theta(t,s,q)\approx qs - \frac{\gamma\sigma^2(T-t)}{2}q^2.$$

This is exactly the mean–variance value of Module 5. Then the reservation price and the total spread are

$$\boxed{\,r = s - q\gamma\sigma^2(T-t),\qquad \delta^a+\delta^b = \gamma\sigma^2(T-t) + \frac2\gamma\ln\!\Big(1+\frac\gamma k\Big)\,}$$

**Three problems with A–S in practice.**
1. **Horizon dependence.** The spread depends on $T-t$: very wide at the start of a session, collapsing at the end. Practitioners replace $T-t$ by a fixed rolling horizon $\tau$ (`AvellanedaStoikov(tau=30)` in `hftlab`).
2. **Unbounded inventory.** Nothing stops $q$ from growing.
3. **The approximation.** The frozen-inventory $\theta$ ignores future trading. GLFT fix all three.

## 8.4 GLFT: exact solution with inventory bounds

Impose $-Q\le q\le Q$: at $q=Q$ the agent doesn't bid, at $q=-Q$ it doesn't offer. GLFT use the change of variables

$$u(t,x,s,q) = -\exp\{-\gamma(x+qs)\}\,w_q(t)^{-\gamma/k}.$$

After substituting the optimal controls, the HJB collapses to a **linear** system of ODEs (this is the magic of exponential intensities plus CARA):

$$\dot w_q(t) = \alpha q^2 w_q(t) - \eta\big(w_{q-1}(t) + w_{q+1}(t)\big),\qquad w_q(T)=1,$$

with $\alpha = \frac{k}{2}\gamma\sigma^2$, $\eta = A\left(1+\frac\gamma k\right)^{-(1+k/\gamma)}$, and the neighbors outside $[-Q,Q]$ dropped. In vector form $\dot w = Mw$ with a tridiagonal $M$, so $w(t) = e^{-M(T-t)}\mathbf 1$. The optimal quotes are

$$\delta^{b*}(t,q) = \frac1k\ln\frac{w_q(t)}{w_{q+1}(t)} + \frac1\gamma\ln\!\Big(1+\frac\gamma k\Big),\qquad \delta^{a*}(t,q) = \frac1k\ln\frac{w_q(t)}{w_{q-1}(t)} + \frac1\gamma\ln\!\Big(1+\frac\gamma k\Big).$$

**Stationary regime.** Far from $T$, $w(t)$ is dominated by the eigenvector of $M$ with the smallest eigenvalue, so the quotes become **independent of time**, which is what a market maker running all day wants. A continuous approximation of that eigenvector (Guéant, 2017) gives the closed form used in `hftlab.strategies.GLFT`:

$$\delta^{b*}\approx c_1 + \frac{2q+1}{2}\,\sigma c_2,\qquad \delta^{a*}\approx c_1 - \frac{2q-1}{2}\,\sigma c_2,$$
$$c_1 = \frac1\gamma\ln\!\Big(1+\frac\gamma k\Big),\qquad c_2 = \sqrt{\frac{\gamma}{2Ak}\Big(1+\frac\gamma k\Big)^{1+k/\gamma}}.$$

So: **half-spread** $= c_1 + \tfrac12\sigma c_2$, and **skew** per unit of inventory $= \sigma c_2$. Both are explicit in the four parameters $(\sigma, A, k, \gamma)$.

![GLFT quotes around fair value as a function of inventory, with the parameters calibrated in §8.6. A higher risk aversion γ widens the spread and skews harder.](figures/fig08_quotes.svg)

## 8.5 Extensions that matter in practice

**(a) A drift / alpha signal.** If you believe the mid drifts at rate $\mu$ over your horizon (Module 9 builds such signals), the stationary approximation becomes

$$\delta^{b*}\approx c_1 + \Big(\frac{2q+1}{2} - \frac{\mu}{\gamma\sigma^2}\Big)\sigma c_2,\qquad \delta^{a*}\approx c_1 - \Big(\frac{2q-1}{2} - \frac{\mu}{\gamma\sigma^2}\Big)\sigma c_2.$$

A drift acts exactly like **shifting your target inventory** to $q^* = \mu/(\gamma\sigma^2)$. (Compare Merton's optimal portfolio: holding = expected return / (risk aversion × variance).) An equivalent and often simpler implementation is to replace the mid $s$ by a better **fair value** $\hat s = s + \mu\tau$. That is what `source="wmid"` and `source="ref"` do in `hftlab`.

**(b) Risk-neutral with a running inventory penalty** (CJP ch. 10). Maximize $\mathbb{E}\left[X_T + q_T(S_T - \alpha q_T) - \phi\int_0^T q_u^2\,du\right]$. Here $\phi$ penalizes holding inventory *during* the day and $\alpha$ penalizes the end-of-day position. With $\lambda(\delta)=Ae^{-k\delta}$, the optimal depths are

$$\delta^{b*} = \frac1k - \big[h(t,q+1)-h(t,q)\big],\qquad \delta^{a*} = \frac1k - \big[h(t,q-1)-h(t,q)\big],$$

where $h$ solves a system of ODEs that again linearizes by an exponential change of variables. This version is popular with practitioners because $\phi$ is easier to reason about than a utility parameter.

**(c) Adverse selection.** Cartea, Jaimungal and Ricci (2014) let market orders cause jumps in the mid (informed flow) and include a short-term alpha process. The optimal policy widens on the side likely to be hit by informed flow and sometimes stops quoting altogether.

**(d) Discrete ticks and queues.** For WIN/WDO the continuous $\delta$ is a fiction: you choose among *join the best*, *one tick behind*, *improve* (when the spread is wider than one tick) or *don't quote*. And the fill rate depends on your **queue position**, not on $\delta$ alone. In practice: compute the continuous optimum, round **away** from fair value (`round_post_only`), and keep an existing order if the new target is the same price, because cancelling loses queue priority. Guilbaud & Pham (2013) treat the discrete problem with both limit and market orders.

**(e) Hysteresis.** Re-quote only when the target moves by at least a threshold. Every cancel/replace costs queue priority, message-rate budget and sometimes fees.

## 8.6 Calibration

- **$\sigma$**: realized volatility of the fair price, in ticks/√s, sampled sparsely enough to avoid the noise of Module 3, §3.3 (`calibrate.estimate_sigma`).
- **$A$, $k$**: for each distance $\delta$ from the mid, measure the rate at which market orders reach at least $\delta$; fit $\log\lambda(\delta) = \log A - k\delta$ (`calibrate.estimate_intensity`).
- **$\gamma$**: not estimated. It's a risk-appetite choice. Tune it by the trade-off between P&L, its variance and the inventory distribution.

`hftlab`'s calibration output:

| δ (ticks from mid) | 0.5 | 1.0 | 1.5 | 2.0 | 2.5 | 3.0 |
|---|---|---|---|---|---|---|
| λ(δ) per second | 1.312 | 0.083 | 0.042 | 0.016 | 0.014 | 0.008 |

giving $\sigma=0.834$, $A=0.544$/s, $k=1.33$/tick. Notice the **cliff** between 0.5 and 1.0. In a large-tick market almost all market orders stop at the best level, so the exponential fit is poor. This is a real feature of WIN-like contracts. It's one reason practitioners model "join vs. behind" directly instead of a continuous $\delta$.

![Calibrating the fill intensity λ(δ) = A e^(−kδ) on `hftlab` data. The exponential is only a rough fit: the first level fills far more often than the others.](figures/fig08_intensity.svg)

## 8.7 Results in `hftlab` and what they teach

From `results/experiments.md` (24 sessions of 30 minutes per row; 1 tick = R\$1; fees R\$0.25/contract/side; one-way latency 0.5 ms):

| strategy | net R\$/session | % sessions > 0 | contracts | capture (ticks) | markout 1 s | avg \|inv\| |
|---|---|---|---|---|---|---|
| join_best | −303.5 ± 14.0 | 0% | 761 | +0.52 | −0.02 | 2.5 |
| GLFT γ=0.05, fair = mid | −118.7 ± 12.0 | 4% | 86 | +1.07 | −1.10 | 0.9 |
| GLFT γ=0.05, fair = weighted mid | −123.0 ± 13.0 | 0% | 107 | +0.94 | −0.83 | 0.6 |
| GLFT γ=0.05, fair = lead-market price | **+23.7 ± 4.2** | **92%** | 40 | +0.58 | **+0.66** | 0.5 |
| GLFT γ=0.5, fair = mid | −75.8 ± 6.7 | 0% | 60 | +1.11 | −0.95 | 0.1 |
| GLFT γ=0.5, fair = lead-market price | +15.2 ± 2.5 | 92% | 24 | +0.65 | +0.68 | 0.1 |
| A–S γ=0.1, τ=30 s, fair = mid | −40.4 ± 4.4 | 0% | 31 | +1.44 | −1.01 | 0.0 |

**Reading the table.**

1. **The inventory model alone doesn't make money.** GLFT with the book mid quotes wider (capture ≈ 1 tick) and controls inventory well, but its fills are adversely selected (markout ≈ −1 tick). It is filled when the fundamental has moved and the book hasn't caught up yet.
2. **Information is what turns it around.** The same model with a better fair value (the lead-market price, observed with 0.5 ms delay) has *positive* markouts. It is filled mostly by noise traders, and it moves its quotes before the snipers arrive.
3. **The weighted mid barely helps here** because, in this simulated market, prices move mostly through fundamental jumps, not queue dynamics (compare Module 7, §7.4). On real large-tick data, imbalance is usually more informative. Test it, don't assume it.
4. **γ trades P&L for risk.** Raising γ from 0.05 to 0.5 cuts average |inventory| from 0.5 to 0.1 and trading volume by 40%, with lower but similarly reliable profits.
5. **The A–S finite-horizon formula** behaves like a very wide quoter early in the session.

The general lesson, true far beyond this simulator: **market-making P&L = (how well you know fair value) × (how fast you act on it) − (fees)**. The stochastic-control model tells you how to translate a fair-value estimate and a risk appetite into quotes. It doesn't supply the fair value. Module 9 is about fair value. Module 10 is about speed.

---

![Strategy comparison from `results/experiments.md` (24 simulated sessions each, fees R\$0.25 per contract per side).](figures/fig08_strategies.svg)

## Problem set 8

1. **First-order condition.** Reproduce §8.2 and show that the maximizing $\varepsilon$ is unique. Compute $c_1$ for $k=1.33$ and $\gamma\in\{0.01, 0.05, 0.5, 5\}$, and verify that $c_1\to 1/k$ as $\gamma\to0$.
2. **A–S quotes.** With $s=26{,}000.5$, $\sigma=0.83$, $k=1.33$, $\gamma=0.1$, $\tau=30$ s, compute the bid and ask (before rounding) for $q\in\{-2,0,2\}$, then round to the tick grid away from fair value.
3. **GLFT numbers.** With $A=0.544$, $k=1.33$, $\sigma=0.834$, compute the half-spread and the skew per contract for $\gamma=0.05$ and $\gamma=0.5$. At what inventory does the bid move one full tick lower than at $q=0$?
4. ★ **GLFT linearization.** Substitute $u = -e^{-\gamma(x+qs)}w_q^{-\gamma/k}$ into the HJB, plug in the optimal controls, and derive the linear ODE system with $\alpha=\frac k2\gamma\sigma^2$ and $\eta=A(1+\gamma/k)^{-(1+k/\gamma)}$.
5. **Drift as target inventory.** Show that, in the stationary approximation, adding drift $\mu$ is equivalent to replacing $q$ by $q - \mu/(\gamma\sigma^2)$. If your signal predicts $\mu = 0.02$ ticks/s with $\sigma=0.8$ and $\gamma=0.05$, what is the target inventory?
6. **Running penalty, risk-neutral.** For $\phi=0$ and $\alpha=0$ in §8.5(b), show $h\equiv0$ solves the system and the optimal depth is $1/k$. Interpret.
7. **Discrete ticks.** On a 1-tick-spread market with best bid $b$ and ask $b+1$, a continuous model asks for a bid at $b+0.3$. List your discrete options and argue which is best if (a) the bid queue is short, (b) it is very long.
8. ★ **Fees.** Add a fee $f$ per fill (paid by the market maker) to the A–S model. Show that the optimal markup becomes $f + \frac1\gamma\ln(1+\gamma/k)$. How does this interact with the 1-tick spread of WIN when $f=0.25$ tick?

## Lab 8

**Notebook:** [`notebooks/08_market_making.ipynb`](../notebooks/08_market_making.ipynb) runs this lab step by step, with plots and exercises (open it with `jupyter lab` or in VS Code).

1. Run `python scripts/run_experiments.py --quick` and reproduce the qualitative pattern of the table above.
2. **Exact GLFT.** Implement the finite-horizon GLFT solution with `scipy.linalg.expm` for $Q=5$ and plot $\delta^b(t,q)$ for several $q$ as $t$ goes from 0 to $T$. Check that the quotes converge to the stationary closed form far from $T$.
3. **Implement the drift extension** as a new `Strategy` subclass that takes a drift estimate (e.g. from the lead-lag of Module 9) and compare it with `source="ref"`.
4. **Hysteresis.** Add a parameter to `GLFT` so it keeps the current quote unless the target moves by ≥ 1 tick for at least 50 ms. Measure the effect on the message count (add a counter to `sim.py`), fills and markouts.
5. **γ frontier.** Plot mean P&L against P&L standard deviation for $\gamma\in\{0.01,0.02,0.05,0.1,0.2,0.5,1,2\}$ (fair value = ref). Which γ would you choose, and why?

## Key takeaways

- Optimal quote = reservation price ± markup $\frac1\gamma\ln(1+\gamma/k)$, with the reservation price skewed against inventory.
- GLFT: CARA + exponential fills ⇒ a linear ODE system. Far from the horizon, quotes are stationary: half-spread $c_1+\frac12\sigma c_2$, skew $\sigma c_2$ per unit of inventory.
- Signals enter as a drift, equivalently as a shifted inventory target or a better fair value.
- Large ticks and queues make the continuous model an approximation: round carefully and preserve queue priority.
- The control model converts fair value and risk appetite into quotes. Profits come from fair value and speed.
