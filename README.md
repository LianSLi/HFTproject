# HFTproject — High-Frequency Trading & Market Microstructure, applied to B3 (Brazil)

A self-contained **graduate-level course** plus a **working laboratory** (`hftlab`) for learning high-frequency trading from zero economics (assuming mathematical maturity) up to research level, with a capstone project designed to test, with real data and explicit go/no-go gates, whether a strategy can make money on B3.

> **Honest upfront:** nothing here guarantees profits. In Brazil, 97% of individuals who day-traded mini-index futures for 300+ days lost money (Chague, De-Losso & Giovannetti, 2019). The course teaches the same toolkit professional firms use, shows with experiments why naive approaches lose, and gives a staged plan that stops you early and cheaply if the evidence says no. The highest-expected-value use of this material is usually a quant career; the capstone is built to serve that too.

## Start here

1. **Read the book: [`book/HFT-course.pdf`](book/HFT-course.pdf)**. It holds all 16 modules, 21 figures, typeset math, solutions and the literature list, as a print-quality PDF. The same text is in `course/` as markdown.
2. Install and run the lab:
   ```bash
   python -m pip install -r requirements.txt  # numpy, matplotlib, jupyter, pytest
   python -m pytest -q                         # 15 tests
   jupyter lab notebooks/                      # the labs, as notebooks
   ```
3. Work through the modules in order: notes → readings → problem set → **notebook**.

## Course map

| Part | Modules |
|---|---|
| I. Foundations | [1 Orientation & honest economics](course/01-orientation.md) · [2 Markets from zero](course/02-markets-from-zero.md) · [3 Math toolkit](course/03-math-toolkit.md) · [4 Information & adverse selection](course/04-microstructure-information.md) · [5 Inventory, liquidity, impact](course/05-microstructure-inventory-liquidity.md) |
| II. The order book | [6 LOB mechanics, data, B3](course/06-lob-mechanics-and-data.md) · [7 LOB models](course/07-lob-models.md) |
| III. Strategies | [8 Optimal market making](course/08-optimal-market-making.md) · [9 Signals & fair value](course/09-signals.md) · [10 Latency arbitrage & stat arb](course/10-latency-arbitrage-and-stat-arb.md) · [11 Optimal execution](course/11-optimal-execution.md) |
| IV. Engineering | [12 Backtesting](course/12-backtesting.md) · [13 Infrastructure & latency](course/13-infrastructure.md) · [14 Risk & performance](course/14-risk-and-performance.md) |
| V. Brazil & money | [15 Regulation, costs, taxes](course/15-brazil.md) · [16 Capstone & paths to money](course/16-capstone.md) |
| Extras | [Solutions](course/solutions.md) · [Annotated literature (incl. Jane Street & other firm material)](LITERATURE.md) · [Experiment results](results/experiments.md) |

## What the experiments show (simulated market, 1 tick = R\$1, WIN-like)

| Finding | Evidence |
|---|---|
| Naive "join the best bid/ask" loses in every session, despite earning the spread on every fill | −R\$303/session; adverse selection exactly cancels spread capture (M5, M8) |
| Avellaneda–Stoikov / GLFT inventory control alone still loses | fills adversely selected, 1 s markout ≈ −1 tick (M8) |
| The same model with a **lead-market fair value** and **fast** reaction is profitable | +R\$24/session, positive in 92% of sessions (M8, M9) |
| That edge vanishes with latency | profitable at ≤1 ms one-way; break-even ~2.5 ms; losing at 20 ms (M10, M13) |
| A naive "touch = fill" backtest flips the sign | +R\$213 naive vs −R\$312 true, same market and strategy (M12) |
| B3 fees for a small trader ≈ half the WIN spread per round trip | fee sweep (M15) |
| Volatile strategies can pay tax in losing years | day-trade tax lab (M15) |

The simulator is **not calibrated to real B3 data**. It is built to make mechanisms visible. The capstone moves you onto real data.

## Repository layout

