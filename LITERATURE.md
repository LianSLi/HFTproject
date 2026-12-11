# Annotated literature list

Organized by level and purpose. ★ = core (do read). Module numbers show where each item is used.

## A note on "firm material" (Jane Street and others)

Quant trading firms publish excellent material on **how to think**: probability, expected value, making markets under uncertainty, adverse selection, engineering culture. They **don't** publish how their strategies work. That's their business. The deep technical content on HFT is in the academic literature, and much of it is written by people who have worked at trading firms. Bouchaud chairs Capital Fund Management; Lehalle has led quantitative research teams at a broker and at asset managers; Stoikov has worked as a practitioner. Use the firm material for intuition, interviews and culture, and the papers and books for the models.

| Firm | What they publish | Why it's useful | Module |
|---|---|---|---|
| **Jane Street** | free *Probability and Markets* guide; **Figgie** (a trading card game invented at the firm in 2013 to teach trading; free on iOS/Android); ★ *Signals and Threads* podcast (market structure, low-latency engineering, clock synchronization...); tech blog and talks; monthly puzzles; student programs | thinking in expected value and adverse selection; how a top firm engineers trading systems | 1, 4, 13, 16 |
| **IMC** | **Prosperity**: a yearly global algorithmic + manual trading challenge (Prosperity 4 ran 14–30 April 2026; >18,000 teams) | the closest thing to practicing market making and arbitrage against designed counterparties, free | 8–10, 16 |
| **Optiver** | *Ready Trader Go* market-making competition (intermittent); interview materials emphasizing mental math and probability | market-making games, speed of reasoning | 16 |
| **Hudson River Trading** | engineering blog (low-latency systems, C++, research infrastructure) | infrastructure | 13 |
| **Capital Fund Management (CFM)** | research papers (Bouchaud and colleagues) | the empirical science of markets | 5–7 |
| Industry talks | C. Cook, "When a Microsecond Is an Eternity" (CppCon 2017) | low-latency C++ in trading | 13 |

## 1. Economics and institutions (start here)

- ★ L. Harris, *Trading and Exchanges: Market Microstructure for Practitioners*, Oxford UP, 2003. The best single book on how markets work and who trades why. (M2, M4, M5, M15)
- ★ B. Johnson, *Algorithmic Trading and DMA: An Introduction to Direct Access Trading Strategies*, 4Myeloma Press, 2010. Order types, exchange mechanics, execution algorithms; practical. (M2, M11, M13)
- J. Hull, *Options, Futures, and Other Derivatives*, Pearson (any recent edition). Chapters on futures mechanics. (M2)
- D. Luenberger, *Investment Science*, Oxford UP. A finance introduction for mathematically trained readers. (M2)
- R. Shiller, *Financial Markets* (Yale open course / Coursera). Free economics intuition. (M2)
- CVM, *O Mercado de Valores Mobiliários Brasileiro* (free PDF, Portal do Investidor); B3 Educação free courses. Brazilian institutions. (M2, M15)
- D. MacKenzie, *Trading at the Speed of Light*, Princeton UP, 2021. How the HFT industry and its technology actually work, from a sociologist. (M1, M13)
- M. Lewis, *Flash Boys*, 2014; S. Patterson, *Dark Pools*, 2012. Narratives, one-sided; read for atmosphere. (M1)

## 2. Market microstructure theory

- ★ L. Glosten & P. Milgrom (1985), "Bid, ask and transaction prices in a specialist market with heterogeneously informed traders", *JFE* 14(1). (M4)
- ★ A. Kyle (1985), "Continuous auctions and insider trading", *Econometrica* 53(6). (M4)
- T. Ho & H. Stoll (1981), "Optimal dealer pricing under transactions and return uncertainty", *JFE* 9(1). (M5)
- S. Grossman & M. Miller (1988), "Liquidity and market structure", *Journal of Finance* 43(3). (M5)
- R. Roll (1984), "A simple implicit measure of the effective bid-ask spread", *Journal of Finance* 39(4). (M4)
- M. O'Hara, *Market Microstructure Theory*, Blackwell, 1995. The classic theory text. (M4)
- T. Foucault, M. Pagano & A. Röell, *Market Liquidity: Theory, Evidence, and Policy*, Oxford UP (2nd ed. 2023). Modern graduate textbook. (M4, M5)
- J. Hasbrouck, *Empirical Market Microstructure*, Oxford UP, 2007. Econometrics of trading data. (M4, M6)
- D. Easley, N. Kiefer, M. O'Hara & J. Paperman (1996), PIN, *Journal of Finance* 51(4); D. Easley, M. López de Prado & M. O'Hara (2012), VPIN, *RFS* 25(5); T. Andersen & O. Bondarenko (2014), critique, *JFM* 17. (M4)

