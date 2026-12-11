# Module 16 — Capstone project and the paths to money

## Objectives

- Run a staged research-to-live project on real B3 data, with **numerical go/no-go gates** that stop you early and cheaply if the evidence says no.
- Do the business arithmetic: required edge, volume, costs, taxes, capital, and the comparison with a salary.
- Produce artifacts (code, data pipeline, report) that are both a potential trading business and a strong portfolio for a quant job.

---

## 16.1 The principle

Most people lose money in short-horizon trading because they skip from idea to live trading. A professional process is a funnel. Each stage is cheap compared with the next, and each has a pre-registered pass criterion. **Write the gates down before you see the results**, and respect them. A "no" at Gate 1 or 2 costs you weeks, not savings. It also leaves you with skills and a portfolio.

## 16.2 Choose a track

| Track | What you build | Fits latency | Money path |
|---|---|---|---|
| **A. Short-horizon signal + smart execution on WIN/WDO** *(recommended)* | Signals at 100 ms–minutes horizons (micro-price, OFI, IND→WIN / DOL→WDO lead–lag, US-open effects) used to *gate and skew* passive orders and to time entries | retail / VPS (ms) | trading, career |
| **B. Market making in a lower-barrier venue** (e.g. a crypto exchange with free depth data and maker fee tiers) | GLFT market maker with queue-aware replay backtest and live 1-unit trading | ms (cloud near the venue) | trading practice, career |
| **C. Research-only portfolio project** | Replicate 3 papers (CKS OFI, Stoikov micro-price, A–S/GLFT) on real B3 data, with a written report | any | career |

Tracks A and B include C as a by-product. Pick A if you want to stay on B3. Pick B if you want to practice live market making cheaply. Everyone produces C.

## 16.3 Phases and gates (Track A; adapt for B)

### Phase 0 — Infrastructure (weeks 1–2)
- Broker account with WIN/WDO depth; MT5 demo; `scripts/mt5_recorder.py` running every session (fix it on your machine; it was written but not tested here).
- Synchronized clock (NTP) and a storage layout for raw data (immutable) and derived data.
- Measure your **order latency distribution** on the demo (Lab 13.2).

**Gate 0:** ≥ 10 sessions of clean data for WIN *and* IND (or WDO *and* DOL); latency median and p99 measured. *If you can't get depth data, switch to Track B or C.*

### Phase 1 — Research on real data (weeks 3–6)
- Reproduce the stylized facts (Lab 6) and calibrate $\sigma$, $A$, $k$ (Lab 8) on real data.
- Signals (Lab 9): imbalance, micro-price, OFI, lead–lag (Hayashi–Yoshida), time-of-day.
- Evaluate each signal **at horizons ≥ your measured round-trip latency**, on non-overlapping samples, walk-forward.

**Gate 1 (pre-registered):** at least one signal with
1. out-of-sample t-statistic > 3 (HAC or non-overlapping) across ≥ 15 sessions, stable in sign across at least two-thirds of sessions; and
2. economic size: either the predicted move in the top quantile exceeds **half-spread + fees + measured slippage** (for taking), or using it to gate passive quotes improves simulated 1-second markouts by ≥ 0.25 ticks (for passive).

### Phase 2 — Strategy and honest backtest (weeks 7–10)
- Strategy: passive quoting or entry timing driven by the Phase 1 signal, with GLFT-style inventory control and the risk limits of Module 14.
- Backtester: replay of your recorded data with a **pessimistic queue model** and your **measured latency distribution** (Module 12; or hftbacktest).
- Walk-forward calibration; sensitivity table (latency × 2, fees × 1.5, pessimistic queue, best/worst days removed); trial log for the deflated Sharpe.

**Gate 2:** out-of-sample net P&L after fees positive on ≥ 60% of days; positive under *every* line of the sensitivity table; deflated Sharpe probability > 95% given your trial count.

