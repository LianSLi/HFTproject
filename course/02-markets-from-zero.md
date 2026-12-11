# Module 2 — Markets from zero: economics for mathematicians

## Objectives

- Explain why people trade, and why that makes some trading positive-sum and some zero-sum.
- Describe the institutions of a modern market (exchange, broker, clearing house, regulator) and their B3/CVM instances.
- Know every common order type and the vocabulary: bid, ask, spread, depth, tick, liquidity.
- Price an index future by cost of carry; compute P&L, margin and leverage for WIN and WDO.
- State the martingale hypothesis and what it implies for short-horizon trading.

## Readings

**Required**
- Harris, ch. 1–8 (introduction, the trading industry, orders, market structures, order-driven markets, brokers, why people trade). This is the best single introduction to the economics of trading.
- J. Hull, *Options, Futures, and Other Derivatives*, the chapter on mechanics of futures markets (margin, daily settlement, delivery).
- B3, product pages for "Futuro Mini de Ibovespa" and "Futuro Mini de Dólar" (contract specifications).

**Further**
- R. Shiller, *Financial Markets* (Yale open course; also on Coursera): economics intuition, free.
- D. Luenberger, *Investment Science*: a mathematician-friendly finance text.
- CVM, *O Mercado de Valores Mobiliários Brasileiro* (free PDF from CVM's Portal do Investidor): Brazilian institutions.
- B3 educational portal (B3 Educação): free courses in Portuguese on derivatives and mini contracts.

---

## 2.1 Why markets exist

A market brings together people who want to exchange risk, money over time, or goods. Four motives drive trading (Harris, ch. 8):

1. **Investing / saving.** Moving consumption through time: buying assets today to sell later.
2. **Hedging (risk transfer).** An exporter receiving dollars in 3 months sells dollar futures today to lock the exchange rate. The hedger accepts an expected cost to reduce risk, like buying insurance.
3. **Speculation on information.** Someone who believes they know something not yet in the price trades to profit from it.
4. **Liquidity needs.** A fund facing redemptions must sell, whatever the price.

**Positive-sum vs zero-sum.** When motives differ, trading creates value. The hedger's risk reduction is worth more to them than the expected cost, and the counterparty is paid to bear it. But **relative to price changes over short horizons**, trading is a zero-sum game: every tick one side gains, the other side loses exactly that, and after fees it's negative-sum. Market makers and HFTs live in this short-horizon world. Their profits must come out of the pockets of other short-horizon participants. Those participants usually lose willingly: they pay for *immediacy* because they have non-speculative reasons to trade now.

## 2.2 Institutions (with the Brazilian instances)

| Role | What it does | In Brazil |
|---|---|---|
| **Exchange** | Runs the matching engine: receives orders, matches buyers and sellers under public rules, disseminates market data | **B3** (Brasil, Bolsa, Balcão), PUMA Trading System |
| **Broker** | Your legal gateway to the exchange; checks your risk, routes orders, keeps your account | *Corretoras* (XP, BTG, Genial, Itaú, etc.), called "participantes de negociação" |
| **Clearing house / CCP** | Becomes buyer to every seller and seller to every buyer; collects margin; guarantees settlement | B3 Clearing (B3 is vertically integrated: exchange + clearing + depository) |
| **Depository / custodian** | Holds securities on your behalf | B3 Central Depository |
| **Regulator** | Writes and enforces rules for the securities market | **CVM** (Comissão de Valores Mobiliários). FX: Banco Central. |
| **Market supervisor** | Monitors trading for manipulation, enforces exchange rules | **BSM** (BSM Supervisão de Mercados) |
| **Tax authority** | Taxes your gains | Receita Federal |

You can't send orders to B3 directly as an individual. You always trade *through* a broker. Even an HFT firm in colocation sends orders under a broker's sponsorship (Module 13).

## 2.3 Market structures

- **Order-driven (limit order book).** Anyone can post a limit order; orders are matched by price-time priority. B3's continuous session works this way. So do most futures and equities exchanges.
- **Quote-driven (dealer).** Designated dealers quote prices; customers trade against them (FX interbank, many bonds).
- **Call auctions.** Orders accumulate and match at a single clearing price that maximizes volume. B3 runs an opening auction, a closing call, and auctions after volatility halts ("leilão").
- **Hybrid.** Order-driven with designated market makers who have quoting obligations in exchange for fee benefits. B3 runs formal market-maker programs in many products.

## 2.4 Orders

| Order | Meaning |
|---|---|
| **Limit order** | Buy at most / sell at least price *p*. If it doesn't trade immediately it *rests* in the book and supplies liquidity. |
| **Market order** | Trade now at the best available prices. Takes liquidity, pays the spread. |
| **Marketable limit** | A limit order priced through the opposite best; trades immediately up to its limit. |
| **Stop / stop-limit** | Becomes a market / limit order when price touches a trigger. Used for loss limits; dangerous in fast markets. |
| **Time in force** | *Day*; *IOC / FAK* (immediate-or-cancel, a.k.a. fill-and-kill: trade what you can now, cancel the rest); *FOK* (fill-or-kill: all or nothing); *GTC/GTD* (good till cancelled / date). |
| **Iceberg** | Shows only part of the quantity; the rest refills as it trades. |
| **Post-only** | Rejected if it would trade immediately (guarantees you are a liquidity provider). Availability depends on venue and broker. |

**Makers and takers.** The resting order in a trade is the *maker* (liquidity provider). The incoming order is the *taker* (liquidity demander), also called the *aggressor*. Some exchanges charge makers and takers differently.

![A limit order book (a snapshot from `hftlab`). Bids, the buy limit orders, rest below asks, the sell limit orders. The gap between the best bid and the best ask is the spread; the mid is halfway between.](figures/fig02_order_book.svg)

## 2.5 Prices and liquidity

- **Bid** = best (highest) buy price in the book; **ask** (offer) = best (lowest) sell price.
- **Spread** = ask − bid. **Mid** = (bid + ask)/2.
- **Tick size** = minimum price increment. For WIN: 5 index points.
- **Depth** = quantity available at a price level, or cumulatively near the top.
- **Liquidity** is the ability to trade quickly, in size, at low cost. Kyle (1985) splits it into three dimensions: **tightness** (spread), **depth** (size available), **resiliency** (how fast the book refills after a trade).

The cost of a round trip (buy then sell immediately with market orders) is about one spread plus fees. For a single market order of size *Q*, the cost relative to the mid is half the spread, plus impact if *Q* exceeds the size at the best price, plus fees.

## 2.6 Futures, in detail

A **futures contract** is a standardized agreement to buy or sell an underlying at a fixed price on a future date. Both sides post **margin** (collateral) with the clearing house. Every day, gains and losses are settled in cash (**daily settlement**, *ajuste diário*) against the official settlement price. So a futures position is, economically, a bet on the change in the futures price, with leverage.

### Pricing by cost of carry

Let $S$ be the spot index and $r$ the risk-free rate. If the index pays dividend yield $q$, no-arbitrage gives

$$F_{t,T} = S_t \, e^{(r-q)(T-t)}.$$

*Argument.* Borrow $S_t$, buy the index basket, short the future. At $T$ you deliver the basket for $F$ and repay $S_t e^{r(T-t)}$ (net of dividends received). Any other $F$ yields riskless profit. Brazil quotes rates on a 252-business-day basis: $F = S \,(1+r)^{du/252}$ (ignoring dividends), with $du$ the number of business days to expiry. Brazilian rates are high (double digits in 2025), so the Ibovespa future trades well above the spot index, and the gap shrinks to zero at expiry.

### The Brazilian contracts you will use

| Contract | Underlying | Point value | Tick | Tick value | Expiries |
|---|---|---|---|---|---|
| **WIN** (mini Ibovespa) | Ibovespa | R\$0.20 | 5 points | **R\$1.00** | Even months, the Wednesday closest to the 15th |
| **IND** (full Ibovespa) | Ibovespa | R\$1.00 | 5 points | R\$5.00 | same |
| **WDO** (mini dollar) | US\$10,000, quoted in R\$ per US\$1,000 | R\$10.00 | 0.5 points | **R\$5.00** | Monthly, first business day of the month |
| **DOL** (full dollar) | US\$50,000 | R\$50.00 | 0.5 points | R\$25.00 | same |

*(Verify current specifications on B3's product pages; they occasionally change.)*

**Ticker codes.** Symbol + month letter + year: F=Jan, G=Feb, H=Mar, J=Apr, K=May, M=Jun, N=Jul, Q=Aug, U=Sep, V=Oct, X=Nov, Z=Dec. So `WINZ26` is the December 2026 mini-index, and `WDOF27` is the mini-dollar expiring on the first business day of January 2027. Volume concentrates in the front contract; traders **roll** to the next one before expiry.

### Worked example: P&L, margin, leverage

You buy 2 WIN at 130,000 and sell them at 130,150 the same day.

- Gain: 150 points × R\$0.20 × 2 = **R\$60.00** = 30 ticks × R\$1 × 2.
- B3 fees (placeholder R\$0.25/contract/side): 4 × 0.25 = R\$1.00.
- Net: R\$59.00. Day-trade tax at 20% on the month's net gains (Module 15).

**Notional** of one WIN at 130,000 points: 130,000 × 0.20 = **R\$26,000**. Brokers commonly ask only around R\$100–200 of day-trade margin per WIN contract. That is leverage on the order of **100×** or more. A 1% move in the index (1,300 points) is R\$260 per contract, more than the margin. Leverage is why retail day traders can lose more than their deposit, and why risk limits (Module 14) aren't optional.

## 2.7 The martingale hypothesis, and what it leaves for HFT

If prices fully reflect available information, then the expected future price given today's information equals today's price (adjusted for a risk premium that is negligible at short horizons):

$$\mathbb{E}[P_{t+h} \mid \mathcal{F}_t] \approx P_t.$$

(Samuelson, "Proof that properly anticipated prices fluctuate randomly", 1965.) If the price were predictable, traders would trade on the prediction until it vanished. Consequences:

- **Directional prediction at short horizons is hard, and small.** Microstructure gives *some* predictability: order-book imbalance, order flow, lead–lag across instruments (Module 9). It is typically a fraction of a tick, so it's valuable only to whoever can act on it at low cost and high speed.
- **The transaction price is not the efficient price.** Trades bounce between bid and ask, which creates negative autocorrelation in trade-price returns (Roll, 1984; Module 4). The "efficient price" is a latent variable you estimate: mid, weighted mid, micro-price.
- **Market making doesn't need prediction.** It earns the spread from impatient traders. It must, however, *avoid* trading with better-informed traders (adverse selection) and control inventory risk. Modules 4, 5 and 8 build this up.

## 2.8 The ecology of participants

| Participant | Horizon | Why they trade | Typical behavior |
|---|---|---|---|
| Pension funds, asset managers | months–years | investing | large orders executed by algorithms over hours/days (Module 11) |
| Hedgers (exporters, banks) | weeks–months | risk transfer | trade in WDO/DOL and DI futures |
| Foreign institutional investors | varied | investing, macro bets | a large share of B3 equity volume |
| Retail investors / day traders | seconds–years | speculation, entertainment | market orders, stops; mostly uninformed at short horizons |
| Market makers / HFT | ms–minutes | provide liquidity, arbitrage | many orders, few trades, flat at end of day |
| Arbitrageurs | seconds–days | price discrepancies | futures vs spot, ADRs, ETFs |

## 2.9 Glossary (English ↔ Portuguese)

bid = *compra / oferta de compra*; ask/offer = *venda / oferta de venda*; spread = *spread*; order book = *livro de ofertas*; tick = *tick / variação mínima*; market order = *ordem a mercado*; limit order = *ordem limitada*; daily settlement = *ajuste diário*; margin = *margem de garantia*; fees = *emolumentos / taxa de registro*; brokerage = *corretagem*; expiry = *vencimento*; roll = *rolagem*; call auction = *leilão*; market maker = *formador de mercado*.

---

## Problem set 2

1. **Cost of carry.** Ibovespa spot = 130,000. The DI rate for the period is 12% p.a. (252-day basis), with 40 business days to expiry. Ignoring dividends, compute the fair price of the index future and the "basis" F − S in points and in R\$ per WIN contract.
2. **Arbitrage.** Suppose the future trades 300 points above your fair value from Problem 1. Describe the arbitrage trade, its cash flows, and two real-world frictions that could make it unprofitable.
3. **Daily settlement.** You buy 1 WDO at 5,500.0 (R\$/US\$1000) on Monday. Settlement prices: Monday 5,520.0, Tuesday 5,490.5, Wednesday you close at 5,505.0. Compute each daily cash flow and verify the total equals the price change × point value.
4. **Leverage and ruin.** You hold 10 WIN with R\$2,000 of margin. Index volatility is 1.2% per day. Assuming normal returns, estimate the probability that a single day's loss exceeds your margin.
5. **Spread cost.** A retail trader does 20 round trips per day in WIN with market orders, paying one tick of spread per round trip plus R\$0.50 in fees, for 21 days. How much does the trader pay per month just in costs? What gross edge per round trip is needed to break even?
6. **Who trades with whom?** For each participant type in §2.8, say whether they are more likely to use limit or market orders, and why.
7. ★ **Martingales and the bid–ask bounce.** Let the efficient price $m_t$ be a random walk, and let each trade print at $m_t + \tfrac{s}{2}\varepsilon_t$ with $\varepsilon_t = \pm 1$ i.i.d. equally likely. Show that consecutive trade-price changes have covariance $-s^2/4$. (This is Roll's model; Module 4 uses it to estimate spreads.)

## Lab 2 — contract arithmetic in code

**Notebook:** [`notebooks/00_getting_started.ipynb`](../notebooks/00_getting_started.ipynb) runs this lab step by step, with plots and exercises (open it with `jupyter lab` or in VS Code).

```python
from hftlab.brazil import WIN, WDO, IND, DOL, FeeModel, cost_summary
for c in (WIN, IND, WDO, DOL):
    print(c.symbol, c.tick_value)
print(cost_summary(WIN, FeeModel(b3_per_side=0.25)).notes)
```

1. Write a function `pnl(contract, side, entry, exit, qty, fees)` returning net R\$, and test it against the worked example.
2. Write a function `fair_future(spot, rate_aa, du)` and reproduce Problem 1.
3. Using B3's current fee page for WIN, update `FeeModel` with today's real fee for your expected volume band. How many ticks per round trip must you earn to break even?

## Key takeaways

- Trading across motives can create value; short-horizon speculation is zero-sum before costs and negative-sum after.
- B3 is exchange + clearing + depository; you always trade through a broker; CVM regulates.
- WIN: R\$1 per tick; WDO: R\$5 per tick. Leverage is extreme.
- Prices are close to martingales; microstructure predictability is small and expensive to harvest.
