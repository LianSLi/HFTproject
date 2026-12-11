# Module 1 — Orientation: what HFT is, who profits, and the honest economics

## Objectives

After this module you can:

- define high-frequency trading precisely and distinguish it from "algo trading" and "day trading";
- name the four families of HFT strategies and the economic source of each one's profit;
- explain why HFT profits concentrate in a few firms;
- state the evidence on retail day trading in Brazil;
- choose a realistic personal goal for this course.

## Readings

**Required**
- A. Menkveld, "The Economics of High-Frequency Trading: Taking Stock", *Annual Review of Financial Economics* 8 (2016): 1–24.
- F. Chague, R. De-Losso & B. Giovannetti, "Day Trading for a Living?", working paper, 2019 (SSRN 3423101; FGV EESP TD 525).
- Harris, ch. 1–3.

**Further**
- M. Baron, J. Brogaard, B. Hagströmer & A. Kirilenko, "Risk and Return in High-Frequency Trading", *JFQA* 54(3) (2019).
- E. Budish, P. Cramton & J. Shim, "The High-Frequency Trading Arms Race", *QJE* 130(4) (2015), sections I–III.
- M. Lewis, *Flash Boys* (2014): a one-sided narrative. Read it for atmosphere, not for analysis.
- Jane Street, *Signals and Threads* podcast: episodes on market structure and low-latency engineering.

---

## 1.1 Definitions

**Algorithmic trading** is any trading where a computer decides some part of the order: when, where, how much, at what price. Most institutional volume is algorithmic, including a pension fund's "buy 1 million shares today at the average price" (an *execution algorithm*).

**High-frequency trading (HFT)** is the subset of algorithmic trading where:

1. **speed is part of the edge**: being microseconds faster than others is worth money;
2. **holding periods are short**: seconds to minutes, rarely overnight;
3. **message rates are high**: many more orders and cancellations than trades;
4. **positions end the day near flat**;
5. **profit per trade is tiny**: fractions of a tick. The business works only on volume.

Regulators define it operationally. The EU's MiFID II, for example, uses colocation plus high message rates. B3 runs a tariff program for high-frequency traders with its own eligibility criteria.

**Day trading** means opening and closing positions within the same day. All HFT is day trading. Almost no retail day trading is HFT. A person clicking in a trading platform has reaction times around 200 ms and connections of tens of milliseconds; an HFT firm's tick-to-trade time is a few microseconds. That is a factor of roughly 10,000.

## 1.2 Where the money comes from: four families

A key habit for this course: **for every strategy, ask who is on the other side and why they are willing to trade at a price that gives you an edge.** If you can't answer, you are probably the one paying.

| Family | What you do | Who pays you, and why they accept it |
|---|---|---|
| **Market making** (passive liquidity provision) | Post bids and offers, earn the spread | Traders who want **immediacy**: hedgers, funds executing large orders, retail. They pay the spread to trade *now* instead of waiting. |
| **Latency arbitrage / stale-quote sniping** | When a related market moves, hit quotes that haven't updated yet | The slower market makers whose quotes went stale. A pure transfer between fast and slow. |
| **Short-horizon directional / statistical** | Predict the next few ticks from order flow, imbalance, cross-asset signals | Uninformed or less-informed flow, plus slower liquidity providers |
| **Structural** | Exploit rules: fee tiers, rebates, auction mechanics, index events | The exchange's incentive budget, or participants constrained by rules |

On B3, the main HFT products are the index futures (WIN, IND), dollar futures (WDO, DOL), interest-rate futures (DI1) and the liquid stocks. Classic lead–lag relationships include IND↔WIN (the same index, two contract sizes), DOL↔WDO, the futures vs. the BOVA11 ETF and the underlying stocks, and Brazilian stocks vs. their ADRs in New York (e.g. PETR4/PBR, VALE3/VALE) during overlapping hours.

## 1.3 Why HFT is a winner-take-most industry

Three economic forces concentrate profits:

1. **Speed is a race with a rank-order prize.** When a public signal moves (say, the S&P 500 futures jump), every fast trader wants to hit the same stale quotes. Only the first order to arrive gets filled. Being second is worth almost nothing. Budish, Cramton and Shim (2015) model this and show that, under continuous trading, the race is socially wasteful but individually rational. Aquilina, Budish and O'Neill (2022) measured these races on the London Stock Exchange: they are extremely frequent, last microseconds, and are won by a handful of firms.
2. **Fixed costs and fee tiers.** Colocation, market data, connectivity, engineers and research cost millions per year. Exchanges also give volume-based discounts, so the biggest participants pay the lowest fees.
3. **Adverse selection punishes the slow liquidity provider.** A market maker whose cancellations arrive late is systematically filled exactly when it shouldn't be (Module 4). Slow market makers don't just earn less; they lose.

Empirically, Baron et al. (2019) find that HFT profits are concentrated in a few firms, that being faster is associated with higher returns, and that new entrants tend to underperform and exit.

### What it looks like on B3

- B3's matching engine (PUMA Trading System) runs in B3's data center in the São Paulo metro area. In April 2025 B3 reported exchange latency of about **350 µs**, down from about 1.2 ms in 2023, with a target below 300 µs in 2026.
- B3 rents **colocation** space (racks next to the matching engine). Press coverage from 2021 reported that orders originating in colocation were about 39% of equities volume and about 59% of derivatives volume. Treat these as old figures; the share has likely grown.
- B3 runs a **tariff program for HFTs** in the equities market (updated in 2025), and progressive **day-trade fee reductions** by volume in futures. Large participants pay less per contract than individuals.

## 1.4 The evidence on retail day trading in Brazil