## 3. Mathematics of algorithmic and high-frequency trading

- ★ Á. Cartea, S. Jaimungal & J. Penalva, *Algorithmic and High-Frequency Trading*, Cambridge UP, 2015 (CJP). The core mathematical textbook: stochastic control for execution, market making, statistical arbitrage, order imbalance. (M3, M8–M11)
- ★ J.-P. Bouchaud, J. Bonart, J. Donier & M. Gould, *Trades, Quotes and Prices: Financial Markets Under the Microscope*, Cambridge UP, 2018 (BBDG). Empirical science of the LOB, impact, Hawkes, the Kyle model, market making. (M3, M5–M7)
- O. Guéant, *The Financial Mathematics of Market Liquidity: From Optimal Execution to Market Making*, CRC Press, 2016. (M8, M11)
- C.-A. Lehalle & S. Laruelle (eds.), *Market Microstructure in Practice*, World Scientific (2nd ed. 2018). Practitioner view. (M6, M12)
- F. Abergel, M. Anane, A. Chakraborti, A. Jedidi & I. Muni Toke, *Limit Order Books*, Cambridge UP, 2016. (M7)
- S. Shreve, *Stochastic Calculus for Finance II*, Springer, 2004; H. Pham, *Continuous-time Stochastic Control and Optimization with Financial Applications*, Springer, 2009. (M3)

## 4. Core papers by topic

**Market making**
- ★ M. Avellaneda & S. Stoikov (2008), "High-frequency trading in a limit order book", *Quantitative Finance* 8(3). (M8)
- ★ O. Guéant, C.-A. Lehalle & J. Fernandez-Tapia (2013), "Dealing with the inventory risk: a solution to the market making problem", *Mathematics and Financial Economics* 7(4). (M8)
- O. Guéant (2017), "Optimal market making", *Applied Mathematical Finance* 24(2). (M8)
- Á. Cartea, S. Jaimungal & J. Ricci (2014), "Buy low, sell high: a high frequency trading perspective", *SIAM J. Financial Mathematics* 5(1). (M8)
- F. Guilbaud & H. Pham (2013), "Optimal high-frequency trading with limit and market orders", *Quantitative Finance* 13(1). (M8)

**Order book models and signals**
- ★ M. Gould et al. (2013), "Limit order books", *Quantitative Finance* 13(11). Survey. (M6)
- ★ R. Cont, S. Stoikov & R. Talreja (2010), "A stochastic model for order book dynamics", *Operations Research* 58(3). (M7)
- R. Cont & A. de Larrard (2013), "Price dynamics in a Markovian limit order market", *SIAM J. Financial Mathematics* 4(1). (M7)
- W. Huang, C.-A. Lehalle & M. Rosenbaum (2015), "Simulating and analyzing order book data: the queue-reactive model", *JASA* 110(509). (M7)
- J. D. Farmer, P. Patelli & I. Zovko (2005), "The predictive power of zero intelligence in financial markets", *PNAS* 102(6). (M7)
- ★ R. Cont, A. Kukanov & S. Stoikov (2014), "The price impact of order book events", *J. Financial Econometrics* 12(1). (M9)
- ★ S. Stoikov (2018), "The micro-price: a high-frequency estimator of future prices", *Quantitative Finance* 18(12). (M9)
- K. Xu, M. Gould & S. Howison (2019), "Multi-level order-flow imbalance in a limit order book", arXiv:1907.06230. (M9)
- T. Hayashi & N. Yoshida (2005), *Bernoulli* 11(2); M. Hoffmann, M. Rosenbaum & N. Yoshida (2013), *Bernoulli* 19(2). Asynchronous covariance and lead–lag. (M9)
- E. Bacry, I. Mastromatteo & J.-F. Muzy (2015), "Hawkes processes in finance", *Market Microstructure and Liquidity* 1(1). (M3)
- Z. Zhang, S. Zohren & S. Roberts (2019), "DeepLOB", *IEEE Trans. Signal Processing* 67(11). (M9)

**Impact and execution**
- ★ R. Almgren & N. Chriss (2001), "Optimal execution of portfolio transactions", *Journal of Risk* 3(2). (M11)
- A. Obizhaeva & J. Wang (2013), "Optimal trading strategy and supply/demand dynamics", *JFM* 16(1). (M11)
- J.-P. Bouchaud, Y. Gefen, M. Potters & M. Wyart (2004), "Fluctuations and response in financial markets", *Quantitative Finance* 4(2). (M5)
- F. Lillo & J. D. Farmer (2004), "The long memory of the efficient market", *SNDE* 8(3). (M5)

