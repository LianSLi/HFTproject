# Module 5 — Microstructure II: inventory, liquidity and price impact

## Objectives

- Derive a dealer's reservation prices from inventory risk (the Ho–Stoll logic), the seed of Avellaneda–Stoikov.
- Explain liquidity provision as payment for immediacy (Grossman–Miller).
- Compute and interpret liquidity measures: quoted, effective and realized spread, depth, Kyle λ, Amihud ratio, resiliency.
- Know the empirical laws of price impact: concave impact of single orders, the square-root law for metaorders, long memory of order signs, and the propagator model.
- Understand why tick size changes everything (large-tick vs small-tick markets).

## Readings

**Required**
- T. Ho & H. Stoll, "Optimal dealer pricing under transactions and return uncertainty", *Journal of Financial Economics* 9(1) (1981): 47–73. Read for the idea; the notation is heavy.
- Harris, ch. 13 (dealers) and ch. 19 (liquidity).
- BBDG, ch. 10 (long-range persistence of order flow), ch. 11 (impact of market orders) and ch. 12 (impact of metaorders).

**Further**
- S. Grossman & M. Miller, "Liquidity and market structure", *Journal of Finance* 43(3) (1988).
- J.-P. Bouchaud, Y. Gefen, M. Potters & M. Wyart, "Fluctuations and response in financial markets: the subtle nature of 'random' price changes", *Quantitative Finance* 4(2) (2004): the propagator model.
- F. Lillo & J. D. Farmer, "The long memory of the efficient market", *Studies in Nonlinear Dynamics & Econometrics* 8(3) (2004).
- Y. Amihud, "Illiquidity and stock returns", *Journal of Financial Markets* 5(1) (2002).
- C. Moallemi & K. Yuan, "A model for queue position valuation in a limit order book" (working paper, 2016).

---

## 5.1 Inventory risk and reservation prices

A dealer holds inventory $q$ of an asset with mid price $s$. Over a horizon $\tau$ the price changes by $\sigma\sqrt\tau\,Z$. The dealer evaluates positions by mean–variance utility, $\mathbb{E}[W] - \frac{\gamma}{2}\mathrm{Var}[W]$. The value of holding $q$ units is

$$U(q) = qs - \frac{\gamma}{2}q^2\sigma^2\tau.$$

**Reservation bid**: the price $r^b$ at which the dealer is indifferent to buying one more unit:
$U(q+1) - r^b = U(q)$ ⇒

$$r^b = s - \frac{\gamma\sigma^2\tau}{2}(2q+1).$$

**Reservation ask**: indifferent to selling one unit, $U(q-1)+r^a = U(q)$ ⇒

$$r^a = s - \frac{\gamma\sigma^2\tau}{2}(2q-1).$$

Their midpoint is the **reservation price**

$$\boxed{\,r = s - q\,\gamma\sigma^2\tau\,}$$

**Interpretation.** A dealer who is long ($q>0$) values the asset *below* the market, so both quotes shift down: they become eager to sell and reluctant to buy. Inventory risk alone creates a spread of width $\gamma\sigma^2\tau$ between reservation prices, even without adverse selection. Avellaneda–Stoikov (Module 8) derive the same reservation price from a dynamic model, plus an optimal spread that accounts for the probability of being filled.

**Inventory mean-reversion.** Skewing quotes makes inventory mean-revert: when long, you sell more often than you buy. The stronger the skew ($\gamma$), the tighter the inventory distribution and the lower the variance of P&L. The cost is fewer fills and worse prices. In the `hftlab` experiments, raising GLFT's $\gamma$ from 0.05 to 0.5 shrinks average |inventory| and the number of contracts traded.

## 5.2 Liquidity as immediacy: Grossman–Miller

Liquidity providers exist because buyers and sellers don't arrive at the same time. In Grossman and Miller (1988), an outside trader arrives with a liquidity need (must sell $i$ units now). The matching buyer arrives later. Market makers absorb the order, bear price risk in between, and are compensated by a **price concession**: they buy below expected future value. In equilibrium:

- the concession grows with risk ($\sigma^2$), risk aversion ($\gamma$) and order size $i$;
- it falls with the number of market makers $M$ (more risk-bearing capacity);
- entry into market making continues until the expected compensation just covers the cost of being a market maker (technology, capital, attention).

