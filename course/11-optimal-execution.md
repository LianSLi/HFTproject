# Module 11 — Optimal execution

## Objectives

- Formulate execution as a trade-off between impact cost and price risk, and solve the Almgren–Chriss model.
- Know TWAP, VWAP, implementation shortfall, and transient-impact models (Obizhaeva–Wang, propagator).
- Decide between limit and market orders when executing.
- See why execution matters to a market maker (inventory unwinds, end-of-day flattening) and as a career skill.

## Readings

**Required**
- R. Almgren & N. Chriss, "Optimal execution of portfolio transactions", *Journal of Risk* 3(2) (2001): 5–39.
- CJP, ch. 6–8 (optimal execution with continuous trading; with limit and market orders).

**Further**
- A. Obizhaeva & J. Wang, "Optimal trading strategy and supply/demand dynamics", *Journal of Financial Markets* 16(1) (2013).
- Guéant, the optimal liquidation chapters of *The Financial Mathematics of Market Liquidity*.
- R. Kissell, *The Science of Algorithmic Trading and Portfolio Management* (Academic Press, 2013).
- B. Johnson, *Algorithmic Trading and DMA* (4Myeloma Press, 2010), the chapters on execution algorithms. Very practical.

---

## 11.1 The problem

You must sell $X$ contracts by time $T$. Selling fast pushes the price down (**impact cost**). Selling slowly exposes you to random price moves (**risk**). The benchmark is the **arrival price** $S_0$. The **implementation shortfall** is $X S_0 - \sum_i n_i \tilde S_i$, the revenue you missed relative to selling everything instantly at $S_0$ with no impact.

## 11.2 Almgren–Chriss

Discretize $[0,T]$ into $N$ steps of length $\tau$. Holdings $x_0=X,\dots,x_N=0$; sales $n_k = x_{k-1}-x_k$; rate $v_k = n_k/\tau$.

- **Price:** $S_k = S_{k-1} + \sigma\sqrt\tau\,\xi_k - \tau\,g(v_k)$ with permanent impact $g(v)=\gamma v$.
- **Execution price:** $\tilde S_k = S_{k-1} - h(v_k)$ with temporary impact $h(v) = \eta v$ (plus a fixed half-spread cost, omitted here).

Then

$$\mathbb{E}[\text{cost}] = \tfrac12\gamma X^2 + \eta\sum_k \frac{n_k^2}{\tau}\ (\text{up to a small correction}),\qquad \mathrm{Var}[\text{cost}] = \sigma^2\tau\sum_k x_k^2.$$

Minimize $\mathbb{E}[\text{cost}] + \lambda\,\mathrm{Var}[\text{cost}]$. In the continuous-time limit, the Euler–Lagrange equation $\ddot x = \kappa^2 x$ with $x(0)=X$, $x(T)=0$ gives

$$\boxed{\,x(t) = X\,\frac{\sinh(\kappa(T-t))}{\sinh(\kappa T)},\qquad \kappa = \sqrt{\frac{\lambda\sigma^2}{\eta}}\,}$$

- $\lambda\to0$: $x(t) = X(1-t/T)$, a **TWAP** (constant rate), with minimal expected cost.
- $\lambda$ large: sell most of it immediately; minimal risk, high impact.
- Each $\lambda$ gives a point on the **efficient frontier** of (expected cost, variance).

`scripts/lab_execution.py` (sell 200 WIN over 30 minutes, toy parameters):

| λ | E[cost] | sd(cost) | holdings after 1, 2, 3, 4 minutes |
|---|---|---|---|
| 0 (TWAP) | 107 | 12,332 | 193, 187, 180, 173 |
| 1e-5 | 321 | 4,586 | 151, 114, 86, 65 |
| 1e-3 | 1,817 | 237 | 12, 1, 0, 0 |

(cost in ticks × contracts.)

![Almgren–Chriss: optimal liquidation schedules for increasing risk aversion λ (left) and the efficient frontier of expected cost against risk (right).](figures/fig11_execution.svg)

## 11.3 Variants

- **VWAP**: trade in proportion to the expected intraday volume curve (U-shaped), so your participation stays constant. It's the most common institutional benchmark.
- **POV** (percentage of volume): trade a fixed fraction of realized market volume.
- **Transient impact** (Obizhaeva–Wang; the propagator of Module 5): impact decays with a resilience rate. Optimal strategies then have discrete trades at the start and end plus a continuous rate in between.
- **Limit vs market orders** (CJP ch. 8): post limit orders (earn the spread, risk not being filled) and switch to market orders when falling behind schedule. The optimal policy has a "catch-up" boundary in (time, inventory) space.

## 11.4 Why a market maker cares

- **Inventory unwinds.** When a market maker's inventory hits a limit, it must decide between skewing passive quotes (slow, cheap) and crossing the spread (fast, expensive). That is a small execution problem.
- **End-of-day flattening.** Day traders and HFTs end flat. `hftlab` flattens with a market order 30 s before the end, which is crude. The capstone can do better.
- **Clients.** Banks and brokers sell execution algorithms; designing and measuring them is a large quant job market.

---

## Problem set 11

1. Derive the continuous Almgren–Chriss solution from the Euler–Lagrange equation of $\int_0^T(\eta\dot x^2 + \lambda\sigma^2x^2)\,dt$.
2. Show that the TWAP minimizes expected cost among all strategies when $\lambda=0$, and compute its variance.
3. With $\sigma=20$ ticks/√min, $\eta=0.05$, $X=200$, $T=30$ min, find the $\lambda$ for which half of the order is executed in the first 5 minutes.
4. **VWAP.** Suppose the intraday volume profile is $v(t)\propto 1 + 2(t-\tfrac12)^2$ on $[0,1]$. Write the VWAP schedule $x(t)$.
5. ★ **Limit vs market.** You must buy 1 contract within $T$. A resting bid at the best is filled at rate $\mu$; at $T$ you buy with a market order paying 1 tick more. The mid is a martingale. What is the expected saving of posting first, versus buying immediately? How does adverse selection (fills happen more when the price is falling) change the answer?

## Lab 11

**Notebook:** [`notebooks/11_execution.ipynb`](../notebooks/11_execution.ipynb) runs this lab step by step, with plots and exercises (open it with `jupyter lab` or in VS Code).

1. Run `python scripts/lab_execution.py`, add the efficient frontier plot, and mark the TWAP point.
2. In `hftlab`, replace the end-of-session market-order flatten with a schedule: start skewing quotes at $T-120$ s using a target inventory that decreases linearly to 0, and cross the spread only in the last 10 s. Compare flattening costs.

## Key takeaways

- Execution = impact vs risk. Almgren–Chriss gives sinh trajectories; λ = 0 is TWAP.
- Real impact is transient and the book is discrete, so use limit orders when ahead of schedule and market orders to catch up.
- Market makers solve small execution problems constantly; execution algorithms are a major industry.
