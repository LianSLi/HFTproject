# Module 12 — Backtesting and simulation without fooling yourself

## Objectives

- List the specific ways HFT backtests lie, and quantify the biggest one (queue position and fills) on an example.
- Choose between market replay, agent-based simulation and live testing, and combine them.
- Model queue position and latency in a replay backtest.
- Evaluate results statistically: Sharpe ratios, t-statistics, multiple testing, deflated Sharpe, walk-forward.

## Readings

**Required**
- hftbacktest documentation (hftbacktest.readthedocs.io): the sections on queue position models, latency models and the market-making tutorials.
- D. Bailey & M. López de Prado, "The deflated Sharpe ratio: correcting for selection bias, backtest overfitting and non-normality", *Journal of Portfolio Management* 40(5) (2014).

**Further**
- D. Bailey, J. Borwein, M. López de Prado & Q. Zhu, "The probability of backtest overfitting", *Journal of Computational Finance* 20(4) (2017).
- C. Harvey, Y. Liu & H. Zhu, "...and the cross-section of expected returns", *Review of Financial Studies* 29(1) (2016), on t-statistic thresholds under multiple testing.
- M. López de Prado, *Advances in Financial Machine Learning*, chapters on backtesting.
- ABIDES documentation (agent-based simulation).
- Harris, ch. 21–22 (transaction cost measurement, performance evaluation).

---

## 12.1 How HFT backtests lie

| Lie | Mechanism | Direction of the bias |
|---|---|---|
| **Touch = fill** | assume your limit order fills whenever a trade prints at your price | hugely optimistic for passive strategies |
| **Front-of-queue** | ignore the orders ahead of you | optimistic, *and* it hides adverse selection |
| **Zero latency** | decide and execute on the same event | optimistic: you never get sniped, never cancel late |
| **No own impact** | your orders don't change others' behavior | optimistic at size |
| **Missing fees** | or wrong fee tier | optimistic |
| **Exchange timestamps** | features use data you hadn't received yet | optimistic (look-ahead) |
| **Bad data** | gaps, rolls, auctions, crossed books treated as tradable | either way, often optimistic |
| **Overfitting** | many variants tried; the best one reported | optimistic out of sample |

## 12.2 A concrete demonstration

`scripts/lab_backtest_bias.py` evaluates the same strategy (join the best bid and ask, 1 contract, inventory limit ±5) on the same 12 simulated markets, two ways:

| Backtest | net R\$/session | contracts |
|---|---|---|
| **Naive replay**: touch = fill, no latency | **+213.0 ± 18.8** | 2,092 |
| **True**: orders at the back of the FIFO queue, 0.5 ms latency | **−311.5 ± 27.4** | 754 |

Same market, same strategy, **opposite sign**. The naive replay gets filled on trades that, in reality, would have been absorbed by the orders ahead of you, and those are mostly the *benign* fills. In reality you are filled when the whole queue is consumed, which is disproportionately when the price is about to move through you. If you remember one result from this course, make it this one.

![The demonstration of §12.2: the same strategy on the same markets, evaluated by a naive replay and by a realistic queue simulation.](figures/fig12_backtest.svg)

## 12.3 Three ways to test, and how to combine them

**(a) Market replay with queue and latency models.** Replay recorded market data, insert your orders virtually, and decide fills with a *queue model*:
- When you join a level, you are behind the displayed quantity $Q$ there.
- Trades at your price reduce the quantity ahead of you.
- Cancellations at your price: you don't know where in the queue they were. Models assume they come from behind you (optimistic), from ahead (pessimistic), or proportionally/probabilistically. hftbacktest offers several of these probabilistic queue models.
- Add feed latency and order latency, ideally **measured from your own live logs**, with their distribution, not just the mean.

Strength: real market dynamics. Weakness: your orders can't affect the market, and the queue model is an assumption.

**(b) Agent-based simulation** (`hftlab`, ABIDES). Your orders really sit in queues, so others' reactions and your own impact are modeled. Weakness: everything depends on the simulated agents' behavior. Use it to understand mechanisms and to stress-test, not to forecast P&L.

**(c) Live trading at minimum size.** The only ground truth. Run the strategy live with 1 contract, log everything (decisions, acknowledgements, fills, book state, timestamps), and compare live results with the replay backtest over the same days. The gap between them, the *backtest implementation shortfall*, calibrates your queue and latency models. Iterate until they agree. Only then trust the backtest for new ideas.

**Pessimistic by default.** When unsure, choose the assumption that hurts: cancellations ahead of you don't count, latency at the 90th percentile, fees at your actual tier. A strategy that survives pessimism has a chance live.

## 12.4 Statistics of results

**Sharpe ratio.** With daily net P&L $\pi_d$: $\text{SR}_{\text{annual}} = \frac{\bar\pi}{s_\pi}\sqrt{252}$. The t-statistic for "mean P&L > 0" is $t = \frac{\bar\pi}{s_\pi}\sqrt{n_{\text{days}}}$.