**HFT reading.** HFT market makers are a technology that lowered the cost of being a market maker, so the equilibrium spread fell. Menkveld (2013) documents a single HFT firm acting as a de facto market maker on Chi-X/Euronext, earning a small amount per trade on a very large number of trades, and keeping inventories tightly bounded.

## 5.3 Measuring liquidity

| Measure | Definition | Notes |
|---|---|---|
| Quoted spread | $a - b$ (also relative: $(a-b)/m$) | Large-tick assets: almost always 1 tick |
| Effective spread | $2d(p - m)$ | Includes trades inside the spread and walking the book |
| Realized spread | $2d(p - m_{t+h})$ | What liquidity providers keep |
| Depth | size at best (or within $k$ ticks) | Often in contracts or R\$ |
| Kyle's λ | slope of $\Delta p$ on signed flow | Price impact per unit |
| Amihud ratio | average of $|r_t|/\text{Volume}_t$ (daily) | Cheap proxy for low-frequency studies |
| Resiliency | speed at which spread/depth recover after a shock | Measured by impulse responses |

## 5.4 Price impact: the empirical laws

**Single market orders.** The immediate impact of a market order of volume $v$ is a concave function of $v$ (roughly $v^{0.2}$–$v^{0.5}$ in many markets). Big orders are rare, and liquidity providers adapt.

**Order signs have long memory.** Signs of market orders ($\varepsilon_t=\pm1$) are positively autocorrelated with a slowly decaying correlation $C(\ell)\sim \ell^{-\gamma_\varepsilon}$, $\gamma_\varepsilon\approx 0.5$ (Lillo & Farmer, 2004). The main reason is that large institutional orders (*metaorders*) are split into many small child orders over hours (Module 11).

**The efficiency puzzle and the propagator.** If signs are predictable and each trade had a permanent impact, prices would be predictable, contradicting the martingale property. The resolution (Bouchaud et al., 2004) is that impact is **transient**:

$$p_t = p_{-\infty} + \sum_{s<t} G(t-s)\,\varepsilon_s\,f(v_s) + \text{noise},$$

with a **propagator** $G$ that decays just fast enough to offset the long memory of $\varepsilon$, keeping prices diffusive. Liquidity providers who see that sign predictability adjust their quotes; this is why the decay exists.

**Square-root law for metaorders.** The total impact of executing a metaorder of size $Q$ over a day is, remarkably universally,

$$\boxed{\,I(Q) \approx Y\,\sigma_D\,\sqrt{\frac{Q}{V_D}}\,}$$

where $\sigma_D$ is daily volatility, $V_D$ is daily volume and $Y$ is of order 1. It holds across equities, futures, options and even bitcoin, with partial reversion after the metaorder ends (BBDG ch. 12). Consequence: costs grow like $Q^{3/2}$, which bounds the capacity of any strategy.

## 5.5 Tick size: large-tick vs small-tick markets

The ratio of tick size to the typical price fluctuation determines the character of a market.

- **Large-tick** markets (spread almost always exactly 1 tick, long queues): WIN, WDO, and many low-priced stocks. The price is "stuck" between ticks most of the time. Prices change only when a queue empties. The valuable thing is **queue position**: an order at the front of a long queue earns the spread with little adverse selection; the same order at the back is filled mostly when the queue gets wiped out, which is exactly when the price is about to move through it (Module 4, §4.6). HFT competition becomes a race to the front of new queues.
- **Small-tick** markets (spread of many ticks, thin queues): competition happens on *price*; you can improve by one tick cheaply, and queue position matters less.

On large-tick contracts, models must track queue sizes and positions (Module 7). For WIN, a 1-tick spread is 5 points ≈ 0.004% of price, tiny relative to volatility, yet it is the entire gross margin of a passive market maker, and B3 fees take about half of it for a small trader (Module 15).

## 5.6 Putting it together: the market maker's P&L identity

For fills $i$ with side $s_i$, quantity $q_i$, price $p_i$, mid $m_t$ and horizon $h$:

$$\text{P\&L} = \underbrace{\sum s_iq_i(m_{t_i}-p_i)}_{\text{spread capture}} + \underbrace{\sum s_iq_i(m_{t_i+h}-m_{t_i})}_{\text{adverse selection}} + \underbrace{\sum s_iq_i(m_T-m_{t_i+h})}_{\text{inventory}} \;-\; \text{fees}.$$

