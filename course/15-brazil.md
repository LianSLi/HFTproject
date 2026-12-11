# Module 15 — Brazil: regulation, costs, taxes, and how to set up

> **Disclaimer.** This module is educational. Tax and regulatory rules change, and details depend on your situation. Confirm with B3's current documents, the Receita Federal, and a Brazilian accountant (*contador*) or lawyer before acting. Figures marked as placeholders are for learning only.

## Objectives

- Know the institutions and rules that govern algorithmic trading in Brazil.
- Compute all-in trading costs (B3 fees, brokerage, platform) and the break-even edge.
- Compute monthly day-trade taxes, including IRRF and loss carry-forward, and understand their effect on a volatile strategy.
- Compare the ways to set up: individual, company (prop trading), investment fund.
- Recognize manipulation and conduct rules that automated strategies can break by accident.

## Readings

**Required**
- B3, *Tarifação* document (current version) and the fee pages for Ibovespa and dollar futures, including the day-trade progressive reduction tables.
- Receita Federal, guidance on taxation of variable income (*renda variável*): day trade, swing trade, DARF 6015. The annual *Perguntas e Respostas* for the personal income tax return has a variable-income chapter.
- CVM Resolution 62/2022 (market manipulation, fraud and unfair practices).

**Further**
- CVM Resolution 30/2021 (suitability) and Resolution 50/2021 (KYC/anti-money-laundering).
- CVM Resolution 21/2021 (portfolio managers), if you consider managing third-party money.
- B3 HFT tariff program and market-maker programs (current rules).
- Harris, ch. 12 (bluffers and market manipulation).
- Chague, De-Losso & Giovannetti (2019) again, now with the cost arithmetic in mind.

---

## 15.1 Who's who

| Institution | Role for you |
|---|---|
| **CVM** | securities regulator: rules on intermediaries, manipulation, funds, managers |
| **B3** | exchange, clearing, depository; fee schedule; access rules; market data |
| **BSM** | market supervision; investigates irregular trading; investor compensation mechanism (MRP) |
| **Banco Central** | FX regulation (relevant if you move money abroad or trade FX) |
| **Receita Federal** | taxes on your gains |
| **Your broker** | account, KYC, suitability, pre-trade risk, platform, tax reports (*notas de corretagem*) |

## 15.2 Ways to trade

**As an individual (pessoa física).** Open an account at a broker; pass KYC (Res. CVM 50) and the suitability assessment (Res. CVM 30). Trade through the broker's platforms (home broker, MetaTrader 5, Nelogica Profit, ...) or via API where offered. Automated strategies ("robôs") are allowed on these platforms, and **you are responsible for what they do**. This is DMA 1 (Module 13).

**As a company trading its own capital (proprietary trading).** A company (PJ) opens an account at a broker and trades its own money. This is the usual structure for small prop firms. It can use DMA 2–4, including colocation, under the broker's sponsorship. It is taxed as a company (IRPJ/CSLL under the chosen regime), with very different rules from individuals. You need an accountant from day one.

**As a fund manager.** Managing other people's money requires CVM authorization as a portfolio manager (Res. CVM 21) and a regulated fund structure. That's a different business: regulatory capital, compliance, investor relations. Not a starting point.

**Becoming an exchange participant** (a broker) is for financial institutions.

## 15.3 Costs

For a WIN day trade by an individual, the components are:

| Cost | Typical (placeholder; check current tables) |
|---|---|
| B3 fees (*emolumentos* + *taxa de registro*) | on the order of R\$0.25 per contract per side in the first volume band (≈ R\$0.50 per round trip), lower with B3's progressive day-trade reductions |
| Brokerage (*corretagem*) | often zero for mini contracts at retail brokers; "zero brokerage" doesn't remove B3 fees |
| Platform / market data | monthly subscription for professional platforms or depth data |
| ISS | municipal tax on brokerage, when brokerage is charged |

With WIN's tick worth R\$1.00 and the spread usually 1 tick, **B3 fees for a small trader are about half the bid–ask spread per round trip**. That is the single most important number for a Brazilian retail market maker. `hftlab.brazil.cost_summary()` computes it:

```
A round trip in WIN costs R$0.50; one tick is worth R$1.00.
You must capture 0.50 ticks per round trip just to break even before taxes.
```

**Fee sensitivity in `hftlab`** (`results/experiments.md`, section 4):

| fee per side | GLFT (fair value = lead price) net R\$/session | join_best net R\$/session |
|---|---|---|
| R\$0.00 | +33.8 | −113.3 |
| R\$0.10 | +29.7 | −189.4 |
| R\$0.25 | +23.7 | −303.5 |
| R\$0.50 | +13.5 | −493.7 |

A selective strategy (few, good fills) is robust to fees. A high-volume, low-edge strategy is destroyed by them. Large professional participants pay much less per contract (volume tiers, programs), which is part of their structural advantage (Module 1).

![Fee sensitivity from `results/experiments.md`: a low-turnover strategy survives higher fees; a high-turnover one is destroyed by them.](figures/fig15_fees.svg)

## 15.4 Taxes for individuals (as of late 2026)

**Day trade** (opening and closing in the same day, on any B3 market: stocks, futures, options):

- **Rate: 20%** on the month's **net** day-trade result (gains minus losses minus costs). There is **no exemption**; the R\$20,000/month exemption applies only to *swing-trade sales of stocks*.
- **IRRF of 1%** ("dedo-duro") is withheld by the broker on each day's positive day-trade result. It's a prepayment, credited against the monthly tax.
- **Losses** from day trade offset only day-trade gains, and are carried forward to later months without expiry.
- **Payment:** you compute it yourself and pay a **DARF, code 6015**, by the last business day of the following month. Amounts under R\$10 roll over to the next month.
- **Annual return:** month-by-month results are reported in the annual income tax return (DIRPF).

