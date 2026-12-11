# Module 6 — The limit order book: mechanics, data and stylized facts

## Objectives

- Describe the LOB as a data structure and as a dynamical system driven by add, cancel and execute events.
- Know the matching rules and session phases of B3, and the data levels: L1, L2/market-by-price, L3/market-by-order.
- Reconstruct a book from messages and validate it; classify trades by aggressor side.
- Know the stylized facts of LOB data and which of them `hftlab` does and doesn't reproduce.
- Know where to get Brazilian market data, and what each source is good for.

## Readings

**Required**
- M. Gould, M. Porter, S. Williams, M. McDonald, D. Fenn & S. Howison, "Limit order books", *Quantitative Finance* 13(11) (2013): 1709–1742. A survey; read sections 1–4.
- BBDG, ch. 3 (limit order books) and ch. 4 (empirical properties).
- B3, *Manual de Procedimentos Operacionais de Negociação* and the PUMA Trading System pages: matching rules, order types, auctions, price bands. Skim, and know where to look things up.

**Further**
- CJP, ch. 1 and ch. 3–4 (empirical evidence).
- C. Lee & M. Ready, "Inferring trade direction from intraday data", *Journal of Finance* 46(2) (1991).
- LOBSTER (lobsterdata.com): free sample files of NASDAQ order-level data with documentation. Excellent for practice.

---

## 6.1 The book as a data structure

At any time the book is two sets of **price levels**: bids (descending) and asks (ascending). Each level holds a **FIFO queue** of orders. `hftlab/lob.py` implements exactly this: a dict of price → deque, plus heaps for best-price lookup.