Module 4 explained the second term; this module explained the third. `scripts/lab_pnl_decomposition.py` computes all three for each strategy. Typical results:

| Strategy (per 30-min simulated session) | contracts | capture | adverse | inventory | P&L (ticks) | fees (R\$) |
|---|---|---|---|---|---|---|
| join_best | 747 | +385.8 | −385.8 | −150.2 | −150.2 | 186.8 |
| GLFT, fair value = book mid | 90 | +95.1 | −176.6 | −21.6 | −103.1 | 22.6 |
| GLFT, fair value = lead-market price | 36 | +22.3 | +2.7 | +15.5 | +40.5 | 9.1 |

Read the first row slowly. The naive quoter captures 0.5 tick on every fill, but by one second later the mid has moved against it by **exactly** what it captured, on average. In a large-tick market, a back-of-queue passive fill happens when the price moves through you. Then its unhedged inventory loses more on top. Fees take another R\$187.

---

![The P&L identity of §5.6 measured in `hftlab`. Joining the best bid and ask earns a large spread capture that adverse selection takes back entirely; fees and inventory make it a loss.](figures/fig05_pnl_decomposition.svg)

## Problem set 5

1. Derive $r^b$ and $r^a$ (§5.1). For $s=26{,}000$ ticks, $\sigma=0.6$ ticks/√s, $\tau = 30$ s, $\gamma = 0.1$, compute the reservation bid and ask for $q\in\{-3,0,3\}$.
2. **Mean reversion of inventory.** Suppose that with inventory $q$ your bid fills at rate $\lambda_b(q) = \lambda e^{-\kappa q}$ and your ask at $\lambda_a(q) = \lambda e^{\kappa q}$. Write the birth–death chain for $q$, find its stationary distribution, and show that $\mathrm{Var}(q)$ decreases in $\kappa$.
3. **Square-root law.** WIN daily volatility is 1.2% at 130,000 points. A fund must buy 2% of daily volume over the day. Estimate the impact in points and in R\$ per contract with $Y=0.8$. How does the total cost scale if the order doubles?
4. **Propagator.** Let $G(\ell) = G_0\ell^{-\beta}$ and $C(\ell)=c\,\ell^{-\gamma_\varepsilon}$. Show heuristically that prices are diffusive when $\beta = (1-\gamma_\varepsilon)/2$. (Hint: compute the variance of $p_t - p_0$ for large $t$.)
5. **Amihud.** A day with |return| = 1% and volume R\$5 billion, versus a day with |return| = 2% and volume R\$2 billion: compute both Amihud ratios. What does it mean that the second is larger?
6. **Queue position value.** A large-tick bid queue has 200 contracts. Market sell orders consume it at an average of 4 contracts/s; cancellations remove 2 contracts/s from random positions. You join at the back. Estimate (roughly) the expected time until your order is filled, assuming the price doesn't move first. Why is the answer misleading for a real market maker?
7. ★ **Grossman–Miller.** Set up a two-period model with $M$ CARA market makers (risk aversion $\gamma$), an outside seller of $i$ units at $t=1$, and a final buyer at $t=2$ who absorbs the position at a price $p_2 = v + \varepsilon$ with $\varepsilon\sim N(0,\sigma^2)$. Derive the price concession at $t=1$ and its dependence on $M$.

## Lab 5

**Notebook:** [`notebooks/05_pnl_decomposition.ipynb`](../notebooks/05_pnl_decomposition.ipynb) runs this lab step by step, with plots and exercises (open it with `jupyter lab` or in VS Code).

1. Run `python scripts/lab_pnl_decomposition.py` and reproduce the table above. Then change $h$ (the horizon in `decompose`) to 0.1 s, 10 s and 60 s. How does the split between "adverse" and "inventory" change? Why does the total stay the same?
2. In `scripts/run_experiments.py`, add GLFT rows with $\gamma\in\{0.01, 0.05, 0.2, 1, 5\}$ and plot average |inventory|, contracts traded and net P&L against $\gamma$. Identify the trade-off.

## Key takeaways

- Inventory risk produces a reservation price $r = s - q\gamma\sigma^2\tau$ and quote skewing.
- Liquidity providers are paid for immediacy; competition and technology compress that payment.
- Impact is concave and transient; metaorders follow the square-root law, which limits capacity.
- In large-tick markets like WIN and WDO, queue position is the key state variable.
- P&L = spread capture + adverse selection + inventory − fees. Always decompose.
