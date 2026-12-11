# Module 7 — Stochastic models of the limit order book

## Objectives

- Know the main families of LOB models: zero-intelligence, Markovian queue models, queue-reactive models, Hawkes-driven models and agent-based simulators.
- Derive the probability of an up-move from the two best queue sizes in the diffusion limit: $\tfrac{2}{\pi}\arctan(x/y)$.
- Compute fill and depletion probabilities for an order at a given queue position.
- Choose a model for a purpose (simulation, fill probabilities, strategy design) and know its blind spots.

## Readings

**Required**
- R. Cont, S. Stoikov & R. Talreja, "A stochastic model for order book dynamics", *Operations Research* 58(3) (2010): 549–563.
- R. Cont & A. de Larrard, "Price dynamics in a Markovian limit order market", *SIAM Journal on Financial Mathematics* 4(1) (2013): 1–25.
- W. Huang, C.-A. Lehalle & M. Rosenbaum, "Simulating and analyzing order book data: the queue-reactive model", *JASA* 110(509) (2015): 107–122.

**Further**
- J. D. Farmer, P. Patelli & I. Zovko, "The predictive power of zero intelligence in financial markets", *PNAS* 102(6) (2005).
- BBDG, ch. 5–8 (single-queue dynamics, large-tick queues, joint dynamics of the best queues, the Santa Fe model).
- F. Abergel, M. Anane, A. Chakraborti, A. Jedidi & I. Muni Toke, *Limit Order Books* (Cambridge UP, 2016).
- D. Byrd, M. Hybinette & T. Balch, "ABIDES: Towards high-fidelity multi-agent market simulation" (2020), and its open-source code.

---

## 7.1 What models are for

| Purpose | Needs | Typical model |
|---|---|---|
| Fill probability of a resting order | queue depletion, cancellations ahead of you | birth–death queues (CST), queue-reactive |
| Probability of the next price move | joint dynamics of best queues | two-queue models, imbalance regressions |
| Backtesting a market maker | your orders interacting with others | replay with a queue model, or an agent-based simulator |
| Stress testing | realistic reactions to shocks | agent-based (ABIDES, `hftlab`) |
| Understanding "why" | tractable mechanisms | zero-intelligence, Kyle/GM |

No model does everything. Replay-based backtests (Module 12) need a queue model. Agent-based simulators need behavioral assumptions.

## 7.2 Zero intelligence: the Santa Fe model

Agents place orders **at random**:
- limit orders arrive at rate $\alpha$ per unit price per unit time, uniformly at prices relative to the opposite best;
- market orders arrive at rate $\mu$;
- each resting order is cancelled at rate $\delta$;
- all orders have size $\sigma$.

**Dimensional analysis.** Only a few combinations of parameters can determine a quantity with given units. For example, the spread must scale like $\mu/\alpha$ times a function of dimensionless numbers. Farmer, Patelli and Zovko (2005) fit this model to London Stock Exchange stocks and found it explains a large share of the cross-sectional variation in spreads and price diffusion, **with no strategic behavior at all**. The lesson: much of what we observe is the mechanical consequence of order flow and matching rules. The model fails, as it must, at predicting the profitability of strategies, because it has no information and no adaptation.

## 7.3 Cont–Stoikov–Talreja: a Markovian queue model

State: the number of orders at each price level relative to the best quotes. Events are independent Poisson streams:
- limit orders at distance $i$ ticks from the opposite best: rate $\lambda(i)$ (empirically a power law in $i$);
- market orders: rate $\mu$, consuming the best queue;
- cancellations: rate $\theta(i)$ per order at distance $i$.

The book is then a continuous-time Markov chain. Conditional probabilities such as

- the probability that the mid increases before it decreases,
- the probability that an order at the bid is executed before the mid moves,
- the probability that the spread closes before the mid moves,

reduce to **first-passage problems for birth–death chains**. CST compute them with Laplace transforms and continued fractions. Their key empirical result: these probabilities depend strongly on the current queue sizes, so the book carries short-term predictive information (Module 9).