**Events** (what an exchange's market-by-order feed tells you):

| Event | Effect |
|---|---|
| New (add) | a limit order joins the back of the queue at its price (or trades first, if marketable) |
| Cancel | an order leaves its queue |
| Modify | price change, or quantity *increase*, usually loses priority (treated as cancel + new); quantity *decrease* usually keeps priority. Check the venue's rules. |
| Execution / trade | the aggressor matches against the front of the opposite queue(s) |

**Matching.** B3's continuous session uses **price-time priority**: better price first, then earlier arrival. Some other venues use pro-rata allocation at a price level (some interest-rate futures elsewhere), which changes the game completely: size, not speed, gets you fills.

**Session phases on B3** (details vary by product; check the current trading hours page):
- pre-opening with an **opening auction** (orders accumulate; a theoretical price is published; matching at a single price);
- **continuous trading**;
- a **closing call** for equities;
- **volatility auctions**: when a price would move outside the allowed "tunnel" (*túnel de negociação / limites de oscilação*), trading switches to an auction. Your strategy must handle these state changes.

![Price-time priority. Orders at the same price form a first-in-first-out queue; a new order waits behind everything already there.](figures/fig06_queue.svg)

## 6.2 Market data: levels, feeds and time

| Level | Content | Typical use |
|---|---|---|
| **L1** | best bid/ask, sizes, last trade | retail charts, simple signals |
| **L2 / MBP** (market by price) | aggregated size at each of the top $N$ price levels | imbalance, depth signals |
| **L3 / MBO** (market by order) | every individual order event, with order IDs | queue position, exact reconstruction, serious backtests |

B3's market data feed (**UMDF**) disseminates the book to participants with incremental messages plus snapshot and recovery channels; order-level depth is available through it. In practice an individual gets B3 data **through a broker's platform** (MetaTrader 5, Nelogica Profit and others), typically aggregated and sampled. Professional firms take the raw feed in colocation (Module 13).

**Feed mechanics you must understand:**
- **Sequence numbers.** Each message carries one. A gap means you lost data. Request recovery or rebuild from a snapshot, and never trade on a book you know is broken.
- **Incremental vs snapshot.** Incremental messages update your local book; snapshots let you (re)start.
- **Multiple timestamps.** Exchange matching time, feed send time, your NIC receive time, your application time. Backtests must use **the time you would have known**, not the exchange time (look-ahead bias).
- **Clocks.** Brasília time (UTC−3, no daylight saving since 2019) vs US Eastern time (UTC−4 in US summer, UTC−5 in winter). The US equity open at 9:30 ET is 10:30 in Brasília during US daylight time and 11:30 otherwise, and it's one of the most volatile moments of the B3 day.

## 6.3 Reconstructing and validating a book

Pseudocode for an MBO book builder:

```
on Add(id, side, price, qty):    book[side][price].append(id); orders[id] = (side, price, qty)
on Cancel(id):                   remove id from its queue
on Modify(id, new_price, new_qty): apply venue rule (priority loss -> remove + append)
on Execute(id, qty):             decrement; remove if zero
after each message batch:        assert best_bid < best_ask (no crossed book in continuous trading)
                                 assert sizes are positive; sequence has no gaps
```

**Validation checklist:** no crossed or locked books outside auctions; aggregated depth equals the venue's MBP snapshot at checkpoints; trade volume matches the official daily volume; no negative quantities; timestamps monotone per channel.

## 6.4 Trade direction (aggressor side)

Many feeds flag the aggressor. When they don't:
- **Quote rule.** A trade above the mid is buyer-initiated; below the mid, seller-initiated.
- **Tick test.** A trade at a higher price than the previous trade is a buy; lower is a sell; equal inherits the previous sign.
- **Lee–Ready.** Quote rule first, tick test for trades at the mid. Be careful with quote/trade timestamp alignment.

The sign series $\varepsilon_t$ feeds everything: OFI, Kyle λ, markouts, propagators.

## 6.5 Stylized facts of LOB data

Gould et al. (2013) and BBDG ch. 4 document these, across markets:

1. **Most orders are cancelled.** Order-to-trade ratios of 10:1 to 100:1 are common, higher for HFT accounts.
2. **Event clustering.** Activity is bursty (Hawkes branching ratio near 1; Module 3).
3. **Intraday seasonality.** U-shaped volume and volatility, spikes at macro releases. In Brazil: Copom decisions, IPCA, the US open, US CPI and payrolls, FOMC.
4. **Heavy tails** of returns at short horizons, and volatility clustering.
5. **Long memory of trade signs** (Module 5).
6. **Depth profile.** For small-tick assets, average depth is hump-shaped (maximum a few ticks from the best). For large-tick assets, it's concentrated at the best levels.
7. **Spread.** Large-tick: almost always one tick. Small-tick: a wide distribution.
8. **Price changes happen when queues deplete**, and the probability of an up-move is strongly related to queue imbalance (Module 7, Module 9).

**What `hftlab` reproduces and what it doesn't.** It reproduces a 1-tick spread, deep queues, depletion-driven price changes, imbalance predictability and OFI linearity (Lab 9). It **doesn't** reproduce long memory of signs (noise market orders are i.i.d.), Hawkes clustering, intraday seasonality or volatility clustering. Lab 6 asks you to add one of them. Every simulator is wrong in specific ways; know which ways.

![Two minutes of the `hftlab` market. Best bid and ask move in one-tick steps and follow the lead-market price V with a lag; that lag is what Modules 9 and 10 exploit.](figures/fig06_session.svg)

## 6.6 Data sources for Brazil

| Source | What you get | Cost | Good for |
|---|---|---|---|
| B3 public historical data (daily quotes, e.g. the COTAHIST files) | daily OHLC and volume, all instruments | free | low-frequency research, universes |
| B3 regulatory / daily bulletin downloads ("Pesquisa por pregão", trade-by-trade files for listed instruments) | trade records for recent sessions | free | trade-level studies; check what history is offered |
| B3 UP2DATA and market-data products | historical and intraday data delivered to institutions | paid (institutional) | serious research |
| Broker platforms (MetaTrader 5, Nelogica Profit, ...) | live book depth (aggregated) and ticks, some history, replay | usually low cost with an account | recording your own data (`scripts/mt5_recorder.py`), paper trading |
| Commercial vendors | historical tick and depth | paid | backtesting |
| LOBSTER samples (NASDAQ) | full order-level data, a few days | free samples | learning MBO processing |
| Crypto exchanges' public APIs | full-depth books, trades, often free historical dumps | free | practicing everything in this course on real data |

**Practical advice.** Start recording WIN and WDO from a broker platform *now*, even before you know what you'll do with it. A few weeks of your own recorded data, with its known limitations, is worth more than reading about data you don't have. For order-level accuracy, plan on paid data or institutional access later.

## 6.7 Data hygiene

- Store raw data immutable. Derive cleaned versions with code, never by hand.
- Record receive timestamps with a synchronized clock (NTP at least; PTP in colocation).
- Handle contract rolls (WIN changes symbol every two months; WDO every month).
- Mark auction periods, halts and data gaps explicitly.
- Validate (§6.3) before analyzing.

---

## Problem set 6

1. **Book reconstruction.** Starting from an empty book, apply: Add(1, buy, 100, 5), Add(2, buy, 100, 3), Add(3, sell, 102, 4), Add(4, sell, 101, 2), Add(5, buy, 101, 3), Cancel(2), Add(6, sell, 100, 6). Give the book and the list of trades (price, qty, maker id, aggressor side) after each event. Check with `hftlab.lob.OrderBook`.
2. **Queue position.** After the events above, a new buy order joins at the best bid. How many contracts are ahead of it?
3. **Trade classification.** Trades: 100.0, 100.5, 100.5, 100.0, 100.0, 100.5 with mids 100.25 throughout. Classify by quote rule and by tick test. Where do they disagree and why?
4. **Clock alignment.** A US CPI release is at 8:30 ET. At what Brasília time does it occur in January? In July?
5. **Order-to-trade ratio.** An account sends 120,000 new orders, 115,000 cancellations and gets 4,000 fills in a day. Compute its order-to-trade ratio. Why do exchanges sometimes charge for excessive messaging?
6. ★ **Look-ahead.** You backtest a strategy using exchange timestamps for both market data and your decisions. Your real feed latency is 3 ms. Give two concrete ways this inflates backtest P&L for a market-making strategy.

## Lab 6

**Notebook:** [`notebooks/00_getting_started.ipynb`](../notebooks/00_getting_started.ipynb) runs this lab step by step, with plots and exercises (open it with `jupyter lab` or in VS Code).

1. **Stylized facts in `hftlab`.** Run a session with `record_trades=True` and compute: (a) the spread distribution from `sim.sample_bid/sample_ask`; (b) the autocorrelation of trade signs at lags 1–50 (`sim.trades` rows are `(t, side, price, qty, mid_before)`); (c) the distribution of inter-trade times. Compare with §6.5.
2. **Add long memory.** Modify the noise-trader process in `sim.py` so a "metaorder" arrives occasionally (rate 1/60 s) and then sends same-sign child market orders for a random duration. Re-measure the sign autocorrelation. What happens to the profitability of `join_best`? (Expect adverse selection to rise. Explain why.)
3. **Real data (optional now, required in the capstone).** Install MetaTrader 5 from a Brazilian broker that offers B3 depth (a demo account is enough), and run `scripts/mt5_recorder.py --symbol <current WIN> --minutes 30` on Windows. Load the CSVs and reproduce (a)–(c) on real WIN data.

## Key takeaways

- LOB = price levels of FIFO queues; events are add, cancel, modify, execute. B3 uses price-time priority, with auctions and price tunnels.
- L1 < L2 (MBP) < L3 (MBO). Queue-position work needs MBO.
- Use the timestamp at which you would have known the data.
- Know the stylized facts and which ones your simulator lacks.
- Start recording real data early.
