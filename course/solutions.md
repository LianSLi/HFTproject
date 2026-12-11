# Solutions to selected problems

Numerical answers were computed with code (see the problem's lab or `hftlab`). Try each problem for at least 30 minutes before reading its solution.

---

## Module 2

**2.1 Cost of carry.** $F = 130{,}000\times1.12^{40/252} = 132{,}359.7$. Basis ≈ 2,360 points = R\$471.94 per WIN contract (×0.20).

**2.3 Daily settlement.** Mon: (5,520.0 − 5,500.0) × 10 = +R\$200. Tue: (5,490.5 − 5,520.0) × 10 = −R\$295. Wed: (5,505.0 − 5,490.5) × 10 = +R\$145. Total +R\$50 = (5,505 − 5,500) × 10. ✓

**2.4 Leverage.** Daily P&L sd = 10 × R\$26,000 × 1.2% = R\$3,120. P(loss > R\$2,000) = P(Z > 0.641) ≈ **26%** per day. With this much leverage, one bad day in four wipes out the margin.

**2.5 Spread cost.** Each round trip costs 1 tick (R\$1) + R\$0.50 fees = R\$1.50. That's 20 × 1.50 × 21 = **R\$630/month**. The trader needs a gross edge of 1.5 ticks per round trip (mid-to-mid) to break even.

**2.7 Roll.** $\Delta p_t = \Delta m_t + \frac s2(\varepsilon_t-\varepsilon_{t-1})$. The covariance of consecutive changes comes only from the shared $\varepsilon_{t-1}$: $\mathrm{Cov} = \frac{s^2}{4}\mathrm{Cov}(\varepsilon_t-\varepsilon_{t-1},\varepsilon_{t-1}-\varepsilon_{t-2}) = -\frac{s^2}{4}\mathrm{Var}(\varepsilon) = -\frac{s^2}{4}$.

## Module 3

**3.1 Thinning.** P(V ≥ 10) for a geometric with mean 3 (p = 1/3) is $(2/3)^9 = 0.026$. Rate = 2 × 0.026 = **0.052 per second** (about once every 19 s).

**3.2 Hawkes.** n = α/β = 0.8; mean intensity 0.5/0.2 = **2.5/s**. As α ↑ β, n → 1 and the mean intensity diverges: the process approaches criticality.

**3.4 Signature plot.** Expand $\Delta P = \Delta S + \varepsilon_i - \varepsilon_{i-1}$. Each term contributes $\mathbb{E}(\Delta S)^2 + 2\eta^2$, and summing gives $\sigma^2T + 2n\eta^2$. With σ²T = 0.36 × 1800 = 648 and 2nη² = 0.125n, the two are equal at n = 5,184 samples, i.e. a sampling interval of **0.35 s**. Sampling faster than that, noise dominates the measured variance.

**3.5 Queue race.** With no additions, the bid empties first iff $x$ "bid" events occur before $y$ "ask" events, i.e. at least $x$ successes in the first $x+y-1$ trials: $\sum_{j=x}^{x+y-1}\binom{x+y-1}{j}p^j(1-p)^{x+y-1-j}$. For $p=\tfrac12$ it depends only on $(x,y)$, and the smaller queue is more likely to empty first, which is the intuition behind the imbalance signal.

**3.6 Fees.** Maximize $(\delta-c)e^{-k\delta}$: the derivative is $e^{-k\delta}(1-k(\delta-c)) = 0$, so $\delta^* = c+1/k$.

**3.7 Liquidation HJB.** Let $v(t)$ be the expected excess revenue over $s$. HJB: $v' + \sup_\delta Ae^{-k\delta}(\delta - v) = 0$, $v(T) = -\kappa$. FOC: $\delta^* = v + 1/k$. Substituting, $v' + \frac{A}{ke}e^{-kv} = 0$. With $w = e^{kv}$: $w' = -A/e$, so
$v(t) = \frac1k\ln\!\big(e^{-k\kappa} + \frac Ae (T-t)\big)$ and $\delta^*(t) = v(t)+\frac1k$. As $t\to T$, $\delta^*\to\frac1k-\kappa$: you lower your ask as the deadline approaches, even below the mid if $\kappa>1/k$.

## Module 4

**4.1.** $\pi_{buy} = \frac{\pi(1+\mu)}{1+\mu(2\pi-1)}$, $\pi_{sell} = \frac{\pi(1-\mu)}{1-\mu(2\pi-1)}$. For $\mu = 0.3$, $\pi=0.8$: $\pi_{buy} = 0.8814$, $\pi_{sell}=0.6829$, so the spread is $10\times0.1985 = $ **1.98 ticks**, versus 3 ticks at $\pi = \tfrac12$. Uncertainty is maximal at ½, and so is the spread.

**4.3 Fees.** Zero profit requires $a = \mathbb{E}[V|\text{buy}] + f$ and $b = \mathbb{E}[V|\text{sell}] - f$, so the spread is $\mu\Delta V + 2f = 0.2 + 0.5 = 0.7$ ticks. The tick size forces at least 1 tick, so the market maker at the best earns a **rent** above zero profit. In equilibrium that rent is competed away through *queue position* (speed) rather than price, which is exactly the large-tick dynamic of Modules 5 and 7.

**4.4.** Doubling $\sigma_u$ halves λ (a deeper market) and doubles the insider's profit $\frac12\sqrt{\Sigma_0}\sigma_u$, while price informativeness is unchanged ($\mathrm{Var}(v|y) = \Sigma_0/2$).

**4.5.** Depth = 1/0.002 = **500 contracts per tick**, so buying 500 contracts quickly moves the price by about 1 tick under the linear model. Real impact is concave and partly transient.

**4.7.** ES = 2(101 − 100.5) = 1 tick. At 1 s: RS = 2(101 − 101) = 0 and PI = 1. At 10 s: RS = 2(101 − 101.5) = −1 and PI = 2. The maker sold at 101, so its markouts are 0 at 1 s and −0.5 at 10 s.

## Module 5

**5.1.** γσ²τ = 0.1 × 0.36 × 30 = 1.08 ticks. r = s − 1.08q: for q = −3, 0, 3 that is s + 3.24, s, s − 3.24. Reservation bid/ask: $s - 0.54(2q\pm1)$. For q = 0: s ∓ 0.54. For q = 3: bid s − 3.78, ask s − 2.70.

**5.3.** Impact ≈ 0.8 × 1.2% × √0.02 = 0.136% ≈ **176 points ≈ R\$35 per WIN contract**. Doubling the order multiplies per-contract impact by √2 and total cost by $2^{3/2}\approx2.8$.

**5.6.** Roughly, the 200 contracts ahead are consumed by 4/s of market orders plus the share of cancellations that happen ahead of you (~1/s on average): around 40 s. Misleading because (i) the price will often move before then, and (ii) the fill, when it comes, is likely when the whole queue is being wiped out, i.e. adverse.

## Module 6

**6.1.** After Add(5, buy, 101, 3): it trades 2 @ 101 against order 4 (aggressor: buy), and the remaining 1 rests as the best bid at 101. After Cancel(2): bids 101×1, 100×5; asks 102×4. Add(6, sell, 100, 6) trades 1 @ 101 against order 5 and 5 @ 100 against order 1 (aggressor: sell). Final book: no bids; asks 102×4. (Reproduced with `hftlab.lob.OrderBook`.)

**6.4.** In January (US standard time, UTC−5) 8:30 ET = 13:30 UTC = **10:30 Brasília**. In July (UTC−4) it's 12:30 UTC = **9:30 Brasília**.

**6.5.** (120,000 + 115,000) messages / 4,000 fills ≈ 59 orders+cancels per fill; counting only new orders, 30 orders per fill.

## Module 7

**7.3.** $\frac2\pi\arctan(3) = 0.795$; $(10,10)\to0.5$; $\frac2\pi\arctan(1/8)=0.079$.

**7.5.** With $m$ orders ahead, the next "ahead" order leaves at rate $\mu + \theta m$ (a market order takes the front, or any of the $m$ cancels). Expected time $=\sum_{m=1}^{n}\frac1{\mu+\theta m}$, plus the time for your own order to be hit once at the front, $1/\mu$.

## Module 8

**8.1.** $c_1$ for k = 1.33: γ = 0.01 → 0.749; 0.05 → 0.738; 0.5 → 0.638; 5 → 0.312. The limit as γ → 0 is 1/k = 0.752.

**8.2.** (σ = 0.83, τ = 30, γ = 0.1, k = 1.33, s = 26,000.5)

| q | r | bid | ask | rounded |
|---|---|---|---|---|
| −2 | 26,004.63 | 26,002.88 | 26,006.39 | 26,002 / 26,007 |
| 0 | 26,000.50 | 25,998.74 | 26,002.26 | 25,998 / 26,003 |
| 2 | 25,996.37 | 25,994.61 | 25,998.13 | 25,994 / 25,999 |

With τ = 30 s, A–S quotes about 1.8 ticks from fair value on each side, which is why it trades rarely in `hftlab`.

**8.3.** γ = 0.05: c₁ = 0.738, c₂ = 0.309, half-spread = 0.867 ticks, skew = 0.258 ticks/contract, so the bid moves one full tick lower at q ≈ 3.9. γ = 0.5: c₁ = 0.638, c₂ = 1.054, half-spread = 1.078, skew = 0.879, one tick at q ≈ 1.1.

**8.5.** $q^* = \mu/(\gamma\sigma^2) = 0.02/(0.05\times0.64) = 0.625$ contracts: hold a small long position.

**8.8.** The bid problem becomes $\max Ae^{-k\delta}(1-e^{-\gamma(\delta - f - (s-r^b))})$, so the markup shifts by $f$. With $f=0.25$ tick and $c_1\approx0.74$, the optimal half-spread exceeds the half-tick that joining the best gives you on WIN. Joining the best is then only rational if your fair value tells you that you're being filled by uninformed flow.

## Module 10

**10.1.** $\mathbb{E}(|J|-s/2)^+ = \int_{s/2}^\infty (x-s/2)\frac1me^{-x/m}dx = m e^{-s/(2m)}$. Solving $\lambda_I s/2 = \lambda_J\frac{N-1}{N}me^{-s/(2m)}$ gives s* = 0.066, 0.104, 0.123 ticks for N = 2, 5, 20. The spread rises with the number of racers. Here it's below one tick, so on a large-tick market the tick constraint binds and competition moves to the queue.

**10.2.** $P(\text{win}) = P(a+E>L_c) = e^{-(L_c-a)/b}$ for $L_c>a$: 0.875 at 1 ms, 0.449 at 2 ms. Against N independent snipers: $P^N$. In `hftlab` the agent's cancel takes 2 × one-way latency, so this explains the latency sweep: at 0.5 ms one-way you win 87.5% of single races; at 1 ms, 45%; at 2.5 ms, 6%.

**10.3.** 9,000 km / (2×10⁵ km/s) = **45 ms** one way (~90 ms round trip). Straight line in vacuum (~8,400 km): ~28 ms. Microwave needs line-of-sight towers every ~50–100 km and can't cross an ocean.

**10.4.** Buy 1 IND at 130,005 and sell 5 WIN at 130,010: both legs are R\$1 per point, so 5 points are locked in, R\$5. Fees to open: 1.25 + 5 × 0.25 = R\$2.50, and the same to close, so **≈ R\$0 net**. Size is limited by IND's 3 contracts. Fees and tiny size make the apparent arbitrage worthless for a small trader. A low-fee participant (volume tiers) would take it.

**10.6.** With 3 snipers, $P(\text{beat all}) = P^3$: 1.0 at 0.2 ms, 0.67 at 1 ms, 0.09 at 2 ms, ~0 at 5 ms. Expected loss per jump: 0, 0.50, 1.36, 1.5 ticks. That is the latency sweep's shape: a cliff between 1 and 3 ms.

## Module 11

**11.3.** Solve $\sinh(25\kappa)/\sinh(30\kappa) = \tfrac12$: κ ≈ 0.138 per minute, so λ = κ²η/σ² ≈ **2.4×10⁻⁶**.

## Module 12

**12.1.** Ahead initially 40. Trades remove 15 from ahead in all cases. Optimistic (cancels behind you): 25 ahead. Pessimistic (cancels ahead): 10 ahead. Proportional: about 25 × (40 − 15)/(55 − 15) ≈ 16 ahead, depending on the exact proportional rule.

**12.3.** SR = (120/400)√252 ≈ **4.8**; t = 0.3√60 ≈ **2.3**. After 50 trials, the best of 50 null strategies would easily show t ≈ 2.3. Not convincing; you need more days or a pre-registered test.

## Module 13

**13.1.** Each way: 8 + 3 + 1 = 12 ms of network and broker, plus 0.35 ms at the exchange and 2 ms of strategy: ≈ 26 ms round trip. Under your direct control: only the 2 ms of code (and your choice of broker and location).

**13.2.** Round trip at 10 µs/km: Campinas ~1 ms, Rio ~4.3 ms, Brasília ~10 ms (before any switching or routing overhead).

## Module 14

**14.1.** f* = 0.0005/0.004² = **31** times capital. Half-Kelly ≈ 15. For R\$100,000 that's ~R\$1.5M of notional, about 60 WIN contracts. Kelly takes your estimate of μ at face value. A 50% error in μ makes this disastrous, which is why fractional Kelly *and* hard loss limits are used.

**14.2.** $e^{-2\mu D/\sigma^2}$: D = R\$5,000 → $e^{-2}$ = 13.5%; D = R\$10,000 → $e^{-4}$ = 1.8%. A stop at around R\$8,000–10,000 would rarely trigger for a strategy that truly works, and would trigger quickly if μ were really 0.

## Module 15

**15.1.** IRRF = 1% × (300 + 80 + 900 + 120) = R\$14. Month net = R\$700; loss used R\$400; base R\$300; tax R\$60; DARF = 60 − 14 = **R\$46**; loss carried out R\$0.

**15.2.** Net edge = 0.7 − 0.5 = 0.2 ticks = R\$0.20 per round trip. R\$5,000 after tax needs R\$6,250 pre-tax, about R\$298/day, or **~1,490 round trips per day**. That is almost certainly beyond the capacity of a 0.2-tick edge.
