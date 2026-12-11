# Module 3 — Mathematical toolkit: point processes, stochastic calculus, control

## Objectives

- Use Poisson and Hawkes processes to model order arrivals.
- Apply Itô's lemma and understand quadratic variation, realized variance and microstructure noise.
- Compute first-passage probabilities for birth–death chains (queue depletion).
- Set up and solve a dynamic programming / Hamilton–Jacobi–Bellman (HJB) problem with diffusive and jump (Poisson) dynamics, under exponential (CARA) utility.
- Know the statistical pitfalls of high-frequency data.

## Readings

**Required**
- CJP, ch. 5 (stochastic optimal control and stopping) and Appendix A (stochastic calculus).
- BBDG, ch. 9 (time clustering and Hawkes processes).

**Further**
- S. Shreve, *Stochastic Calculus for Finance II* (Springer, 2004), ch. 3–4 and 11 (jump processes).
- H. Pham, *Continuous-time Stochastic Control and Optimization with Financial Applications* (Springer, 2009).
- E. Bacry, I. Mastromatteo & J.-F. Muzy, "Hawkes processes in finance", *Market Microstructure and Liquidity* 1(1) (2015).
- L. Zhang, P. Mykland & Y. Aït-Sahalia, "A tale of two time scales", *JASA* 100 (2005), on realized variance with microstructure noise.

---

## 3.1 Poisson processes: the default model for order arrivals

A counting process $N_t$ is **Poisson with intensity $\lambda$** if it has independent increments and $N_{t+h}-N_t \sim \text{Poisson}(\lambda h)$. Equivalently, inter-arrival times are i.i.d. $\text{Exp}(\lambda)$, and

$$\mathbb{P}(N_{t+dt}-N_t = 1 \mid \mathcal{F}_t) = \lambda\,dt + o(dt).$$

Facts you will use constantly:

- **Superposition.** Independent Poisson processes with intensities $\lambda_i$ add up to a Poisson process with intensity $\sum_i\lambda_i$. (Buy and sell market orders → all market orders.)
- **Thinning.** If each event is kept independently with probability $p$, the kept events form a Poisson process with intensity $p\lambda$. This is why a limit order at distance $\delta$ from the mid gets filled at rate $\lambda(\delta) = \Lambda \cdot \mathbb{P}(\text{a market order reaches depth} \ge \delta)$.
- **Compensator.** $M_t = N_t - \lambda t$ is a martingale. More generally, for a predictable intensity $\lambda_t$, $N_t - \int_0^t\lambda_s\,ds$ is a martingale. This is the key to writing HJB equations with jumps.
- **Simulation.** Draw $\text{Exp}(\lambda)$ waiting times. That is exactly what `hftlab/sim.py` does, using an event queue.

**The fill-intensity model.** Avellaneda–Stoikov assume market orders arrive at rate $\Lambda$ and that the depth they reach has an exponential tail, so a quote at distance $\delta$ is hit at rate

$$\lambda(\delta) = A e^{-k\delta}.$$

You will calibrate $A$ and $k$ in Module 8. It is a modeling choice, not a law. Power laws are also common.

## 3.2 Hawkes processes: clustering and self-excitation

Order flow clusters: trades trigger trades. A **Hawkes process** has intensity

$$\lambda_t = \mu + \sum_{t_i < t} \phi(t - t_i), \qquad \phi \ge 0.$$

With an exponential kernel $\phi(u) = \alpha e^{-\beta u}$, the **branching ratio** is $n = \int_0^\infty \phi = \alpha/\beta$. Each event "gives birth" on average to $n$ children. For $n<1$ the process is stationary with mean intensity

$$\bar\lambda = \frac{\mu}{1-n}.$$

*Proof sketch.* Take expectations: $\bar\lambda = \mu + \bar\lambda \int_0^\infty\phi(u)\,du = \mu + n\bar\lambda$.