**Swing trade** (positions held overnight): 15% on net gains, IRRF 0.005% on sales, separate loss pool. For stocks only, sales up to R\$20,000 per month are exempt.

**Recent history.** In 2025 a provisional measure (MP 1.303/2025) proposed unifying rates on financial investments (including 17.5% for day trade) and quarterly assessment. It lapsed in Congress in October 2025 without becoming law, so the 20% monthly regime above remained. Tax reform proposals recur; **check the current rules every year**.

`hftlab.brazil.monthly_day_trade_tax` implements the rules above (simplified: one broker, day trade only):

```python
from hftlab.brazil import monthly_day_trade_tax
m = monthly_day_trade_tax([1000, -200, 500])   # three trading days
# gross 1300, tax 260, IRRF withheld 15, DARF 245
```

**The volatility trap.** Gains are taxed month by month, while losses only carry forward. A volatile strategy can therefore **lose money over a year and still have paid tax**. From `scripts/lab_tax.py` (WIN, 400 contracts/day, R\$100/day in fees):

| gross R\$/day | sd R\$/day | avg net pre-tax R\$/yr | avg tax | P(losing year) | avg tax paid in losing years |
|---|---|---|---|---|---|
| 90 | 300 | −2,832 | 387 | 73% | 202 |
| 150 | 300 | 12,522 | 2,555 | 0% | 0 |
| 150 | 1,500 | 11,590 | 4,560 | 34% | 1,578 |
| 250 | 1,500 | 36,330 | 8,142 | 6% | 1,877 |

(The carried-forward loss is still an asset if you keep trading profitably later; it's worthless if you stop.)

**Crypto** has its own, recently changed rules for individuals (domestic vs. foreign exchanges, reporting obligations). If you use crypto markets as a training ground (Module 1, path 4), get specific advice.

![One simulated year, 800 times, of a strategy with a R\$150/day edge and R\$1,500/day standard deviation, after B3 fees and monthly day-trade tax (`scripts/lab_tax.py`).](figures/fig15_tax.svg)

## 15.5 Conduct rules your algorithm can break by accident

CVM Resolution 62/2022 prohibits market manipulation, creating artificial conditions of demand, supply or price, fraudulent operations and unfair practices. The Securities Law (Lei 6.385/1976) makes market manipulation (art. 27-C) and insider trading (art. 27-D) crimes. Patterns to avoid, even if your code produces them by accident:

- **Spoofing / layering:** placing orders you don't intend to execute to move others' prices, then cancelling them. A buggy quoter that repeatedly places and cancels large orders on one side while trading on the other can *look* exactly like this.
- **Wash trades:** trading with yourself (e.g. two of your strategies crossing each other). Use self-trade prevention.
- **Marking the close / auction manipulation:** orders designed to influence settlement or auction prices.
- **Quote stuffing:** excessive messages that degrade the market.

Keep logs that explain *why* each order was sent. If BSM asks, you must be able to answer.

## 15.6 A setup checklist for the capstone

1. Broker account with access to WIN/WDO depth data and an MT5 (or other API) **demo** account.
2. Recording pipeline running (`scripts/mt5_recorder.py`) on a machine with a synchronized clock.
3. Spreadsheet or script for monthly tax (DARF 6015) before the first live trade.
4. Written loss limits (daily, total) and kill-switch procedure (Module 14).
5. A check of the broker's forced-close time and margin rules for day trades.
6. A conversation with an accountant if you plan to trade through a company or at scale.

---

## Problem set 15

1. **Monthly tax.** Daily day-trade results (net of fees) for a month: +300, −150, +80, −500, +900, −50, +120 (R\$). Carried-forward loss: R\$400. Compute the IRRF withheld, the tax due, the DARF amount and the loss carried out. Check with `monthly_day_trade_tax`.
2. **Break-even.** A strategy captures on average 0.7 ticks per round trip on WIN before fees. With fees of R\$0.25/side, what is the net edge per round trip, and how many round trips per day are needed to make R\$5,000/month after 20% tax?
3. **Fee tiers.** Read B3's current day-trade reduction table for the index family. At what monthly volume does the per-contract fee fall meaningfully? What does that imply about who can run a high-volume, low-edge strategy profitably?
4. **PF vs PJ.** List three non-tax differences between trading as an individual and as a company (access, risk, obligations).
5. **Conduct.** Your market maker has a bug: after each fill it cancels and re-sends all orders 50 times in 10 ms. What conduct and operational problems does this create? Which limits from Module 14 would catch it?

## Lab 15

**Notebook:** [`notebooks/15_costs_and_taxes.ipynb`](../notebooks/15_costs_and_taxes.ipynb) runs this lab step by step, with plots and exercises (open it with `jupyter lab` or in VS Code).

1. Run `python scripts/lab_tax.py`. Change the strategy parameters to find the smallest daily gross edge that makes the after-tax result positive with probability 90% over a year.
2. Update `hftlab/brazil.py` `FeeModel` defaults with today's real B3 fee for your expected volume band (cite the document version in a comment), and re-run `scripts/run_experiments.py --quick`.

## Key takeaways

- You trade through a broker; CVM regulates, B3 and BSM supervise, Receita taxes.
- For an individual in WIN, B3 fees ≈ half the spread per round trip; selective strategies survive fees, volume strategies don't.
- Day trade: 20% monthly, 1% IRRF prepayment, losses carry forward only within day trade, DARF 6015. Volatile strategies can pay tax in losing years.
- Your algorithm's behavior is your legal responsibility; avoid patterns that look like spoofing or wash trading.