**The HFT industry**
- ★ A. Menkveld (2016), "The economics of high-frequency trading: taking stock", *Annual Review of Financial Economics* 8. (M1)
- ★ E. Budish, P. Cramton & J. Shim (2015), "The high-frequency trading arms race", *QJE* 130(4). (M10)
- M. Aquilina, E. Budish & P. O'Neill (2022), "Quantifying the high-frequency trading 'arms race'", *QJE* 137(1). (M10)
- M. Baron, J. Brogaard, B. Hagströmer & A. Kirilenko (2019), "Risk and return in high-frequency trading", *JFQA* 54(3). (M1, M14)
- A. Menkveld (2013), "High frequency trading and the new market makers", *JFM* 16(4). (M5)
- J. Brogaard, T. Hendershott & R. Riordan (2014), "High-frequency trading and price discovery", *RFS* 27(8). (M10)
- A. Menkveld & M. Zoican (2017), "Need for speed? Exchange latency and liquidity", *RFS* 30(4). (M10)

**Backtesting and statistics**
- ★ D. Bailey & M. López de Prado (2014), "The deflated Sharpe ratio", *Journal of Portfolio Management* 40(5). (M12)
- D. Bailey, J. Borwein, M. López de Prado & Q. Zhu (2017), "The probability of backtest overfitting", *Journal of Computational Finance* 20(4). (M12)
- C. Harvey, Y. Liu & H. Zhu (2016), "...and the cross-section of expected returns", *RFS* 29(1). (M12)
- M. López de Prado, *Advances in Financial Machine Learning*, Wiley, 2018. (M9, M12)
- L. Zhang, P. Mykland & Y. Aït-Sahalia (2005), "A tale of two time scales", *JASA* 100. (M3)

## 5. Brazil

- ★ F. Chague, R. De-Losso & B. Giovannetti (2019), "Day trading for a living?", working paper (SSRN 3423101; FGV EESP TD 525). 97% of persistent mini-index day traders lost money. (M1, M15)
- F. Chague & B. Giovannetti (2025), "The COVID-19 and day-trade pandemics in Brazil", *Brazilian Review of Finance*. (M1)
- M. Perlin, "The effects of the introduction of market makers in the Brazilian equity market", *Brazilian Review of Finance* (liquidity effects of B3's market-maker program). (M5)
- R. Prado (2018), "High frequency trading (HFT) em câmera lenta: compreender para regular", FGV master's thesis on HFT regulation in Brazil. (M15)
- B3 primary documents (current versions on b3.com.br): *Tarifação* (fee rules) and per-product fee pages; HFT tariff program; colocation commercial policy and price table; DMA models; *Manual de Acesso*; product specifications for WIN, WDO, IND, DOL; trading hours; circuit-breaker and price-limit rules. (M2, M13, M15)
- CVM Resolutions 30/2021 (suitability), 50/2021 (KYC/AML), 21/2021 (managers), 62/2022 (manipulation and unfair practices); Lei 6.385/1976 arts. 27-C and 27-D. (M15)
- Receita Federal guidance on variable income (day trade 20%, IRRF 1%, DARF 6015). (M15)
- B3 news releases on latency (≈350 µs in 2025, target < 300 µs in 2026) and colocation usage. (M1, M13)

## 6. Software and data

- **hftbacktest** (github.com/nkaz001/hftbacktest; docs at hftbacktest.readthedocs.io). Market-replay backtesting with queue-position and latency models; GLFT tutorials. Python (Numba) with a Rust core. (M12, M16)
- **ABIDES** (agent-based interactive discrete event simulation; open source). (M7, M12)
- **LOBSTER** (lobsterdata.com). Free NASDAQ order-level sample data. (M6)
- **MetaTrader 5 Python package** (Windows only; talks to a running MT5 terminal): `copy_ticks_from`, `market_book_get`, `order_send`. Used by `scripts/mt5_recorder.py`. (M6, M13, M16)
- Nelogica Profit: the most common Brazilian retail trading platform, with its own strategy language and market replay. (M6)

## 7. Interview preparation (career path)

- X. Zhou, *A Practical Guide to Quantitative Finance Interviews* ("the green book").
- T. Crack, *Heard on the Street: Quantitative Questions from Wall Street Job Interviews*.
- Jane Street's *Probability and Markets* guide; Figgie; IMC Prosperity; firms' own careers pages.
