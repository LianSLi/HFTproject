# High-Frequency Trading and Market Microstructure — with an application to B3 (Brazil)

*A graduate-level course for someone who knows mathematics and nothing about markets.*

---

## 1. What this course is

This is a one-semester graduate course (about 16 weeks at 10–12 hours/week) plus a capstone project. It is modeled on the way market microstructure and algorithmic trading are taught in quantitative finance master's programs and PhD field courses (e.g. the Cartea–Jaimungal material at Oxford/Toronto, Bouchaud's lectures at École Polytechnique), with three additions:

1. **An economics on-ramp.** Modules 1–2 assume no finance at all.
2. **A working laboratory.** Everything is tied to `hftlab`, a market simulator in this repository, where you can see adverse selection, queue priority, latency races, fees and taxes at work.
3. **Brazil.** Instruments (WIN, WDO, IND, DOL), B3's infrastructure, CVM rules, fees and the day-trade tax regime.

By the end you should be able to:

- read and reproduce the core papers (Glosten–Milgrom, Kyle, Avellaneda–Stoikov, Guéant–Lehalle–Fernandez-Tapia, Cont–Kukanov–Stoikov, Budish–Cramton–Shim);
- derive optimal market-making quotes by stochastic control and calibrate them to data;
- build and evaluate order-book signals without fooling yourself;
- design a realistic backtest (queue position, latency, fees) and explain why most backtests lie;
- explain what infrastructure HFT on B3 requires and what it costs;
- do the after-fee, after-tax arithmetic of a strategy in Brazil;
- run a capstone project with explicit go/no-go gates, and judge for yourself whether it can make money.

## 2. An honest statement about money

The course is designed so you could make money from it. **Nothing in it guarantees that you will**, and Module 1 shows the evidence: in a CVM dataset of Brazilians who day-traded mini-index futures for 300+ days, 97% lost money and only about 1% earned more than the minimum wage (Chague, De-Losso & Giovannetti, 2019). True HFT is an industrial business: firms with colocated servers, exchange fee programs, and teams of PhDs and engineers. The course gives you the same intellectual toolkit those firms use. Module 16 sets out the paths where that toolkit pays, from the most to the least likely:

1. a career at a trading firm, bank or hedge fund (the highest expected value, by far);
2. medium-frequency systematic strategies, where retail latency is not fatal;
3. a professional HFT operation later, with capital and partners;
4. markets with lower entry barriers (e.g. crypto) as a training ground.

## 3. Prerequisites

- Probability at the level of a first graduate course (conditional expectation, Markov chains, Poisson processes). Module 3 reviews what is needed, including the parts of stochastic calculus and control you may not have seen.
- Linear algebra, basic optimization, basic statistics (regression, hypothesis testing).
- Programming: Python. You will read C++/Rust-flavored discussions in Module 13 but not need to write them.

## 4. Structure

| # | Module | Weeks | Core reading |
|---|---|---|---|
| | **Part I — Foundations** | | |
| 1 | [Orientation: what HFT is, who profits, and the honest economics](01-orientation.md) | 0.5 | Menkveld (2016); Chague et al. (2019) |
| 2 | [Markets from zero: economics for mathematicians, B3, futures](02-markets-from-zero.md) | 1 | Harris ch. 1–8; Hull, chapter on futures mechanics |
| 3 | [Mathematical toolkit: point processes, stochastic calculus, control](03-math-toolkit.md) | 1.5 | Cartea–Jaimungal–Penalva ch. 5 |
| 4 | [Microstructure I: information and adverse selection](04-microstructure-information.md) | 1 | Glosten–Milgrom (1985); Kyle (1985); Harris ch. 10, 14 |
| 5 | [Microstructure II: inventory, liquidity, price impact](05-microstructure-inventory-liquidity.md) | 1 | Ho–Stoll (1981); Harris ch. 13, 19; BBDG ch. 11–12 |
| | **Part II — The limit order book** | | |
| 6 | [LOB mechanics, data and stylized facts (with B3 specifics)](06-lob-mechanics-and-data.md) | 1 | Gould et al. (2013); BBDG ch. 3–4 |
| 7 | [Stochastic models of the LOB](07-lob-models.md) | 1 | Cont–Stoikov–Talreja (2010); Huang–Lehalle–Rosenbaum (2015) |
| | **Part III — Strategies** | | |
| 8 | [Optimal market making](08-optimal-market-making.md) | 2 | Avellaneda–Stoikov (2008); Guéant–Lehalle–Fernandez-Tapia (2013); CJP ch. 10 |
| 9 | [Short-horizon signals and fair value](09-signals.md) | 1.5 | Cont–Kukanov–Stoikov (2014); Stoikov (2018) |
| 10 | [Latency arbitrage, the arms race, and HF statistical arbitrage](10-latency-arbitrage-and-stat-arb.md) | 1 | Budish–Cramton–Shim (2015); Aquilina–Budish–O'Neill (2022) |
| 11 | [Optimal execution](11-optimal-execution.md) | 0.5 | Almgren–Chriss (2001); CJP ch. 6–7 |
| | **Part IV — Engineering and evaluation** | | |
| 12 | [Backtesting and simulation without fooling yourself](12-backtesting.md) | 1 | hftbacktest docs; Bailey–López de Prado (2014) |
| 13 | [Infrastructure and latency (B3 connectivity, colocation)](13-infrastructure.md) | 1 | B3 access manuals; *Signals and Threads* episodes |
| 14 | [Risk management and performance measurement](14-risk-and-performance.md) | 0.5 | Baron et al. (2019) |
| | **Part V — Brazil and money** | | |
| 15 | [Brazil: regulation, costs, taxes, how to set up](15-brazil.md) | 0.5 | B3 Tarifação; Receita Federal rules |
| 16 | [Capstone project and the paths to money](16-capstone.md) | 4+ | — |
| | [Solutions to selected problems](solutions.md) | | |
| | [Annotated literature list](../LITERATURE.md) | | |