**Empirical fact.** Fitted on high-frequency data, $n$ is often close to 1 ("near-criticality"): most events are triggered by other events rather than by exogenous news (Hardiman, Bercot & Bouchaud, 2013; Bacry et al., 2015). Mutually exciting (multivariate) Hawkes processes model buy/sell and limit/market interactions.

**Simulation (Ogata's thinning).** With an exponential kernel, the intensity only decays between events. So: at the current time $t$, set $\bar\lambda = \lambda_{t^+}$, draw $w\sim\text{Exp}(\bar\lambda)$, move to $t+w$, accept the candidate with probability $\lambda_{t+w}/\bar\lambda$, and repeat.

**Estimation.** Maximum likelihood with log-likelihood
$\ell = \sum_i \log\lambda_{t_i} - \int_0^T \lambda_s\,ds$, which has closed form for exponential kernels via a recursion for $\sum_{j<i} e^{-\beta(t_i - t_j)}$.

![A Poisson process and a Hawkes process with the same average rate. In the Hawkes process every event raises the intensity, which then decays at rate β, so events cluster as order flow does.](figures/fig03_hawkes.svg)

## 3.3 Brownian motion and Itô calculus

The "efficient price" is usually modeled as $dS_t = \mu\,dt + \sigma\,dW_t$ (arithmetic Brownian motion, natural at intraday horizons, in ticks) or $dS_t/S_t = \mu\,dt + \sigma\,dW_t$ (geometric).

**Itô's lemma.** For $f(t,x)\in C^{1,2}$ and $dX_t = b_t\,dt + \sigma_t\,dW_t$:

$$df(t,X_t) = \left(\partial_t f + b_t\,\partial_x f + \tfrac12\sigma_t^2\,\partial_{xx} f\right)dt + \sigma_t\,\partial_x f\,dW_t.$$

**Itô with Poisson jumps.** If $X$ also jumps by $\eta$ when a Poisson process $N$ (intensity $\lambda_t$) fires:

$$df = (\dots)\,dt + \sigma\,\partial_x f\,dW + \big[f(t, X_{t^-}+\eta) - f(t,X_{t^-})\big]\,dN_t,$$

and the expected change contributes $\lambda_t\,[f(x+\eta)-f(x)]\,dt$. The HJB equations of Module 8 are built from exactly these two pieces.

**Quadratic variation and realized variance.** $[W]_t = t$, so $\sum (\Delta S)^2 \to \sigma^2 T$ as sampling becomes finer. In tick data, though, the observed price is $P_{t_i} = S_{t_i} + \varepsilon_i$ (bid–ask bounce, discreteness). Then

$$\mathbb{E}\sum_{i=1}^{n}(\Delta P)^2 = \sigma^2 T + 2n\,\mathbb{E}[\varepsilon^2],$$

which **explodes** as the sampling frequency grows. Plotting realized variance against the sampling interval (the *signature plot*) exposes the noise. Remedies: sample sparsely (1–5 min), subsample and average (Zhang–Mykland–Aït-Sahalia's two-scales estimator), or model the noise. In `hftlab`, `calibrate.estimate_sigma` samples the mid every second; Lab 3 asks you to draw the signature plot.

## 3.4 Martingales and stopping

- **Optional stopping.** If $M$ is a martingale and $\tau$ is a bounded stopping time, then $\mathbb{E}M_\tau = M_0$. No stopping rule turns a fair game into a favorable one. This kills strategies of the "exit when up" type unless there is genuine drift.
- **Gambler's ruin.** For a symmetric random walk started at $x$, the probability of hitting $b$ before $0$ is $x/b$. With up-probability $p\neq\tfrac12$ and $r=(1-p)/p$:
  $$\mathbb{P}_x(\text{hit } b \text{ first}) = \frac{1-r^x}{1-r^b}.$$
  This gives the probability that the bid queue depletes before the ask queue (Module 7).

## 3.5 Birth–death chains: the queue at the best price

Model the size $Q$ of the best bid queue as a continuous-time Markov chain with births at rate $\lambda$ (new limit orders) and deaths at rate $\mu + \theta Q$ (market orders plus cancellations, with each resting order cancelled at rate $\theta$). Things you will compute:

- the stationary distribution (for queue-size statistics);
- the distribution of the time until the queue empties (when the price moves);
- for **your** order at position $n$ in the queue, the probability of being filled before the queue empties or the price moves away. That is the quantity that matters for market makers on large-tick contracts like WIN.

The Laplace-transform method (Cont, Stoikov & Talreja, 2010) handles these first-passage problems. Module 7 develops it.

## 3.6 Stochastic optimal control

**Problem.** Choose a control $u_t$ (e.g. quote distances) to maximize $\mathbb{E}[\,G(X_T)\,]$ where the state $X$ is driven by the control. Define the value function

$$H(t,x) = \sup_{u}\ \mathbb{E}_{t,x}\left[G(X_T^u)\right].$$

**Dynamic programming principle.** Optimal behavior from $t$ onward = optimal decision now + optimal behavior later. Formally, $H(t,x) = \sup_u \mathbb{E}_{t,x}[H(t+h, X_{t+h}^u)]$. Expand with Itô (including jumps), divide by $h$, let $h\to 0$:

$$\partial_t H + \sup_u \ \mathcal{L}^u H = 0,\qquad H(T,x) = G(x),$$

where $\mathcal{L}^u$ is the generator of the controlled process. This is the **HJB equation**. A *verification theorem* says that if a smooth solution exists and the supremum is attained by an admissible feedback $u^*(t,x)$, then $H$ is the value function and $u^*$ is optimal.

**A jump-control example (a preview of Module 8).** A trader holds inventory $q$ and posts an ask at distance $\delta$ above a constant mid $s$. Each fill (Poisson rate $A e^{-k\delta}$) sells one unit for $s+\delta$. Maximizing expected cash over a short interval means maximizing the rate of profit $\delta A e^{-k\delta}$:

$$\frac{d}{d\delta}\left(\delta e^{-k\delta}\right) = 0 \ \Rightarrow\ \delta^* = \frac{1}{k}.$$

This is the risk-neutral market maker: a **monopolist facing exponential demand**. Module 8 adds risk aversion, inventory and price risk, and the answer becomes $\delta^* = \frac{1}{\gamma}\ln(1+\gamma/k) + (\text{inventory terms})$, which tends to $1/k$ as $\gamma\to0$.

**CARA utility.** $U(x) = -e^{-\gamma x}$ has constant absolute risk aversion $\gamma$. For a normal outcome $X$, $\mathbb{E}U(X) = -\exp(-\gamma(\mathbb{E}X - \tfrac{\gamma}{2}\mathrm{Var}X))$, so CARA ≈ mean–variance with penalty $\tfrac{\gamma}{2}\mathrm{Var}$. CARA also makes wealth separate out of value functions ($H = -e^{-\gamma(x + \theta(t,q,s))}$), which is why it's used throughout HFT models.

## 3.7 Statistics on high-frequency data: traps

1. **Overlapping samples.** Regressing 10-second-ahead returns on signals sampled every second creates strongly autocorrelated residuals. Naive t-statistics are inflated roughly by $\sqrt{\text{overlap}}$. Use non-overlapping samples or Newey–West/HAC standard errors.
2. **Heavy tails and jumps.** Returns are far from normal at short horizons. Use robust estimators, report medians and quantiles, and winsorize carefully.
3. **Intraday seasonality.** Volume, spreads and volatility follow a U-shape across the day, with spikes at macro announcements and at US market open. Normalize by time of day.
4. **Event time vs clock time.** Sampling every $n$ trades or every price change often gives better-behaved statistics than sampling every $x$ seconds.
5. **Multiple testing.** Trying 1,000 signal variants and keeping the best manufactures significance. Track the number of trials; Module 12 covers deflated Sharpe ratios.
6. **Look-ahead.** Using any information time-stamped after your decision time. In HFT this includes using the *exchange* timestamp when you would only have seen the data after your feed latency.

---

## Problem set 3

1. **Thinning.** Buy market orders arrive at rate $\Lambda = 2$/s. Their size $V$ (in contracts) is geometric with mean 3, and the queue at the best ask has 10 contracts. Ignoring other events, at what rate does the best ask level get fully consumed in one shot?
2. **Hawkes.** For $\mu=0.5$/s and an exponential kernel with $\alpha=2.4$/s, $\beta=3$/s, compute the branching ratio and the mean intensity. What happens as $\alpha\uparrow\beta$?
3. **Itô.** Let $dS = \sigma dW$ and $X_t = e^{-\gamma(x + q S_t)}$ for constants $x, q$. Compute $dX_t$ and $\mathbb{E}[X_T]$.
4. **Signature plot.** With $P_i = S_{t_i}+\varepsilon_i$, $\varepsilon$ i.i.d. with variance $\eta^2$ and independent of $S$, show $\mathbb{E}\sum_{i=1}^n (P_i - P_{i-1})^2 = \sigma^2 T + 2n\eta^2$. For $\sigma = 0.6$ ticks/$\sqrt{s}$, $\eta=0.25$ tick and $T=1800$ s, at what sampling interval is half of measured realized variance noise?
5. **Gambler's ruin for queues.** The best bid queue has $x$ units and the best ask queue has $y$ units. Each event removes one unit from the bid with prob. $p$ or from the ask with prob. $1-p$ (ignore additions). Find the probability that the bid empties first. Interpret for $p=\tfrac12$.
6. **Risk-neutral quoting.** Re-derive $\delta^*=1/k$. Now suppose each fill also costs a fee $c$. Show that $\delta^* = c + 1/k$.
7. ★ **HJB with one jump control.** A trader must sell 1 unit before $T$. The mid is constant $s$, an ask at distance $\delta$ fills at rate $Ae^{-k\delta}$, and unsold inventory at $T$ is worth $s - \kappa$. Write the HJB for $v(t) = $ expected excess revenue (above $s$) while holding the unit, solve for $\delta^*(t)$, and describe its behavior as $t\to T$.

## Lab 3

1. **Hawkes simulator.** Implement Ogata thinning for an exponential-kernel Hawkes process. Simulate 1 hour with $\mu=0.3$, $\alpha=0.8$, $\beta=1.0$; check that the empirical mean intensity ≈ $\mu/(1-n)$. Fit $(\mu,\alpha,\beta)$ by maximum likelihood (`scipy.optimize.minimize` on the negative log-likelihood) and compare.
2. **Signature plot on simulated data.**
   ```python
   from hftlab import Simulation
   import numpy as np
   sim = Simulation(None, seed=1); sim.run(); n = sim._ns
   t, mid = sim.sample_t[:n], sim.sample_mid[:n]
   for dt in (0.1, 0.2, 0.5, 1, 2, 5, 10, 30, 60):
       step = int(round(dt / 0.1))
       r = np.diff(mid[::step]); print(dt, (r**2).sum() / (t[-1] - t[0]))
   ```
   Plot realized variance per second against `dt`. Explain the shape using §3.3. Then repeat with `sim.sample_V` (the fundamental, observed without noise).
3. **Birth–death queue.** Simulate the bid-queue chain of §3.5 with $\lambda=3$, $\mu=1$, $\theta=0.1$ and estimate the mean time to depletion from $Q_0 = 20$.

## Key takeaways

- Poisson for arrivals; thinning gives fill rates; Hawkes for clustering (branching ratio near 1 in real markets).
- Itô with jumps is the language of HFT models.
- Realized variance needs care: microstructure noise dominates at high sampling frequency.
- HJB = dynamic programming in continuous time. CARA utility makes HFT control problems tractable.
- High-frequency statistics are full of traps: overlap, seasonality, multiple testing, look-ahead.
