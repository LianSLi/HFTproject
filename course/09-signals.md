# Module 9 — Short-horizon signals and fair value

## Objectives

- Treat "fair value" as a conditional expectation and choose prediction targets correctly.
- Build book signals (imbalance, weighted mid, Stoikov's micro-price), flow signals (OFI, trade imbalance) and cross-asset lead–lag signals.
- Evaluate signals statistically and *economically* (do they improve a market maker's markouts?), without leakage or overfitting.
- Know which lead–lag relationships to investigate on B3.

## Readings

**Required**
- R. Cont, A. Kukanov & S. Stoikov, "The price impact of order book events", *Journal of Financial Econometrics* 12(1) (2014): 47–88.
- S. Stoikov, "The micro-price: a high-frequency estimator of future prices", *Quantitative Finance* 18(12) (2018): 1959–1966.
- CJP, ch. 12 (order imbalance).

**Further**
- K. Xu, M. Gould & S. Howison, "Multi-level order-flow imbalance in a limit order book" (arXiv:1907.06230, 2019).
- T. Hayashi & N. Yoshida, "On covariance estimation of non-synchronously observed diffusion processes", *Bernoulli* 11(2) (2005).
- M. Hoffmann, M. Rosenbaum & N. Yoshida, "Estimation of the lead-lag parameter from non-synchronous data", *Bernoulli* 19(2) (2013).
- Z. Zhang, S. Zohren & S. Roberts, "DeepLOB: deep convolutional neural networks for limit order books", *IEEE Transactions on Signal Processing* 67(11) (2019). Read with healthy skepticism about out-of-sample economic value.
- M. López de Prado, *Advances in Financial Machine Learning* (Wiley, 2018), chapters on labeling, cross-validation and backtest overfitting.

---

## 9.1 Fair value is a conditional expectation

A market maker wants $\hat s_t = \mathbb{E}[\,m_{t+h}\mid\mathcal{F}_t\,]$: the expected mid at a horizon $h$ comparable to the holding time of its inventory and the life of its quotes. Everything in this module is a way to estimate that expectation better than "the current mid".

Two rules:
1. **Latency-aware information sets.** $\mathcal{F}_t$ contains only what *you* will have seen at decision time: exchange events up to $t-\ell_{\text{feed}}$, not $t$. In `hftlab` the snapshot passed to the strategy is already delayed.
2. **Targets must be honest.** Predict the mid (or micro-price) at $t+h$ measured from the moment your order could reach the market, $t+\ell_{\text{order}}$. Predicting the move between $t$ and $t+\ell_{\text{order}}$ is predicting something you can't trade on.

## 9.2 Book signals

**Queue imbalance.** $I = \dfrac{Q_b - Q_a}{Q_b+Q_a}\in[-1,1]$. Module 7 explained why it predicts the direction of the next move in large-tick markets.

**Weighted mid.** $P_w = a\,\frac{Q_b}{Q_b+Q_a} + b\,\frac{Q_a}{Q_b+Q_a}$. Simple, but it is **not a martingale**: it jumps mechanically when queues change and can be noisier than the mid.

**Stoikov's micro-price.** Define $P_{\text{micro}} = \lim_{n\to\infty}\mathbb{E}[M_{\tau_n}\mid I_t, S_t]$, where $\tau_n$ is the time of the $n$-th mid change, $M$ is the mid and $S$ the spread. With the state $(I,S)$ discretized into buckets and modeled as a Markov chain:

- $Q$: transitions between states **without** a mid change;
- $T$: transitions **with** a mid change, and $K$: the size of that change;
- the first adjustment is $g_1 = (\mathbf 1-Q)^{-1}R K$, where $R\$ collects the probabilities of a mid change from each state; the later ones follow from $B=(\mathbf 1-Q)^{-1}T$ via $g_{n+1} = Bg_n$;
- $P_{\text{micro}} = M + \sum_{i\ge1} g_i(I,S)$.

Symmetrizing the data (adding the mirror image of every observation) ensures the estimate is unbiased. The resulting micro-price is a martingale by construction and is empirically less noisy than the weighted mid. Implementing it is Lab 9.2.

## 9.3 Flow signals

**Order flow imbalance (OFI).** From consecutive top-of-book states $(P^b,q^b,P^a,q^a)$:

$$e_n = \mathbb 1_{P^b_n\ge P^b_{n-1}}q^b_n - \mathbb 1_{P^b_n\le P^b_{n-1}}q^b_{n-1} - \mathbb 1_{P^a_n\le P^a_{n-1}}q^a_n + \mathbb 1_{P^a_n\ge P^a_{n-1}}q^a_{n-1}.$$

Positive values mean net buying pressure: bids added, asks removed or consumed. Cont, Kukanov and Stoikov find that over short intervals

$$\Delta\text{mid} \approx \beta\cdot\text{OFI} + \varepsilon,\qquad \beta\propto\frac{1}{\text{depth}},$$

with high $R^2$. This is a *contemporaneous* relation, a Kyle-λ-type impact law. It becomes a *predictive* signal only to the extent that OFI is persistent or you see it before others act on it. **Multi-level OFI** (Xu, Gould & Howison) uses several levels and improves the fit.

**Trade imbalance.** Signed volume of market orders over a window. It is persistent because metaorders are split (Module 5). Be careful: persistence is already priced by fast participants.

## 9.4 Cross-asset and lead–lag signals

The strongest short-horizon signals are usually **another, faster-moving instrument**:

| Lead candidate | Follower | Why it might lead |
|---|---|---|
| IND (full Ibovespa future) | WIN | Same underlying. Test which one leads at which horizon: liquidity can sit in either contract. |
| DOL | WDO | Same underlying, different size |
| S&P 500 futures (CME), US Treasury futures | WIN, WDO, DI1 | Global risk; news hits the US first |
| WIN | stocks (PETR4, VALE3, ITUB4, ...) and the ETF BOVA11 | Futures often lead the cash market |
| ADRs in New York (PBR, VALE, ITUB) | the local stocks | Overlapping trading hours; arbitrage |
| DI1 futures (interest rates) | WDO | Rates and FX are linked through carry |

**Estimating lead–lag with asynchronous data.** Naive correlation of returns sampled on a clock grid is biased toward zero (the Epps effect). Use the Hayashi–Yoshida estimator, which sums products of returns over overlapping intervals:

$$\widehat{\mathrm{Cov}}_{HY} = \sum_{i,j} \Delta X_i\,\Delta Y_j\,\mathbb 1\{(t_{i-1},t_i]\cap(s_{j-1},s_j]\neq\emptyset\}.$$

Then shift one series by a lag $\ell$ and find the $\ell$ that maximizes the covariance (Hoffmann, Rosenbaum & Yoshida, 2013). The lag you find tells you how fast you need to be. If the lead is 500 µs and your round-trip latency is 10 ms, the signal is not yours to trade.

## 9.5 Evaluating a signal

**Statistical.**
- Information coefficient: correlation between the signal and the future move, on **non-overlapping** samples or with HAC standard errors (Module 3, §3.7).
- Conditional means by quantile bucket (the table in §9.7).
- Stability across days, times of day and regimes. Plot the daily IC.

**Economic (the only one that matters).**
- Plug the signal into the market maker as a fair-value adjustment and measure the change in **markouts** and **net P&L after fees**, out of sample.
- Measure **decay**: the signal's predictive power as a function of the horizon and of your latency. A signal that predicts the next 2 ms is worth nothing at 20 ms latency.

**Leakage and overfitting checklist.**
- Features computed with data time-stamped after the decision (including "the trade that caused this book update").
- Normalizations (z-scores) computed on the full sample instead of rolling windows.
- Hyperparameters tuned on the test set; many variants tried and the best reported. Keep a trial log (Module 12, deflated Sharpe).
- Random K-fold on time series. Use walk-forward or *purged* splits with an embargo (López de Prado).

**Model choice.** Start with linear models (ridge on a handful of features), then gradient-boosted trees. Deep models like DeepLOB can fit order-book data well, but published out-of-sample *economic* value after realistic latency and costs is much weaker than predictive metrics suggest. Simple, fast and robust usually wins in HFT: a model that takes 50 µs to evaluate may cost more than it adds.

## 9.6 How signals enter the strategy

1. **Fair-value shift**: $\hat s = m + \beta^\top x$, then quote around $\hat s$ (GLFT `source=...`). Most common.
2. **Drift term** in the control problem: target inventory $q^*=\mu/(\gamma\sigma^2)$ (Module 8, §8.5a).
3. **Quote/no-quote gating**: stop quoting the side that the signal says is about to be run over. A cheap and very effective form of adverse-selection control.
4. **Taking**: if the predicted move exceeds half-spread + fees + slippage, cross the spread. This turns the market maker into a part-time sniper (Module 10).

## 9.7 Results in `hftlab`

`scripts/lab_signals.py` (5 sessions of 30 min, 0.1 s snapshots):

**Queue imbalance → next 1-second mid change (ticks):**

| imbalance bucket | mean next move |
|---|---|
| −1.00 to −0.44 | −0.140 |
| −0.44 to −0.15 | −0.009 |
| −0.15 to +0.10 | +0.006 |
| +0.10 to +0.41 | +0.042 |
| +0.41 to +1.00 | +0.157 |

corr(I, next move) = +0.17.

**OFI over 1 s vs contemporaneous mid change:** $\Delta m = 0.006 + 0.0137\cdot\text{OFI}$, $R^2 = 0.27$. The average top-of-book depth is 41 contracts and $1/(2\cdot\text{depth}) = 0.0122$, so the slope matches the CKS inverse-depth law.

**Lead–lag:** corr(past 1 s move of the lead price, next 1 s move of the mid) = +0.26; the mid is on average 0.39 ticks away from the lead price.

These signals are real in the simulator. But the Module 8 results showed that only the **lead-market** signal turned the market maker profitable: the imbalance signal (wmid) was too weak relative to the jumps that cause adverse selection. Signal strength must be measured against what it has to beat.

---

![Book and flow signals in `hftlab`. Left: queue imbalance predicts the next second's move. Right: order flow imbalance explains the contemporaneous move linearly.](figures/fig09_signals.svg)

## Problem set 9

1. **Micro-price, toy version.** Imbalance takes two values, high (H) and low (L), and the spread is always 1 tick. From H, the next event is: mid +½ tick w.p. 0.3, mid −½ w.p. 0.1, move to L without mid change w.p. 0.2, stay in H w.p. 0.4. Make L the mirror image. Compute $g_1(H)$ and the micro-price adjustment $\sum_i g_i(H)$.
2. **OFI by hand.** Compute $e_n$ for the transitions (100, 10, 101, 8) → (100, 14, 101, 8) → (100, 14, 101, 3) → (101, 5, 102, 9).
3. **Overlap.** You regress 10-second-ahead returns on a signal sampled every second over 20 days of 6 hours. How many effectively independent observations do you have, roughly? What does that do to a t-statistic of 4 computed naively?
4. **Epps effect.** Two assets share a common Brownian factor but are observed at independent Poisson times with rate 1/s. Explain why the correlation of 1-second clock-sampled returns underestimates the true correlation, and why Hayashi–Yoshida doesn't.
5. **Is the signal worth it?** A signal predicts the 1-second mid move with conditional mean +0.15 ticks in its top quintile. Fees are 0.25 ticks per side, the spread is 1 tick and your latency is 1 ms. Is it profitable to *take* liquidity on the signal? To *gate* your passive quotes on it? Explain.
6. ★ **Value of information for a market maker.** In a Glosten–Milgrom-style model, a market maker can buy a signal that reduces the fraction of trades that are informed *relative to it* from $\mu$ to $\mu'$. Compute the increase in expected profit per trade at a fixed spread, and the maximum fee worth paying for the signal per trade.

## Lab 9

**Notebook:** [`notebooks/09_signals.ipynb`](../notebooks/09_signals.ipynb) runs this lab step by step, with plots and exercises (open it with `jupyter lab` or in VS Code).

1. Run `python scripts/lab_signals.py`. Then add **multi-level OFI** (levels 1–3; you'll need to record deeper book snapshots in `sim._sample`) and compare $R^2$.
2. **Stoikov micro-price.** Implement the Markov-chain estimator with 5 imbalance buckets and the spread in {1, 2} ticks, on `hftlab` data (or on your recorded WIN data). Compare the 1-second-ahead mean squared error of mid, weighted mid and micro-price.
3. **Economic test.** Add `source="micro"` to `GLFT` using your estimator, run it through `run_many`, and compare markouts and net P&L with `mid`, `wmid` and `ref`.
4. **Lead–lag on real data (capstone preparation).** Record WIN and IND (or WDO and DOL) simultaneously with `mt5_recorder.py`, estimate the lead–lag with the Hayashi–Yoshida method over lags from −500 ms to +500 ms, and report which leads and by how much. Note your recorder's timestamp resolution, which limits what you can detect.

## Key takeaways

- Fair value = conditional expectation of the future mid, using only information you would really have had.
- Imbalance and micro-price capture queue dynamics; OFI explains contemporaneous moves (slope ∝ 1/depth).
- The strongest signals are often cross-asset lead–lag. Their value depends entirely on your latency relative to the lead.
- Evaluate economically: markouts and net P&L out of sample, with leakage and overfitting under control.