### Phase 3 — Paper, then minimal live (weeks 11–14+)
- Two weeks on the demo account to test the plumbing (it doesn't test fills realistically).
- Live with **1 contract**, a hard **total loss budget** set in advance (an amount you would spend on a course), daily loss limit and kill switch.
- Log everything. Compare live vs backtest daily: fill rate, markouts, slippage, latency.

**Gate 3:** after ≥ 20 live sessions, live markouts and fill rates within the backtest's confidence band, net P&L consistent with the backtest, loss budget not exhausted. **If it fails, stop live trading** and return to Phase 1 with what you learned about the backtest–live gap.

### Phase 4 — Scaling (only after Gate 3)
- Increase size along a measured **capacity curve** (P&L against size), never by a multiple at once.
- Revisit infrastructure only if the latency sweep on your own strategy (backtest with lower latency) shows the gain exceeds the cost (Module 13, §13.4).
- Set up proper accounting and taxes (Module 15) and consider a company structure with professional advice.

![The capstone as a funnel of phases and pre-registered gates.](figures/fig16_gates.svg)

## 16.4 Business arithmetic worksheet

Fill this in before Phase 3 and again before Phase 4:

| Line | Formula | Your number |
|---|---|---|
| Net edge per contract traded | (gross edge in ticks × tick value) − fees per side | |
| Contracts per day | from backtest, at the planned size | |
| Net per day | edge × contracts | |
| Daily standard deviation | from backtest/live | |
| Monthly fixed costs | platform, data, VPS, accountant | |
| Net per month before tax | 21 × net/day − fixed costs | |
| Tax | 20% of positive months (Module 15) | |
| Net per month after tax | | |
| Annualized Sharpe | (mean/sd daily) × √252 | |
| Capital at risk | loss limits + margin buffers | |
| **Comparison** | the after-tax salary of a quant job you could get with this project as a portfolio | |

If the last two lines don't clearly favor trading, the rational choice is the career path, and the project is still worth having done.

## 16.5 The career path, concretely

The same project, packaged:

1. **Repository**: this course's `hftlab` plus your real-data pipeline, signals, backtester and tests, with a clean README.
2. **Report**: an 8–15 page research paper. Data, stylized facts on WIN/WDO, signal results with proper statistics, backtest methodology and its limits, live results (even negative ones, honestly analyzed).
3. **Interview preparation**:
   - probability and brainteasers: Zhou's *A Practical Guide to Quantitative Finance Interviews* ("the green book"); Crack's *Heard on the Street*;
   - markets thinking: Jane Street's free *Probability and Markets* guide; play **Figgie** (Jane Street's trading card game, free on mobile);
   - mental math and speed tests (some market makers, e.g. Optiver, use timed arithmetic tests);
   - competitions: **IMC Prosperity** (global algorithmic trading challenge, held yearly; the 2026 edition ran in April), Jane Street's student programs and others. Results are recognized by recruiters.
4. **Where to apply**: trading desks of banks and brokers in São Paulo (e.g. BTG Pactual, Itaú BBA, XP), Brazilian quantitative asset managers (e.g. Giant Steps, Kadima), and global trading firms (Jane Street, IMC, Optiver, Citadel Securities, Hudson River Trading, Jump, Tower, XTX), most of them hiring in hubs such as New York, Chicago, London, Amsterdam and Hong Kong. Check each firm's current careers page for locations and programs.

## 16.6 Deliverables and grading (self-assessment)

| Deliverable | Pass |
|---|---|
| Data pipeline + data dictionary | Gate 0 met; documented limitations |
| Research notebook/report for Phase 1 | Gate 1 evaluated honestly (pass *or* fail) |
| Backtester with queue/latency models + tests | reproduces `hftlab` TRUE results on simulated data within error |
| Strategy code with limits and kill switch | unit tests for every limit |
| Final report | includes the business worksheet and an explicit decision (scale / iterate / stop) |

## 16.7 What success looks like

- **Best case:** a small, robust edge that survives Gate 3, run carefully at small size while you build capital, skills and infrastructure.
- **Common case:** Gate 1 or 2 says no. You've spent little money, and you now hold rare skills (microstructure, stochastic control, honest backtesting, B3 plumbing) and a portfolio that gets interviews.
- **Failure case to avoid:** skipping gates, trading live on a touch-fill backtest, scaling after a lucky week. Module 1 showed where that leads for 97% of people.