**First passage for one queue.** Consider a queue of size $n$ with births at rate $\lambda$ and deaths at rate $\mu+n\theta$. Its depletion time $\tau_n$ has a Laplace transform $\hat f_n(s)=\mathbb{E}e^{-s\tau_n}$ satisfying a three-term recursion. Without cancellations ($\theta=0$) it is an M/M/1-type busy-period problem, with

$$\hat f_1(s) = \frac{(\lambda+\mu+s) - \sqrt{(\lambda+\mu+s)^2 - 4\lambda\mu}}{2\lambda},\qquad \hat f_n = \hat f_1^{\,n}.$$

## 7.4 Large-tick markets: the two-queue model

For WIN-like contracts the spread is almost always one tick, so the relevant state is the pair $(x,y)$: the sizes of the best bid and best ask queues. The price moves **up** when the ask queue empties, **down** when the bid queue empties. After a move, new queues appear (drawn from some distribution).

**Diffusion limit (Cont & de Larrard).** When order flow is heavy and the net flow into each queue is driftless, $(x,y)$ behaves like a two-dimensional Brownian motion in the positive quadrant. With independent components, the probability that $y$ hits zero first is the harmonic measure of the boundary $\{y=0\}$ seen from $(x,y)$. Map the quadrant to the upper half-plane with $z\mapsto z^2$: the starting angle $\vartheta=\arctan(y/x)$ doubles, and harmonic measure in the half-plane is linear in the angle. Hence

$$\boxed{\,\mathbb{P}(\text{next move up}\mid x,y) = 1 - \frac{2\vartheta}{\pi} = \frac{2}{\pi}\arctan\frac{x}{y}\,}$$

A large bid queue and a small ask queue mean the next move is probably up. With correlated queues the formula changes (the quadrant is sheared), but the qualitative message stays.

**Test it.** `scripts/lab_queue_model.py` measures $\mathbb{P}(\text{up})$ by imbalance bucket on `hftlab` data:

| bid share $x/(x+y)$ | observed P(up) | $\frac{2}{\pi}\arctan(x/y)$ |
|---|---|---|
| 0.0–0.1 | 0.354 | 0.039 |
| 0.2–0.3 | 0.433 | 0.209 |
| 0.4–0.5 | 0.508 | 0.435 |
| 0.6–0.7 | 0.536 | 0.684 |
| 0.9–1.0 | 0.677 | 0.959 |

The **direction** is right, but the theory is far too confident. Why? In `hftlab`, prices move mainly because the *fundamental value* moves and snipers or re-centering liquidity providers wipe out a whole queue at once. Queue sizes are only weakly informative about that. In real large-tick markets the fit is usually much closer, because queue depletion through ordinary order flow is the main mechanism. Treat this as a lesson in model risk: the same statistic can be highly or weakly predictive depending on *why* prices move.

![Queue imbalance and the direction of the next mid move in `hftlab`, against the two-queue diffusion formula of §7.4.](figures/fig07_queue_model.svg)

## 7.5 Queue-reactive models

Huang, Lehalle and Rosenbaum (2015) let intensities **depend on the state**: the rates of limit orders, cancellations and market orders at each of the best few levels are functions of the queue sizes there. Calibrating these functions (non-parametrically) from data on large-tick stocks yields a Markov model that reproduces queue size distributions, price move statistics and the reaction of the book to orders. A "reference price" mechanism lets the whole book shift after a depletion with some probability, capturing information arrival. It is the natural simulator for testing **execution and market-making tactics on large-tick contracts** such as WIN and WDO.

## 7.6 Hawkes-driven and agent-based models

- **Hawkes LOB models.** Multivariate Hawkes processes for the event types (market buy/sell, limit add/cancel at each side) capture clustering and cross-excitation, e.g. a market buy raises the intensity of further buys and of ask cancellations.
- **Agent-based simulators.** `hftlab` and ABIDES specify behavior for types of agents (value-driven liquidity providers, noise traders, informed snipers, your strategy) and let the book emerge from their interaction. Strength: your orders change the market, latency is explicit, and counterfactuals are possible. Weakness: results depend on behavioral assumptions that are hard to calibrate.
- **Generative ML models** (e.g. deep generative models trained on LOB messages) are an active research area. They are realistic in distribution but hard to trust for counterfactuals.