**HFT Sharpes are high.** Profitable HFT businesses report annualized Sharpe ratios that are very high by investment standards (Baron et al., 2019, document high risk-adjusted returns for HFT firms), because they make many small, nearly independent bets per day. So a backtest Sharpe of 3 is *not* evidence of anything special in HFT, and a backtest Sharpe of 20 should make you look harder for a bug.

**Example: `hftlab`'s GLFT[ref].** Per-session Sharpe ≈ 1.1 over 30-minute sessions. Naively, with ~14 sessions per day, that is $1.1\sqrt{14}\approx4$ per day and ≈ 65 annualized. Absurd, and instructive: the simulator has *fixed* competitors who never adapt, no capacity limit, perfect data and constant parameters. Real competitors would copy the edge until it's gone. A simulator tells you *whether a mechanism works*, not *how much money it makes*.

**Multiple testing.** If you try $M$ variants, the best one's Sharpe is biased upward. The **deflated Sharpe ratio** (Bailey & López de Prado, 2014) asks: given $M$ trials, their variance and the non-normality of returns, what is the probability that the true Sharpe is positive? Harvey, Liu and Zhu (2016) argue for t-statistics above ~3 for new factors. **Keep a log of every variant you test**: it's the only honest denominator.

**Walk-forward.** Calibrate on period 1, test on period 2, roll forward. Report only the out-of-sample segments. Check parameter stability across windows: an edge that needs different parameters every month is probably noise.

**Sensitivity table.** Always report P&L under latency × 2, fees + 50%, pessimistic queue model, and with the best and worst days removed. If the sign flips anywhere plausible, you don't have a strategy yet.

## 12.5 Data issues specific to B3

- Contract rolls (WIN every two months, WDO monthly): never compute returns across the roll without adjusting.
- Auctions (opening, closing, volatility): book data during auctions isn't tradable in the same way. Mark and exclude.
- Session changes (e.g. US daylight-saving shifts) change intraday seasonality.
- Platform-recorded data (MT5/Profit) is sampled and aggregated. It suits signal research at ≥100 ms horizons, not queue-position-accurate backtests.

## 12.6 Validating a simulator

Before trusting `hftlab` (or any simulator) for a question, check that it reproduces the stylized facts relevant to that question (Module 6, §6.5): spread distribution, depth, trade sizes, response of the mid to imbalance and OFI, markout curves of naive strategies. Calibrate it where possible to real data. Document what it does *not* reproduce.

---

## Problem set 12

1. **Queue arithmetic.** You join a bid level with 40 contracts displayed. Over the next seconds: 10 contracts trade at your price, 15 are cancelled (positions unknown), 5 more trade. Under the optimistic, pessimistic and proportional assumptions, how many contracts are ahead of you?
2. **Touch-fill bias.** Explain, using the Module 7 queue picture, why the naive replay in §12.2 has *positive* P&L. Which fills does it get that the true agent doesn't, and what are their markouts likely to be?
3. **t-statistics.** A strategy nets R\$120/day with a daily standard deviation of R\$400 over 60 days. Compute the annualized Sharpe and the t-statistic. You tried 50 variants to find it. Is it convincing?
4. **Latency distribution.** Your measured order latency has median 3 ms and 99th percentile 25 ms. Why is modeling only the median dangerous for a market maker? Which events do the tail latencies coincide with?
5. **Walk-forward design.** You have 120 trading days of recorded WIN data. Design a walk-forward protocol (window lengths, what is fitted when, what is reported) for calibrating GLFT's $\sigma, A, k$ and choosing $\gamma$.
6. ★ **Deflated Sharpe.** Read Bailey & López de Prado (2014) and compute the expected maximum Sharpe ratio among $M$ independent strategies with true Sharpe 0, as a function of $M$ (approximation via extreme-value theory). Apply it to $M=50$ and 252 days of data.

## Lab 12

**Notebook:** [`notebooks/12_backtest_bias.ipynb`](../notebooks/12_backtest_bias.ipynb) runs this lab step by step, with plots and exercises (open it with `jupyter lab` or in VS Code).

1. Run `python scripts/lab_backtest_bias.py`. Then improve the naive replay step by step: (a) add queue position (join behind the displayed size at that moment; reduce by trades only); (b) add 1 ms of latency; (c) count cancellations as ahead of you with probability ½. After each step, how close are you to the TRUE result?
2. **hftbacktest.** Install `hftbacktest` (`pip install hftbacktest`) and run its GLFT market-making tutorial on the sample data it provides. Identify where queue and latency models are configured and what happens when you switch to the most pessimistic ones.
3. **Sensitivity table.** For GLFT[ref] in `hftlab`, produce the sensitivity table of §12.4 (latency × 2, fees × 1.5, best/worst sessions removed).

## Key takeaways

- The most common HFT backtest (touch = fill, no latency) can flip the sign of a passive strategy's P&L. It does so in this course's example.
- Replay needs queue and latency models; simulation needs behavioral assumptions; only live trading is ground truth. Use all three, and calibrate replay to live.
- Be pessimistic by default. Report sensitivity. Keep a log of every variant tried.
- High simulated Sharpe ratios are evidence of a mechanism, not of money.
