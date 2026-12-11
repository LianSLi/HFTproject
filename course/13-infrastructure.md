# Module 13 — Infrastructure and latency (with B3 connectivity)

## Objectives

- Decompose tick-to-trade latency into its components and estimate each one.
- Know B3's access models (the four DMA models, colocation) and what each implies for latency, cost and legal setup.
- Understand the low-latency engineering stack: networking, kernel bypass, CPU and memory discipline, FPGAs, clock synchronization.
- Estimate the cost of a professional setup and decide which strategies are feasible at your latency tier.

## Readings

**Required**
- B3, "Direct Market Access (DMA)" page and *Manual de Acesso da B3* / access regulations: skim to understand the access models and responsibilities.
- C. Cook, "When a Microsecond Is an Eternity: High Performance Trading Systems in C++", CppCon 2017 (talk, on YouTube).
- Jane Street, *Signals and Threads* podcast: pick two engineering episodes (networking, low-latency systems, clock synchronization).

**Further**
- B3 colocation commercial policy and price table (current version on b3.com.br).
- Hudson River Trading's engineering blog; Jane Street's tech blog and talks.
- D. Mackenzie, *Trading at the Speed of Light: How Ultrafast Algorithms Are Transforming Financial Markets* (Princeton UP, 2021): a sociologist's detailed account of the HFT industry and its technology.

---

## 13.1 The latency budget

**Tick-to-trade**: from the moment a market data packet arrives at your network card to the moment your order leaves it. **Round trip**: add the network to and from the exchange and the exchange's own processing.