## 7.7 Your order in the queue

For a market maker on a large-tick contract, the question that matters is: *I have a bid at position $n$ (contracts ahead of me) in a queue of total size $Q$. What happens first?*

1. **I get filled**: market sells consume the $n$ ahead of me, then me. Cancellations from ahead of me help.
2. **The price moves up**: the ask queue depletes. My bid is now one tick behind the new best, and I'll probably cancel and rejoin at the back of a new queue.
3. **The price moves down through me**: the whole bid queue is consumed, me included. I'm filled, and the price immediately drops: adverse selection.

Outcome 3 is the "winner's curse" of Module 4, and its probability grows with $n$. That is why **queue position has economic value**, and why HFT firms race to be first in newly formed queues. In `hftlab`, `OrderBook.queue_ahead(oid)` gives you $n$ exactly. Lab 7 asks you to measure fill probability and markout as a function of $n$.

---

## Problem set 7

1. **Santa Fe dimensions.** With $\alpha$ [orders/(price·time)], $\mu$ [orders/time], $\delta$ [1/time], tick $dp$ [price] and order size $\sigma$ [shares], find dimensionless combinations and argue that the spread is of the form $\frac{\mu}{\alpha}\,f\!\left(\frac{\delta\sigma}{\mu}, \frac{\alpha\,dp}{\mu}\right)$.
2. **Busy period.** Verify $\hat f_1(s)$ for the queue with births $\lambda$ and deaths $\mu$ (no cancellations) by first-step analysis, and compute $\mathbb{E}\tau_1$ when $\mu>\lambda$.
3. **Harmonic measure.** Fill in the conformal-map argument for the $\arctan$ formula. Then compute $\mathbb{P}(\text{up})$ for $(x,y)=(30,10)$, $(10,10)$, $(5,40)$.
4. **Correlated queues.** If the two queues are Brownian with correlation $\rho$, show that a linear change of variables maps the problem to the independent case in a wedge of angle $\varphi=\arccos(-\rho)$. Write the resulting probability.
5. **Queue position.** Market sell orders of size 1 arrive at rate $\mu$ at your bid. Cancellations hit each order ahead of you at rate $\theta$. You have $n$ orders ahead. Ignoring price moves, compute the expected time to your fill. (Hint: a death process with rate $\mu+\theta m$ when $m$ orders are ahead.)
6. ★ **Value of queue position.** Combine Problem 5 with a competing exponential clock (rate $\nu$) for "the ask depletes and the price moves away". Compute the probability of being filled before the price moves away as a function of $n$, and discuss why a market maker might rationally pay for speed to be at small $n$.

## Lab 7

**Notebook:** [`notebooks/07_queue_model.ipynb`](../notebooks/07_queue_model.ipynb) runs this lab step by step, with plots and exercises (open it with `jupyter lab` or in VS Code).

1. Run `python scripts/lab_queue_model.py`. Then change `MarketParams` (in the script, pass `params=MarketParams(jump_rate=0, sigma=0.1)`) to make price moves less driven by the fundamental. Does the fit to $\frac2\pi\arctan(x/y)$ improve? Explain.
2. **Fill probability vs queue position.** Instrument `hftlab/sim.py` to record `self.book.queue_ahead(oid)` when each agent order arrives. Run `JoinBest` and plot (a) fill probability and (b) 10-second markout against the initial position. Interpret with §7.7.
3. **(Optional) Implement a queue-reactive simulator** for the two best queues with intensities that depend on the queue sizes, calibrated on `hftlab` output or real recorded data.

## Key takeaways

- Zero-intelligence models show how much is mechanical; CST turns the LOB into a solvable Markov chain.
- In large-tick markets, the state is (bid queue, ask queue). In the diffusion limit, P(up) = (2/π)·arctan(x/y).
- Queue-reactive models are the practical simulators for large-tick contracts.
- Your position in the queue determines both how often you are filled and how toxic those fills are.
- Model risk is real: the same statistic can be strongly or weakly predictive depending on the mechanism.