Chague, De-Losso and Giovannetti (2019) used CVM data on **all individuals who started day trading mini-Ibovespa futures between 2013 and 2015** (19,646 people). Among those who persisted for more than 300 days:

- **97% lost money**;
- only about **1.1% earned more than the Brazilian minimum wage**, and only 0.5% more than a bank teller's starting salary;
- the best individual earned about US\$310 per day, with large risk;
- there was **no evidence of learning**: performance didn't improve with experience.

A follow-up (Chague & Giovannetti, *Brazilian Review of Finance*, 2025) documents the surge of day trading during COVID-19, peaking around 100,000 active participants per day.

This isn't a moral judgment. It's arithmetic you will be able to do yourself by Module 8. Short-horizon trading is close to **zero-sum before costs** and **negative-sum after costs** (B3 fees, brokerage, taxes, spreads). The winners of a negative-sum game are the participants with a structural advantage: speed, information, lower fees, better models, more capital. An individual with a home connection has none of these by default.

![Outcomes of individuals who day-traded mini-index futures on B3 on 300 days or more (Chague, De-Losso & Giovannetti, 2019).](figures/fig01_outcomes.svg)

## 1.5 So how can this course make you money?

Ranked by expected value for someone starting from your position (strong math, no finance):

1. **A career.** Quant researcher, quant developer or trader at a proprietary trading firm, HFT firm, bank or systematic hedge fund, in São Paulo or abroad. These firms hire mathematicians. The material in this course (microstructure, stochastic control, statistics on noisy data, engineering realism) is exactly what their interviews and day-to-day work involve. Firms such as Jane Street, IMC, Optiver, Citadel Securities and Hudson River Trading publish recruiting and teaching material and run student trading competitions (see LITERATURE.md). Starting salaries in this industry are far above what most individual traders ever net. **This is the path with the best odds.**
2. **Medium-frequency systematic trading** (holding minutes to days) on B3 or abroad. Microstructure knowledge makes your *execution* much better even when your signal is slow. Retail latency is much less fatal at these horizons. It is still hard, and most strategies don't survive costs.
3. **A professional HFT operation.** Possible, but it needs capital (colocation, data, servers, legal), probably partners, and usually years of industry experience first. Module 13 estimates the costs.
4. **Lower-barrier markets as a training ground.** Some crypto venues offer free full-depth data, API access and maker fee rebates, which make them a cheap place to practice market making with real money at small size. They are also full of professional HFTs, and the operational, legal and tax risks are real. Check the Brazilian tax treatment with an accountant.

The capstone (Module 16) is designed so that the same project serves paths 1, 2 and 4: a rigorous, documented research pipeline on real order-book data is both a potential strategy and the best portfolio piece for a job application.

## 1.6 A map of the course

```
         Economics of markets (M2) ─┐
  Math: point processes, control (M3)│
                                     ├─► Why spreads exist (M4–M5)
                                     │      │
                    Order books (M6–M7) ◄───┘
                                     │
          Optimal market making (M8) ◄── signals / fair value (M9)
                                     │            │
                   latency races (M10)      execution (M11)
                                     │
       backtesting (M12) ─ infrastructure (M13) ─ risk (M14)
                                     │
                Brazil: rules, fees, taxes (M15)
                                     │
                         Capstone & paths to money (M16)
```

---

## Problem set 1

1. (Who pays?) For each of the four strategy families, name a specific counterparty type on B3 and explain in two sentences why that counterparty rationally accepts the trade.
2. (Orders of magnitude) Light in optical fiber travels at about 2×10⁸ m/s. (a) What is the minimum one-way latency from Rio de Janeiro to B3's data center (≈ 400 km of fiber)? (b) From a home in São Paulo (≈ 40 km)? (c) Compare with B3's ~350 µs matching latency and with a colocated firm's ~5 µs tick-to-trade.
3. (Negative-sum games) Suppose 100 traders each trade 200 WIN contracts per day. B3 fees are R\$0.25 per contract per side. Gross of fees, the game is zero-sum. (a) What is the total daily transfer from traders to the exchange? (b) If 3 traders have a structural edge worth R\$300/day each, taken equally from the other 97, what is the average daily result of the other 97?
4. Read Menkveld (2016), section on "HFT as market makers". Summarize in one paragraph how HFT affected bid–ask spreads and why the effect on *institutional* trading costs is debated.
5. ★ Read Chague et al. (2019). Which selection effects might bias their 97% figure up or down? How would you design a test of "no learning"?

## Lab 1 — run the laboratory

```bash
cd HFTproject
python -m pip install -r requirements.txt # numpy, matplotlib, jupyter, pytest
python -m pytest -q                       # all tests should pass
python scripts/lab_tax.py                 # first look at costs and taxes
python scripts/run_experiments.py --quick # first look at strategies (≈1 min)
jupyter lab notebooks/                    # the labs, as notebooks
```

The labs are **Jupyter notebooks** in `notebooks/`: each one recaps the theory, runs the experiment step by step with plots, and ends with exercises. Start with `00_getting_started.ipynb`, which builds an order book by hand and runs a simulated session. The `scripts/` folder holds the same experiments as plain scripts, for the command line.

Open `results/experiments.md`. Don't try to understand everything yet. Note one thing: the naive strategy (`join_best`) loses money in essentially every session, even though it earns the spread on every fill. By the end of Module 8 you'll be able to explain exactly why.

## Key takeaways

- HFT = speed is part of the edge. Retail day trading isn't HFT.
- Always ask who pays you and why.
- Profits concentrate because of rank-order speed races, fixed costs and fee tiers, and adverse selection.
- In Brazil, the evidence on individual day traders is overwhelmingly negative.
- The surest monetization of this knowledge is a career. The capstone is designed to serve that path and the trading paths at the same time.