| Component | Retail platform from home | Colocated software | Colocated FPGA |
|---|---|---|---|
| Network to/from the exchange | 1–20 ms each way (distance, ISP, broker routing) | < 1 µs–a few µs (cross-connect) | same |
| Broker / platform layers | ms to tens of ms | broker's pre-trade risk in the path: µs to tens of µs | same or hardware risk checks |
| Feed decoding | — (platform does it) | 0.1–2 µs | tens of ns |
| Strategy decision | Python: 10 µs–ms | C++/Rust: 0.1–5 µs | tens–hundreds of ns |
| Order encoding and send | — | 0.1–2 µs | tens of ns |
| Exchange matching | ~350 µs (B3's 2025 figure; target < 300 µs in 2026) | same for everyone | same |

The figures are orders of magnitude, not quotes. **The exchange's latency is the same for everybody.** What matters for races is *who arrives first*, which is determined by the rest of the chain.

**Physics.** Light in fiber travels at about $2\times10^8$ m/s, so **5 µs per km**. Microwave through air is about 3.3 µs/km and is used on land routes where speed pays (e.g. Chicago–New York), not across oceans. Inside a colocation facility, exchanges often equalize cable lengths so that every rack is the same distance from the matching engine.

![Orders of magnitude of the latency budget in §13.1, on a log scale.](figures/fig13_latency_ladder.svg)

## 13.2 Accessing B3

You always need a **broker** (participante de negociação) to sponsor your access, run pre-trade risk controls, and be responsible to the exchange. B3 describes four DMA models:

| Model | How orders flow | Who uses it |
|---|---|---|
| **DMA 1: traditional** | your software → broker's infrastructure → B3 | retail platforms (MetaTrader 5, Nelogica Profit, broker home brokers), small algos |
| **DMA 2: via DMA provider** | your software → a certified third-party provider network → B3 | professional traders without their own infrastructure |
| **DMA 3: direct connection** | your own connection to B3, sponsored by a broker | firms with their own infrastructure outside B3's data center |
| **DMA 4: colocation** | your servers inside B3's data center | HFT firms |

**Protocols.** B3 offers FIX-based and binary (SBE-encoded) interfaces for order entry, and its UMDF market-data feed for the book. Certified order-entry solutions (including MetaTrader 5) are listed on B3's site. Professional firms certify their own software with B3 before going live.

**Pre-trade risk.** Brokers (and B3) apply pre-trade limits: maximum order size, maximum position, price bands, message rates. These checks sit in the order path, so their latency counts. Low-latency brokers sell "risk checks in hardware" for this reason.

## 13.3 The low-latency engineering stack

- **Language.** C++ or Rust for the hot path: no garbage collection pauses, explicit memory layout. Python for research, monitoring and slow-path logic.
- **Memory discipline.** Preallocate everything; no `malloc`/`new` in the hot path; cache-friendly data structures (arrays over pointer-chasing trees); avoid false sharing.
- **CPU.** Pin threads to isolated cores, disable frequency scaling and hyper-threading on hot cores, and busy-poll instead of sleeping.
- **Networking.** Kernel bypass (vendor user-space network stacks, DPDK) to avoid system-call and interrupt overhead; multicast feeds; hardware timestamps on the NIC.
- **FPGAs.** Parse the feed and fire pre-computed orders in hardware ("tick-to-trade in tens of nanoseconds"). Used for the most latency-sensitive races.
- **Clocks.** Precision Time Protocol (PTP) with hardware timestamping, so you can measure latency and order events across machines correctly. Without synchronized clocks your latency measurements, and therefore your backtests' latency models, are fiction.
- **Logging.** Log every message with hardware timestamps to a lock-free buffer, then write it to disk on a different core. These logs are what you calibrate backtests with (Module 12).

### Python or C++? A measurement

Which language is "best for HFT" depends on which part of the system you mean.

- **Research, backtesting, calibration and monitoring: Python.** Data handling (numpy, pandas, polars), statistics and plotting are fast to write, and Jupyter notebooks keep code, results and explanations together. Nearly every quant desk does research this way. The heavy numerical work runs in compiled libraries underneath.
- **The hot path (feed handler, book, strategy decision, order gateway): C++** (or Rust), and FPGAs for the fastest races. You need predictable nanosecond-to-microsecond latency, no garbage-collector pauses and control over memory layout.

The repository measures the gap instead of asserting it. `cpp/orderbook.hpp` is a C++ version of `hftlab/lob.py` with the same matching rules. `cpp/bench.cpp` and `scripts/bench_python_lob.py` feed both books the same pseudo-random stream of 200,000 orders (50% limit orders, 35% cancels of recent orders, 15% market orders), and check that both produce identical fills and final book.

| | Python (`hftlab/lob.py`) | C++ (`cpp/orderbook.hpp`, `-O2`) |
|---|---|---|
| mean time per operation | ≈ 1.1 µs | ≈ 30 ns |
| median / 99th / 99.9th percentile per operation | — | ≈ 40–50 ns / 100–130 ns / 0.3–0.4 µs (timer overhead included) |
| fills, filled quantity, notional, final book | identical | identical |

![The same order book in Python and C++: identical results, about 40 times apart in speed.](figures/fig13_cpp_python.svg)

The C++ version is about **40× faster**. That comes from integer price indexing into a flat array, a preallocated order pool with O(1) cancels and no allocation on the hot path, not from the language alone. Python's `deque.remove` cancel is O(queue length), so its gap widens when queues are long. Your numbers will differ by machine; re-run them.

**What this means for you.** At the retail or VPS tier (Module 13.5), your round trip is 2–100 ms. A 1 µs Python book update is 0.001–0.05% of that, irrelevant next to network and broker latency, so **use Python** (and notebooks) for everything in this course and in the capstone's Track A. C++ starts to matter once you are colocated and your total budget is tens of microseconds. Learn it if you aim at a professional HFT career: it is the language of the hot path at most firms.

## 13.4 What it costs (order of magnitude)

The only firm public numbers are B3's colocation price tables, which are adjusted yearly by inflation. A 2021 press report cited about R\$7,700/month for a traditional rack and R\$16,000/month for the newer high-performance equipment on a three-year contract. A minimal serious setup adds connections, B3 market data fees, broker sponsorship and risk-check fees, servers and network cards, certification, legal and accounting, and above all people. **Rough estimate (mine, not a quote): hundreds of thousands to several million reais per year**, before the first trade. Get current quotes from B3 and brokers before planning anything.

## 13.5 Matching strategy to latency tier

| Your tier | Feasible | Not feasible |
|---|---|---|
| Home + retail platform (10–100 ms) | strategies whose edge lasts **seconds to days**; good execution of slower signals; research | market making on public information; latency arbitrage |
| VPS near B3 / broker-hosted (1–5 ms) | slower market making on less competitive products, if fees allow; short-horizon signals that decay over ≥ 100 ms | competing in the main races on WIN/WDO |
| Colocation, software (µs) | market making, most arbitrage | the very fastest races (if competitors use FPGAs) |
| Colocation, FPGA (sub-µs) | everything, at a cost | — |

Lab 10's latency sweep is the cartoon version of this table: the same strategy and information went from consistently profitable to losing as latency went from 0.5 ms to 20 ms.

---

## Problem set 13

1. **Latency budget.** A retail setup: home → broker in São Paulo 8 ms, broker gateway and risk 3 ms, broker → B3 1 ms, B3 matching 0.35 ms, plus the same path back for the acknowledgement. Your Python strategy takes 2 ms. What is your decision-to-ack round trip? What fraction is under your control?
2. **Fiber.** B3's data center is in the São Paulo metropolitan area. Estimate the minimum round-trip time over fiber from (a) Campinas (~100 km of fiber), (b) Rio (~430 km), (c) Brasília (~1,000 km).
3. **Clock error.** Your two servers' clocks differ by an unknown offset uniformly distributed in ±200 µs (NTP-grade). You measure "feed-to-order" latency as the difference of their timestamps. What is the measurement error? Why does it matter for the race analysis of Module 10?
4. **Colocation economics.** In `hftlab`, moving from 20 ms to 0.5 ms one-way changed the strategy from −R\$17 to +R\$24 per 30-minute session, at 1 contract. Assume (heroically) that this scales linearly with size up to 20 contracts and that a trading day has 14 sessions and a year 250 days. Compare the implied annual gain with the cost range in §13.4. List three reasons the linear scaling assumption is wrong.
5. ★ **Message budget.** A market maker requotes both sides every time its fair value moves by 0.25 ticks. Fair value changes 20 times per second on average. Estimate messages per day. If a broker caps you at 200 messages per second, what hysteresis rule (Module 8, §8.5e) keeps you under the cap while losing the least queue priority?

## Lab 13

**Notebook:** [`notebooks/13_python_vs_cpp.ipynb`](../notebooks/13_python_vs_cpp.ipynb) runs this lab step by step, with plots and exercises (open it with `jupyter lab` or in VS Code).

1. **Measure your Python.** Time `GLFT.quotes()` and `OrderBook.submit_limit()` with `timeit`. Where does the time go? Re-implement `GLFT.quotes` without object creation and measure again.
2. **Measure a real platform (optional).** With MetaTrader 5 on a demo account, send and cancel limit orders far from the market and log `time.perf_counter_ns()` around `order_send` and the time of the acknowledgement. Build the latency distribution (median, 99th percentile). This number, not a guess, goes into your backtests.

## Key takeaways

- Latency = network + broker/risk layers + your software + exchange. The exchange part is the same for everyone.
- B3 access always goes through a broker: DMA 1–4, colocation being DMA 4.
- Low latency is an engineering discipline (C++/Rust, kernel bypass, FPGAs, PTP), and it is expensive.
- Choose strategies whose edge outlives your latency.