```
book/HFT-course.pdf  the whole course as a book (cover, contents, figures, math)
course/           16 modules + syllabus + solutions (lecture notes, readings, problem sets, labs)
course/figures/   the 21 figures (made by scripts/make_figures.py)
notebooks/        the labs as executed Jupyter notebooks (theory recap, code, plots, exercises)
LITERATURE.md     annotated bibliography
hftlab/           the laboratory
  lob.py            price-time priority order book (matching engine)
  sim.py            event-driven market: fundamental value, liquidity providers, noise traders,
                    latency snipers, your agent with feed/order latency and FIFO queue position
  strategies.py     JoinBest, Avellaneda-Stoikov, GLFT (fair value: mid / weighted mid / lead price)
  signals.py        imbalance, weighted mid, OFI
  calibrate.py      sigma, A, k estimation
  brazil.py         WIN/WDO/IND/DOL specs, B3 fee model, day-trade tax (20%, IRRF 1%, DARF 6015)
  experiment.py     multi-session evaluation
  plotstyle.py      shared plot style
cpp/              the same order book in C++ + a benchmark against the Python one (Module 13)
scripts/          the labs as plain scripts, figure and notebook builders, mt5_recorder.py (Windows)
book/             builds the PDF and web version (pandoc + KaTeX + Chromium)
tests/            unit tests
results/          experiment outputs
```

## Labs

Each lab is a Jupyter notebook in `notebooks/` (already executed, so you can read the results on GitHub before running anything):

| Notebook | Module | What you do |
|---|---|---|
| `00_getting_started` | 2, 6 | build an order book by hand, walk the book, queue position, a simulated session |
| `04_glosten_milgrom` | 4 | spread = μ(V_H − V_L), learning, the zero-profit transfer |
| `05_pnl_decomposition` | 5, 8 | P&L = spread capture + adverse selection + inventory − fees |
| `07_queue_model` | 7 | queue imbalance vs (2/π)·arctan(x/y) |
| `08_market_making` | 8 | calibrate σ, A, k; GLFT quotes; run market makers |
| `09_signals` | 9 | imbalance, OFI, lead–lag |
| `10_latency` | 10, 13 | what a millisecond is worth |
| `11_execution` | 11 | Almgren–Chriss schedules and frontier |
| `12_backtest_bias` | 12 | naive vs realistic backtest |
| `13_python_vs_cpp` | 13 | the same order book in Python and C++: identical results, ~40× speed gap |
| `15_costs_and_taxes` | 15 | B3 fees and the monthly day-trade tax |

The same experiments as command-line scripts:

| Script | Module | What it shows |
|---|---|---|
| `scripts/lab_glosten_milgrom.py` | 4 | spread = μ(V_H − V_L); learning; zero-profit transfer |
| `scripts/lab_pnl_decomposition.py` | 5, 8 | P&L = spread capture + adverse selection + inventory − fees |
| `scripts/lab_queue_model.py` | 7 | queue imbalance vs (2/π)·arctan(x/y) |
| `scripts/run_experiments.py` | 8–10, 15 | strategies, latency sweep, fee sweep |
| `scripts/lab_signals.py` | 9 | imbalance, OFI (slope ∝ 1/depth), lead–lag |
| `scripts/lab_execution.py` | 11 | Almgren–Chriss frontier |
| `scripts/lab_backtest_bias.py` | 12 | naive vs true backtest |
| `scripts/lab_tax.py` | 15 | fees and day-trade tax over a year |
| `scripts/mt5_recorder.py` | 6, 16 | record WIN/WDO book + trades via MetaTrader 5 (Windows; untested here) |

## Python or C++?

Python for research, backtesting and everything in this course; C++ (or Rust/FPGA) for the hot path of a colocated system. `cpp/` measures the gap on the same order book (about 30 ns vs 1.1 µs per operation, identical results). From home or a VPS your round trip to B3 is milliseconds, so that gap does not matter yet. See Module 13.

## Rebuilding the book, figures and notebooks

```bash
python scripts/make_figures.py        # course/figures/*.svg
python scripts/build_notebooks.py     # notebooks/*.ipynb (executes them)
cd book && npm install && cd ..       # KaTeX + fonts, once (needs node and pandoc)
python book/build.py                  # book/HFT-course.pdf and book/build/web/
```

## Disclaimer

Educational material, not investment, tax or legal advice. Fees, taxes and regulations change; verify with B3, the Receita Federal, CVM and a qualified professional before trading.