## 5. How to work through a module

Each module has the same parts:

- **Objectives**: what you should be able to do afterwards.
- **Readings**: *required* (do them) and *further* (when you want depth). Book references use the abbreviations below.
- **Lecture notes**: self-contained, with derivations.
- **Problem set**: theory and calculation. Starred (★) problems are harder. Selected solutions are in `solutions.md`; try for at least 30 minutes before looking.
- **Lab**: run and modify code in this repository.

A good weekly rhythm: notes first (2–3 h), required reading (3–4 h), problems (2–3 h), lab (2–3 h).

### Abbreviations

- **CJP**: Cartea, Jaimungal & Penalva, *Algorithmic and High-Frequency Trading*, Cambridge UP, 2015.
- **BBDG**: Bouchaud, Bonart, Donier & Gould, *Trades, Quotes and Prices*, Cambridge UP, 2018.
- **Harris**: L. Harris, *Trading and Exchanges: Market Microstructure for Practitioners*, Oxford UP, 2003.
- **FPR**: Foucault, Pagano & Röell, *Market Liquidity: Theory, Evidence, and Policy*, Oxford UP (2nd ed. 2023).
- **Guéant**: O. Guéant, *The Financial Mathematics of Market Liquidity*, CRC Press, 2016.
- **LL**: Lehalle & Laruelle (eds.), *Market Microstructure in Practice*, World Scientific (2nd ed. 2018).

If you buy only two books, buy **Harris** (for the economics and institutions) and **CJP** (for the mathematics). **BBDG** is the third.

## 6. Assessment (self-assessment)

| Component | Weight | What "pass" means |
|---|---|---|
| Problem sets (modules 2–15) | 30% | ≥ 70% of non-starred problems solved |
| Labs | 30% | each lab run, modified, and its result explained in your own words |
| Checkpoint A (after M5) | 10% | a 2-page note explaining the economics of the bid–ask spread to a non-specialist |
| Checkpoint B (after M9) | 10% | GLFT calibrated and evaluated in `hftlab`, with a P&L decomposition |
| Capstone (M16) | 20% | passes Gates 0–2 of the capstone plan, with a written report |

## 7. The laboratory: `hftlab`

```
hftlab/lob.py         price-time priority order book (the matching engine)
hftlab/sim.py         event-driven market: fundamental value, liquidity providers,
                      noise traders, latency snipers, your agent with feed/order latency
hftlab/strategies.py  JoinBest (naive), Avellaneda-Stoikov, GLFT
hftlab/signals.py     imbalance, weighted mid / micro-price, OFI
hftlab/calibrate.py   estimate sigma, A, k
hftlab/brazil.py      WIN/WDO/IND/DOL specs, B3 fee model, day-trade tax
hftlab/experiment.py  multi-session evaluation and summary statistics
notebooks/            the labs as Jupyter notebooks: theory recap, code, plots, exercises
cpp/                  the order book in C++, benchmarked against the Python one
scripts/              the labs as plain scripts, plus mt5_recorder.py for real data
tests/                unit tests (python -m pytest -q)
results/              outputs of the experiment scripts
```

Do the labs in the **notebooks** (`jupyter lab notebooks/`, or open them in VS Code): you see code, results and explanations together, and you can change a parameter and re-run one cell. Python is the right language for all of this course's work; Module 13 explains, with a measurement, when C++ becomes necessary.

The simulator is **not** calibrated to real B3 data. It is designed so the mechanisms are visible and the conclusions are qualitatively right. Module 12 explains what changes on real data, and the capstone moves you onto real data.
