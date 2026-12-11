"""Build (and execute) the course notebooks in notebooks/.

Run:  python scripts/build_notebooks.py            # build + execute all
      python scripts/build_notebooks.py --no-exec  # build only
      python scripts/build_notebooks.py 08         # only notebooks starting with 08

The notebooks are the main way to do the labs: each one recaps the theory,
runs the experiment step by step, plots it, and ends with exercises.
"""
from __future__ import annotations

import sys
from pathlib import Path

import nbformat
from nbformat.v4 import new_code_cell, new_markdown_cell, new_notebook

ROOT = Path(__file__).resolve().parents[1]
NB = ROOT / "notebooks"

SETUP = r'''# Setup: find the repository root so that `import hftlab` works from anywhere.
import sys, pathlib
ROOT = pathlib.Path.cwd().resolve()
while not (ROOT / "hftlab").exists() and ROOT != ROOT.parent:
    ROOT = ROOT.parent
sys.path.insert(0, str(ROOT))

import numpy as np
import matplotlib.pyplot as plt
from hftlab.plotstyle import use, BLUE, RED, GREY, INK, TINT
use()'''


def md(s: str):
    return new_markdown_cell(s.strip("\n"))


def code(s: str):
    return new_code_cell(s.strip("\n"))


NOTEBOOKS: dict[str, list] = {}

# --------------------------------------------------------------------- 00
NOTEBOOKS["00_getting_started"] = [
    md(r'''
# Lab 0: your first order book

**Modules 2 and 6.** Before any theory, play with the object everything in this course is about: a **limit order book** with **price-time priority**. You will

1. place limit orders and look at the book,
2. send a market order and watch it "walk the book",
3. see your place in the queue,
4. run a whole simulated trading session and plot it.

Prices are integers in **ticks**. For the WIN mini-index future one tick is 5 index points = R\$1.00 per contract.
'''),
    code(SETUP),
    md(r'''
## 1. Build a book by hand

`submit_limit(side, price, qty, owner, t)` returns `(oid, fills)`: the order id if (part of) the order rests in the book, and the list of trades it caused if it crossed the spread.
'''),
    code(r'''
from hftlab.lob import OrderBook, BUY, SELL

book = OrderBook()
for price, qty in [(100, 5), (99, 8), (98, 12)]:
    book.submit_limit(BUY, price, qty, owner="mm", t=0.0)
for price, qty in [(101, 4), (102, 9), (103, 15)]:
    book.submit_limit(SELL, price, qty, owner="mm", t=0.0)

print("best bid", book.best_bid, " best ask", book.best_ask, " mid", book.mid())
print("bids:", book.depth(BUY, 3))
print("asks:", book.depth(SELL, 3))
'''),
    code(r'''
def plot_book(book, title):
    bids, asks = book.depth(BUY, 5), book.depth(SELL, 5)
    fig, ax = plt.subplots(figsize=(6, 2.6))
    ax.barh([p for p, _ in bids], [-q for _, q in bids], color=BLUE, label="bids")
    ax.barh([p for p, _ in asks], [q for _, q in asks], color=RED, label="asks")
    ax.axvline(0, color=INK, lw=0.8)
    ax.set_xlabel("contracts (bids to the left)"); ax.set_ylabel("price (ticks)")
    ax.set_title(title); ax.legend(loc="lower right")
    plt.show()

plot_book(book, "Before the market order")
'''),
    md(r'''
## 2. A market order walks the book

A market **buy** of 10 contracts takes the 4 at 101, then 6 of the 9 at 102. Its **average price** is worse than the best ask: that difference is the order's **price impact** (Module 5).
'''),
    code(r'''
fills = book.submit_market(BUY, 10, owner="taker", t=1.0)
for f in fills:
    print(f"traded {f.qty} @ {f.price}  (maker order {f.maker_oid})")
avg = sum(f.price * f.qty for f in fills) / sum(f.qty for f in fills)
print(f"average price {avg:.2f} vs best ask before the order 101  ->  impact {avg - 101:.2f} ticks")
plot_book(book, "After the market order: the ask moved up")
'''),
    md(r'''
## 3. Your place in the queue

Several orders at the same price form a FIFO queue. A new order joins at the **back**, and only trades after everything ahead of it has traded or been cancelled.
'''),
    code(r'''
mine, _ = book.submit_limit(BUY, 100, 1, owner="me", t=2.0)
print("contracts ahead of my order:", book.queue_ahead(mine))
book.submit_market(SELL, 3, owner="taker", t=3.0)      # 3 contracts trade at 100
print("after a market sell of 3:   ", book.queue_ahead(mine))
'''),
    md(r'''
## 4. A whole simulated session

`hftlab.sim.Simulation` runs an event-driven market for 30 minutes: liquidity providers post and cancel orders around a **lead-market price** $V$ (think: the IND full contract, or S&P futures), noise traders send market orders, and fast "snipers" pick off stale quotes when $V$ jumps. With `strategy=None` there is no agent: we just watch the market.
'''),
    code(r'''
from hftlab.sim import Simulation

sim = Simulation(None, seed=4)
sim.run()
n = sim._ns
t, bid, ask, V = sim.sample_t[:n], sim.sample_bid[:n], sim.sample_ask[:n], sim.sample_V[:n]
m = (t >= 600) & (t <= 720)
fig, ax = plt.subplots()
ax.fill_between(t[m], bid[m], ask[m], step="post", color=TINT)
ax.step(t[m], ask[m], where="post", color=RED, lw=1, label="best ask")
ax.step(t[m], bid[m], where="post", color=BLUE, lw=1, label="best bid")
ax.plot(t[m], V[m], color=INK, lw=0.8, label="lead price V")
ax.ticklabel_format(axis="y", useOffset=False, style="plain")
ax.set_xlabel("seconds"); ax.set_ylabel("ticks"); ax.legend(ncol=3)
ax.set_title("Two minutes of the simulated market")
plt.show()
spread = ask - bid
print(f"spread = 1 tick in {np.mean(spread == 1):.0%} of snapshots; "
      f"average |V - mid| = {np.mean(np.abs(V - (bid + ask) / 2)):.2f} ticks")
'''),
    md(r'''
## Exercises

1. Send a market **sell** of 30 contracts into the book of §1. What is its average price? What happens to the part that cannot be filled?
2. Submit a limit buy at 102 when the best ask is 101. Explain the fills you get and where the remainder rests.
3. Change `seed` in §4 and look at several sessions. Roughly how long does the book lag $V$ after a jump? (Module 9 measures it properly.)
'''),
]

# --------------------------------------------------------------------- 04
NOTEBOOKS["04_glosten_milgrom"] = [
    md(r'''
# Lab 4: Glosten–Milgrom, adverse selection from scratch

**Module 4.** The asset is worth $V_H$ or $V_L$ (prior $\pi = P(V=V_H)$). Each period one trader arrives: with probability $\mu$ an **informed** trader (buys if $V=V_H$, sells otherwise), with probability $1-\mu$ a **noise** trader (buys or sells with probability ½). A competitive, risk-neutral market maker sets

$$\text{ask} = E[V \mid \text{buy}], \qquad \text{bid} = E[V \mid \text{sell}],$$

and updates $\pi$ by Bayes' rule after each trade. At $\pi = \tfrac12$ the spread is exactly $\mu (V_H - V_L)$.
'''),
    code(SETUP),
    code(r'''
import random

def quotes(pi, mu, vl=100.0, vh=101.0):
    """Zero-profit bid and ask given belief pi = P(V = V_H)."""
    pb_h, pb_l = mu + (1 - mu) / 2, (1 - mu) / 2     # P(buy | V)
    ps_h, ps_l = (1 - mu) / 2, mu + (1 - mu) / 2     # P(sell | V)
    pi_buy = pi * pb_h / (pi * pb_h + (1 - pi) * pb_l)    # Bayes after a buy
    pi_sell = pi * ps_h / (pi * ps_h + (1 - pi) * ps_l)   # Bayes after a sell
    return vl + (vh - vl) * pi_sell, vl + (vh - vl) * pi_buy

for mu in (0.05, 0.2, 0.5, 0.8):
    b, a = quotes(0.5, mu)
    print(f"mu = {mu:.2f}: bid {b:.3f}  ask {a:.3f}  spread {a - b:.3f}")
'''),
    md(r'''
## The spread narrows as the market maker learns

Every trade is informative, so the belief $\pi$ drifts towards the truth and the spread shrinks.
'''),
    code(r'''
def simulate(mu, n, rng, vl=100.0, vh=101.0):
    v_high = rng.random() < 0.5
    v = vh if v_high else vl
    pi, path, pnl_inf, pnl_noise = 0.5, [], 0.0, 0.0
    for i in range(n):
        bid, ask = quotes(pi, mu, vl, vh)
        path.append((i, bid, ask))
        informed = rng.random() < mu
        buy = v_high if informed else rng.random() < 0.5
        price = ask if buy else bid
        mm = (price - v) if buy else (v - price)      # market maker is the counterparty
        if informed: pnl_inf += mm
        else: pnl_noise += mm
        pi = ((ask if buy else bid) - vl) / (vh - vl)  # posterior = quote that traded
    return np.array(path), pnl_inf, pnl_noise, v

path, _, _, v = simulate(0.2, 40, random.Random(21))
fig, ax = plt.subplots()
ax.fill_between(path[:, 0], path[:, 1], path[:, 2], step="post", color=TINT)
ax.step(path[:, 0], path[:, 2], where="post", color=RED, label="ask")
ax.step(path[:, 0], path[:, 1], where="post", color=BLUE, label="bid")
ax.axhline(v, color=INK, ls="--", lw=1, label=f"true value {v:g}")
ax.set_xlabel("trade number"); ax.legend(); ax.set_title("Quotes converge to the true value (μ = 0.2)")
plt.show()
'''),
    md(r'''
## Zero profit: losses to the informed are paid by noise traders

Average the market maker's P&L over many markets. Theory says the total is zero (competition), and the split shows who pays whom.
'''),
    code(r'''
rng = random.Random(7)
N = 20_000
res = np.array([simulate(0.2, 30, rng)[1:3] for _ in range(N)])
print(f"vs informed {res[:, 0].mean():+.4f}   vs noise {res[:, 1].mean():+.4f}   "
      f"total {res.sum(axis=1).mean():+.4f} ± {res.sum(axis=1).std() / np.sqrt(N):.4f}")
'''),
    md(r'''
## Exercises

1. Plot the spread at $\pi=\tfrac12$ against $\mu$ and check the formula $\mu(V_H-V_L)$.
2. Make the market maker **slower to learn**: update $\pi$ only every other trade. Who profits now, and from whom?
3. Add a fixed cost $c$ per trade for the market maker (fees). Derive the new bid and ask and verify them by simulation.
'''),
]

# --------------------------------------------------------------------- 05
NOTEBOOKS["05_pnl_decomposition"] = [
    md(r'''
# Lab 5: where does a market maker's P&L come from?

**Modules 5, 8 and 14.** For fills $i$ (side $s_i=\pm1$, quantity $q_i$, price $p_i$, time $t_i$), with $m_t$ the mid and $T$ the end of the session, for any horizon $h$:

$$\text{P\&L} = \underbrace{\sum_i s_i q_i (m_{t_i}-p_i)}_{[1]\ \text{spread capture}} + \underbrace{\sum_i s_i q_i (m_{t_i+h}-m_{t_i})}_{[2]\ \text{adverse selection}} + \underbrace{\sum_i s_i q_i (m_T-m_{t_i+h})}_{[3]\ \text{inventory}}$$

[1] is what you charge, [2] how much the people you trade with know, [3] what your leftover position did.
'''),
    code(SETUP),
    code(r'''
from hftlab import GLFT, JoinBest, Simulation
from hftlab.calibrate import calibrate_from_sim

def decompose(sim, h=1.0):
    T, m_T = sim.p.session_seconds, sim.book.mid()
    out = {"capture": 0.0, "adverse": 0.0, "inventory": 0.0}
    for (t, side, price, qty, maker, m_t) in sim.fills_for_decomposition():
        m_h = sim._mid_at(min(t + h, T))
        out["capture"] += side * qty * (m_t - price)
        out["adverse"] += side * qty * (m_h - m_t)
        out["inventory"] += side * qty * (m_T - m_h)
    return out

c = calibrate_from_sim()
strategies = {"join best": lambda: JoinBest(),
              "GLFT, own mid": lambda: GLFT(0.05, c["sigma"], c["A"], c["k"], source="mid"),
              "GLFT, lead price": lambda: GLFT(0.05, c["sigma"], c["A"], c["k"], source="ref")}
'''),
    code(r'''
seeds = range(2000, 2006)
rows = {}
for name, make in strategies.items():
    acc = np.zeros(5)
    for s in seeds:
        sim = Simulation(make(), seed=s)
        r = sim.run()
        d = decompose(sim)
        acc += [d["capture"], d["adverse"], d["inventory"], -r.fees, r.net]
    rows[name] = acc / len(seeds)
    print(f"{name:17s} capture {rows[name][0]:+7.1f}  adverse {rows[name][1]:+7.1f}  "
          f"inventory {rows[name][2]:+7.1f}  fees {rows[name][3]:+7.1f}  net {rows[name][4]:+7.1f}")
'''),
    code(r'''
labels = ["[1] capture", "[2] adverse", "[3] inventory", "fees", "net"]
cols = [BLUE, RED, GREY, "#f2a1bd", INK]
x = np.arange(len(rows)); w = 0.16
fig, ax = plt.subplots()
for j, (lab, col) in enumerate(zip(labels, cols)):
    ax.bar(x + (j - 2) * w, [v[j] for v in rows.values()], w, color=col, label=lab)
ax.axhline(0, color=INK, lw=0.8); ax.set_xticks(x, list(rows))
ax.set_ylabel("R$ per session"); ax.legend(ncol=3, fontsize=8)
ax.set_title("P&L decomposition (h = 1 s)")
plt.show()
'''),
    md(r'''
**Reading it.** Joining the best bid and ask captures a lot of spread, and adverse selection takes all of it back: the people who trade against a passive quote at the touch know where the price is going. Using the lead-market price as fair value removes most of the adverse selection.

## Exercises

1. Change `h` to 0.1 s, 10 s and 60 s. How does the split between [2] and [3] move? Why does the total not change?
2. Add GLFT with $\gamma \in \{0.01, 0.2, 1, 5\}$ and plot net P&L, contracts traded and average |inventory| against $\gamma$.
3. Compute [2] per fill and plot its distribution. Are a few fills responsible for most of the adverse selection?
'''),
]

# --------------------------------------------------------------------- 07
NOTEBOOKS["07_queue_model"] = [
    md(r'''
# Lab 7: does queue imbalance predict the next price move?

**Module 7.** Cont & de Larrard (2013): if the best bid and ask queues (sizes $x$, $y$) behave like independent driftless diffusions, the probability that the **ask empties first** (price ticks up) is

$$P(\text{up}\mid x,y) = \frac{2}{\pi}\arctan\frac{x}{y}.$$

We test this on `hftlab` data: at each 0.1 s snapshot with a one-tick spread, record $x$, $y$ and the direction of the next mid change.
'''),
    code(SETUP),
    code(r'''
from hftlab.sim import Simulation

xs, ys, ups = [], [], []
for seed in range(4):
    sim = Simulation(None, seed=seed); sim.run(); n = sim._ns
    mid, bq, aq = sim.sample_mid[:n], sim.sample_bq[:n], sim.sample_aq[:n]
    spread = sim.sample_ask[:n] - sim.sample_bid[:n]
    nxt, j = np.full(n, -1), -1
    for i in range(n - 1, -1, -1):          # index of the next mid change
        if i + 1 < n and mid[i + 1] != mid[i]:
            j = i + 1
        nxt[i] = j
    ok = (nxt >= 0) & (spread == 1) & (bq > 0) & (aq > 0)
    xs += list(bq[ok]); ys += list(aq[ok]); ups += list(mid[nxt[ok]] > mid[ok])
x, y, up = map(np.array, (xs, ys, ups))
print(len(up), "snapshots")
'''),
    code(r'''
imb = x / (x + y)
edges = np.linspace(0, 1, 11)
cx, obs = [], []
for lo, hi in zip(edges[:-1], edges[1:]):
    m = (imb >= lo) & (imb < hi)
    if m.sum() >= 50:
        cx.append((lo + hi) / 2); obs.append(up[m].mean())
g = np.linspace(0.01, 0.99, 200)
fig, ax = plt.subplots()
ax.plot(g, 2 / np.pi * np.arctan(g / (1 - g)), color=GREY, label="(2/π) arctan(x/y)")
ax.plot(cx, obs, "o-", color=BLUE, label="observed")
ax.set_xlabel("x / (x + y)"); ax.set_ylabel("P(next move up)"); ax.set_ylim(0, 1); ax.legend()
ax.set_title("Queue imbalance vs the next mid move")
plt.show()
'''),
    md(r'''
The sign and the ordering are right; the curve is much flatter than the formula. In `hftlab` the queues are not independent driftless diffusions: the lead price drags both, and snipers wipe out a stale queue in one shot.

## Exercises

1. Re-run with `params=MarketParams(jump_rate=0, sigma=0.1)` (import from `hftlab.sim`). Does the fit improve? Why?
2. Fit a logistic regression of `up` on imbalance and compare its log-likelihood with the arctan formula.
3. Repeat on your real WIN data from `scripts/mt5_recorder.py` (Module 6).
'''),
]

# --------------------------------------------------------------------- 08
NOTEBOOKS["08_market_making"] = [
    md(r'''
# Lab 8: optimal market making (Avellaneda–Stoikov / GLFT)

**Module 8.** The plan:

1. **calibrate** the model: volatility $\sigma$ and the fill intensity $\lambda(\delta) = A e^{-k\delta}$;
2. look at the **GLFT quotes**: half-spread $c_1 + \tfrac12\sigma c_2$ and inventory skew $\sigma c_2\, q$, with
$c_1 = \frac1\gamma\ln(1+\frac\gamma k)$, $c_2 = \sqrt{\frac{\gamma}{2Ak}\left(1+\frac\gamma k\right)^{1+k/\gamma}}$;
3. **run** the strategy with two choices of fair value and compare.
'''),
    code(SETUP),
    code(r'''
from hftlab import GLFT, JoinBest, Simulation
from hftlab.calibrate import calibrate_from_sim

c = calibrate_from_sim()
print(f"sigma = {c['sigma']:.3f} ticks/sqrt(s),  A = {c['A']:.3f}/s,  k = {c['k']:.3f}/tick")
d, lam = np.array(c["deltas"]), np.array(c["lambdas"])
g = np.linspace(0.4, 4.1, 100)
fig, ax = plt.subplots()
ax.semilogy(d, lam, "o", color=BLUE, label="measured")
ax.semilogy(g, c["A"] * np.exp(-c["k"] * g), color=RED, label="fit A·exp(-kδ)")
ax.set_xlabel("δ (ticks from mid)"); ax.set_ylabel("fills per second"); ax.legend()
ax.set_title("Fill intensity calibration")
plt.show()
'''),
    code(r'''
q = np.arange(-5, 6)
fig, ax = plt.subplots()
for gamma, ls in ((0.05, "-"), (0.5, "--")):
    s = GLFT(gamma, c["sigma"], c["A"], c["k"])
    skew, half = s.sigma * s.c2, s.c1 + 0.5 * s.sigma * s.c2
    ax.plot(q, half - skew * q, ls, color=RED, label=f"ask offset, γ={gamma}")
    ax.plot(q, -half - skew * q, ls, color=BLUE, label=f"bid offset, γ={gamma}")
    print(f"gamma={gamma}: c1={s.c1:.3f}  c2={s.c2:.3f}  half-spread={half:.2f}  skew/contract={skew:.2f} ticks")
ax.axhline(0, color=INK, lw=0.8); ax.set_xlabel("inventory q"); ax.set_ylabel("ticks from fair value")
ax.legend(ncol=2, fontsize=8); ax.set_title("GLFT quotes vs inventory")
plt.show()
'''),
    md(r'''
## Run it

`source="mid"` uses the book's own mid as fair value; `source="ref"` uses the lead-market price $V$, an **informational edge** (Module 9). Each session is 30 simulated minutes with 0.5 ms one-way latency and R\$0.25/contract/side in fees.
'''),
    code(r'''
seeds = range(1000, 1008)
res = {}
for name, make in {"join best": lambda: JoinBest(),
                   "GLFT fair=mid": lambda: GLFT(0.05, c["sigma"], c["A"], c["k"], source="mid"),
                   "GLFT fair=ref": lambda: GLFT(0.05, c["sigma"], c["A"], c["k"], source="ref")}.items():
    rs = [Simulation(make(), seed=s).run() for s in seeds]
    net = np.array([r.net for r in rs])
    res[name] = net
    print(f"{name:14s} net {net.mean():+7.1f} ± {net.std(ddof=1) / np.sqrt(len(net)):5.1f} R$/session   "
          f"contracts {np.mean([r.contracts for r in rs]):5.0f}   1 s markout {np.mean([r.markout_1s for r in rs]):+.2f} ticks")
'''),
    code(r'''
sim = Simulation(GLFT(0.05, c["sigma"], c["A"], c["k"], source="ref"), seed=1000)
r = sim.run(); n = sim._ns
fig, (a, b) = plt.subplots(2, 1, figsize=(7.2, 4), sharex=True)
a.plot(sim.sample_t[:n], sim.sample_mid[:n], color=INK, lw=0.7)
a.ticklabel_format(axis="y", useOffset=False, style="plain"); a.set_ylabel("mid")
b.step(sim.sample_t[:n], sim.sample_inv[:n], where="post", color=BLUE)
b.set_ylabel("inventory"); b.set_xlabel("seconds")
a.set_title(f"One session of GLFT [ref]: net R${r.net:+.0f}, {r.contracts} contracts")
plt.show()
'''),
    md(r'''
## Exercises

1. Sweep $\gamma$ from 0.01 to 5 for `source="ref"`: plot net P&L, contracts and max |inventory|.
2. Implement Avellaneda–Stoikov with a finite horizon (`hftlab.AvellanedaStoikov`) and compare its quotes near the end of the session with GLFT's.
3. Add `extra_half_spread=0.5` to GLFT [mid]. Does widening the quotes fix adverse selection? Explain with markouts.
'''),
]

# --------------------------------------------------------------------- 09
NOTEBOOKS["09_signals"] = [
    md(r'''
# Lab 9: order-book signals

**Module 9.** Three signals, measured on 0.1 s snapshots of the simulated market:

1. **Queue imbalance** $I = \frac{Q_b - Q_a}{Q_b + Q_a}$ against the next 1 s mid change;
2. **Order flow imbalance** (OFI, Cont–Kukanov–Stoikov 2014) over 1 s against the same-second mid change, where theory predicts $\Delta \text{mid} \approx \text{OFI}/(c \cdot \text{depth})$;
3. **Lead–lag**: does the lead-market price $V$ predict the book's mid?
'''),
    code(SETUP),
    code(r'''
from hftlab.sim import MarketParams, Simulation
from hftlab.signals import ofi_increment

cols = {k: [] for k in ("mid", "V", "bid", "ask", "bq", "aq")}
for s in range(3):
    sim = Simulation(None, params=MarketParams(session_seconds=1800.0), seed=s); sim.run(); n = sim._ns
    for k, arr in (("mid", sim.sample_mid), ("V", sim.sample_V), ("bid", sim.sample_bid),
                   ("ask", sim.sample_ask), ("bq", sim.sample_bq), ("aq", sim.sample_aq)):
        cols[k].append(arr[:n])
step = 10    # 10 x 0.1 s = 1 s
'''),
    code(r'''
I_all, dm_all = [], []
for mid, bq, aq in zip(cols["mid"], cols["bq"], cols["aq"]):
    I = (bq - aq) / np.maximum(bq + aq, 1)
    I_all.append(I[:-step]); dm_all.append(mid[step:] - mid[:-step])
I, dm = np.concatenate(I_all), np.concatenate(dm_all)
qs = np.quantile(I, np.linspace(0, 1, 6))
means = [dm[(I >= lo) & (I <= hi)].mean() for lo, hi in zip(qs[:-1], qs[1:])]
fig, ax = plt.subplots(figsize=(6, 2.8))
ax.bar(range(1, 6), means, color=[RED if v < 0 else BLUE for v in means])
ax.axhline(0, color=INK, lw=0.8); ax.set_xlabel("imbalance quintile (1 = ask-heavy)")
ax.set_ylabel("next 1 s move (ticks)"); ax.set_title(f"Imbalance → next move, corr = {np.corrcoef(I, dm)[0, 1]:+.3f}")
plt.show()
'''),
    code(r'''
X, Y, D = [], [], []
for mid, b, a, bq, aq in zip(cols["mid"], cols["bid"], cols["ask"], cols["bq"], cols["aq"]):
    e = np.zeros(len(mid))
    for i in range(1, len(mid)):
        e[i] = ofi_increment((b[i-1], bq[i-1], a[i-1], aq[i-1]), (b[i], bq[i], a[i], aq[i]))
    for j in range(0, len(mid) - step, step):
        X.append(e[j+1:j+step+1].sum()); Y.append(mid[j+step] - mid[j]); D.append(0.5 * (bq[j] + aq[j]))
X, Y = np.array(X), np.array(Y)
slope, icpt = np.polyfit(X, Y, 1)
print(f"dMid = {icpt:+.3f} + {slope:.4f}·OFI,  R² = {np.corrcoef(X, Y)[0, 1]**2:.2f};  "
      f"1/(2·depth) = {1 / (2 * np.mean(D)):.4f}")
fig, ax = plt.subplots(figsize=(6, 3))
ax.hexbin(X, Y, gridsize=30, cmap="Blues", mincnt=1, bins="log")
g = np.linspace(np.percentile(X, 1), np.percentile(X, 99), 10)
ax.plot(g, icpt + slope * g, color=RED); ax.set_ylim(-4, 4)
ax.set_xlabel("OFI over 1 s (contracts)"); ax.set_ylabel("mid change (ticks)"); ax.set_title("OFI vs price change")
plt.show()
'''),
    code(r'''
xs, ys = [], []
for mid, V in zip(cols["mid"], cols["V"]):
    xs.append(V[step:-step] - V[:-2*step]); ys.append(mid[2*step:] - mid[step:-step])
xs, ys = np.concatenate(xs), np.concatenate(ys)
print(f"corr(past 1 s move of V, next 1 s move of mid) = {np.corrcoef(xs, ys)[0, 1]:+.3f}")
'''),
    md(r'''
## Exercises

1. Compute the lead–lag correlation at horizons 0.1 s, 0.5 s, 2 s, 5 s. How fast does the information in $V$ decay?
2. Add multi-level OFI (levels 1–3; record deeper snapshots in `sim._sample`) and compare $R^2$.
3. Build a combined predictor (imbalance + OFI + lead–lag) with a linear regression, fitted on sessions 0–1 and tested on session 2. Report out-of-sample $R^2$.
'''),
]

# --------------------------------------------------------------------- 10
NOTEBOOKS["10_latency"] = [
    md(r'''
# Lab 10: how much is a millisecond worth?

**Modules 10 and 13.** The same market maker (GLFT, $\gamma=0.05$, fair value = lead price $V$) is run at different one-way latencies. Snipers react 0.8 ms + Exp(mean 1.5 ms) after $V$ moves. When you are slower than them, your stale quotes get picked off.
'''),
    code(SETUP),
    code(r'''
from hftlab import GLFT, AgentConfig, Simulation
from hftlab.calibrate import calibrate_from_sim
from hftlab.experiment import with_latency

c = calibrate_from_sim()
seeds = range(1000, 1006)
lats = [0.05, 0.5, 1.0, 2.5, 5.0, 20.0]
mean, se = [], []
for ms in lats:
    ag = with_latency(AgentConfig(), ms / 1000)
    net = np.array([Simulation(GLFT(0.05, c["sigma"], c["A"], c["k"], source="ref"), agent=ag, seed=s).run().net
                    for s in seeds])
    mean.append(net.mean()); se.append(net.std(ddof=1) / np.sqrt(len(net)))
    print(f"{ms:5.2f} ms: {net.mean():+6.1f} ± {se[-1]:4.1f} R$/session")
'''),
    code(r'''
fig, ax = plt.subplots()
ax.axhline(0, color=INK, lw=0.8)
ax.errorbar(lats, mean, yerr=se, fmt="o-", color=BLUE, ecolor=GREY, capsize=3)
ax.set_xscale("log"); ax.set_xticks(lats, [f"{x:g}" for x in lats])
ax.set_xlabel("one-way latency (ms)"); ax.set_ylabel("net R$ per session")
ax.set_title("The edge disappears once you are slower than the snipers")
plt.show()
'''),
    md(r'''
## Exercises

1. Make the snipers faster: `MarketParams(sniper_base_latency=0.0002, sniper_jitter=0.0003)` (pass `params=` to `Simulation`). Where is the break-even latency now?
2. At 20 ms, find a widening (`extra_half_spread`) that restores a positive P&L, if any. What does that do to volume?
3. Problem 13.4: turn the 0.5 ms vs 20 ms difference into an annual figure and compare it with colocation costs. List why the scaling is wrong.
'''),
]

# --------------------------------------------------------------------- 11
NOTEBOOKS["11_execution"] = [
    md(r'''
# Lab 11: optimal execution (Almgren–Chriss)

**Module 11.** Sell $X$ contracts over $[0,T]$. Temporary impact $\eta v$ per contract at trading rate $v$, permanent impact $\gamma$, price volatility $\sigma$. Minimizing $E[\text{cost}] + \lambda \operatorname{Var}[\text{cost}]$ gives

$$x(t) = X\frac{\sinh(\kappa(T-t))}{\sinh(\kappa T)}, \qquad \kappa \approx \sqrt{\lambda\sigma^2/\eta}.$$

$\lambda \to 0$ is TWAP (a straight line); large $\lambda$ sells fast.
'''),
    code(SETUP),
    code(r'''
import math

def trajectory(X, T, N, sigma, eta, lam):
    t = np.linspace(0, T, N + 1)
    if lam <= 0:
        return t, X * (1 - t / T)
    kappa = math.sqrt(lam * sigma**2 / eta)
    return t, X * np.sinh(kappa * (T - t)) / math.sinh(kappa * T)

def cost_stats(x, T, sigma, eta, gamma):
    tau = T / (len(x) - 1); n = -np.diff(x); v = n / tau
    return 0.5 * gamma * x[0]**2 + eta * np.sum(v * n), sigma**2 * tau * np.sum(x[1:]**2)

X, T, N, sigma, eta, gamma = 200.0, 30.0, 30, 20.0, 0.05, 0.002   # toy WIN numbers
fig, (a, b) = plt.subplots(1, 2, figsize=(7.2, 3))
for lam in (0, 1e-5, 1e-4, 1e-3):
    t, x = trajectory(X, T, N, sigma, eta, lam)
    a.plot(t, x, label="TWAP" if lam == 0 else f"λ={lam:.0e}")
a.set_xlabel("minutes"); a.set_ylabel("left to sell"); a.legend(fontsize=8)
lg = np.logspace(-7, -2.5, 40)
pts = np.array([cost_stats(trajectory(X, T, N, sigma, eta, l)[1], T, sigma, eta, gamma) for l in lg])
b.plot(np.sqrt(pts[:, 1]), pts[:, 0], color=BLUE); b.set_xlabel("s.d. of cost"); b.set_ylabel("expected cost")
b.set_title("Efficient frontier"); fig.tight_layout(); plt.show()
'''),
    md(r'''
## Exercises

1. Mark TWAP and the $\lambda = 10^{-4}$ point on the frontier. How much expected cost do you pay to halve the risk?
2. Simulate the cost of each schedule with random price paths and check the formulas for mean and variance.
3. Replace linear temporary impact with the square-root law (Module 5). How does the optimal schedule change? (Solve numerically.)
'''),
]

# --------------------------------------------------------------------- 12
NOTEBOOKS["12_backtest_bias"] = [
    md(r'''
# Lab 12: how a naive backtest lies

**Module 12.** The same strategy (join the best bid and ask, 1 contract, inventory limit ±5) on the same simulated markets, evaluated two ways:

* **naive replay**: replay the market's recorded trades and assume you are filled whenever a market order trades at your price ("touch = fill"), with no latency;
* **realistic**: your orders sit at the back of the FIFO queue inside the simulator, with 0.5 ms latency.
'''),
    code(SETUP),
    code(r'''
from hftlab import BUY, SELL, AgentConfig, JoinBest, Simulation

def naive_touch_fill(seed, max_pos=5, fee=0.25):
    sim = Simulation(None, seed=seed, record_trades=True); sim.run()
    inv, cash, contracts = 0, 0.0, 0
    for (t, side, price, qty, mid_before) in sim.trades:
        if mid_before is None or t > sim.p.session_seconds - 30:
            continue
        if side == SELL and inv < max_pos:       # a market sell hits our bid
            inv += 1; cash -= mid_before - 0.5; contracts += 1
        elif side == BUY and inv > -max_pos:     # a market buy lifts our ask
            inv -= 1; cash += mid_before + 0.5; contracts += 1
    gross = cash + inv * sim.book.mid() - abs(inv) * 0.5
    return gross - fee * (contracts + abs(inv))

seeds = range(3000, 3008)
naive = np.array([naive_touch_fill(s) for s in seeds])
true = np.array([Simulation(JoinBest(), agent=AgentConfig(), seed=s).run().net for s in seeds])
for name, v in (("naive", naive), ("realistic", true)):
    print(f"{name:10s} {v.mean():+7.1f} ± {v.std(ddof=1) / np.sqrt(len(v)):4.1f} R$/session")
'''),
    code(r'''
fig, ax = plt.subplots(figsize=(6, 2.4))
ax.barh([1, 0], [naive.mean(), true.mean()], color=[BLUE, RED])
ax.set_yticks([1, 0], ["naive replay", "realistic queue"]); ax.axvline(0, color=INK, lw=0.8)
ax.set_xlabel("net R$ per session"); ax.set_title("Same market, same strategy, opposite conclusion")
plt.show()
'''),
    md(r'''
## Exercises

1. Improve the naive replay step by step: (a) queue position (join behind the displayed size; only trades reduce it); (b) 1 ms latency; (c) cancellations ahead of you count with probability ½. After each step, how close are you to the realistic result?
2. Why is the naive backtest filled mostly on *benign* trades? Relate your answer to adverse selection in Module 4.
'''),
]

# --------------------------------------------------------------------- 13
NOTEBOOKS["13_python_vs_cpp"] = [
    md(r'''
# Lab 13: Python or C++?

**Module 13.** The same order book exists in Python (`hftlab/lob.py`) and in C++ (`cpp/orderbook.hpp`). We feed both the same stream of operations (50% limit orders, 35% cancels of recent orders, 15% market orders), check that they agree, and time them.

* Python is the right tool for **research**: this notebook, statistics, plots, backtests.
* C++ (or Rust, or FPGAs) is used for the **hot path** of a colocated system, where every microsecond counts.
'''),
    code(SETUP),
    code(r'''
import json, shutil, subprocess, time
sys.path.insert(0, str(ROOT / "scripts"))
from bench_python_lob import make_stream, run_python

ops = make_stream(100_000)
py = run_python(ops)
print(f"Python: {py['ns_per_op']:,.0f} ns per operation, {py['fills']:,} fills")
'''),
    code(r'''
exe = ROOT / "cpp" / "bench"
if shutil.which("g++"):
    subprocess.run(["g++", "-O2", "-std=c++17", "-o", str(exe), str(ROOT / "cpp" / "bench.cpp")], check=True)
    cpp = json.loads(subprocess.run([str(exe), str(len(ops))], capture_output=True, text=True, check=True).stdout)
    same = all(py[k] == cpp[k] for k in ("fills", "filled_qty", "notional", "bid_qty", "ask_qty"))
    print(f"C++:    {cpp['ns_per_op']:,.1f} ns per operation (p50 {cpp['p50_ns']:.0f} ns, p99 {cpp['p99_ns']:.0f} ns)")
    print(f"identical results: {same};  speed-up: {py['ns_per_op'] / cpp['ns_per_op']:.0f}x")
else:
    print("g++ not found: install a C++ compiler to run this part (on Windows: MSYS2 or Visual Studio).")
'''),
    md(r'''
**Does it matter for you?** From home or a VPS your round trip to B3 is 2–100 ms. A 1 µs Python book update is a negligible part of that, so Python is the right choice for this course and for the capstone's Track A. C++ starts to matter once you are colocated and your total budget is tens of microseconds.

## Exercises

1. Profile `run_python` with `cProfile`. Which method dominates? Why is `cancel` O(queue length) in the Python book?
2. Rewrite the Python cancel to O(1) (hint: lazy deletion or a dict of linked-list nodes) and re-time it.
3. In C++, replace `std::vector<Fill>` with a fixed-size array and measure the effect on the 99.9th percentile.
'''),
]

# --------------------------------------------------------------------- 15
NOTEBOOKS["15_costs_and_taxes"] = [
    md(r'''
# Lab 15: Brazilian costs and day-trade taxes

**Module 15.** What fees and the monthly day-trade tax (20%, 1% IRRF withheld at source, losses carried forward, DARF code 6015) do to a strategy. Fees and tax rules change: check the current B3 price list and Receita Federal rules before relying on any number here.
'''),
    code(SETUP),
    code(r'''
from hftlab.brazil import WIN, WDO, FeeModel, cost_summary, monthly_day_trade_tax

fees = FeeModel(b3_per_side=0.25)
for contract in (WIN, WDO):
    print("\n".join(cost_summary(contract, fees).notes), "\n")
'''),
    md(r'''
## One month of taxes, by hand

Daily results are summed over the month; a positive month pays 20% minus the IRRF already withheld; a negative month carries the loss forward.
'''),
    code(r'''
days = [120, -80, 300, -50, 90] + [40] * 16      # R$ per day, 21 trading days
mt = monthly_day_trade_tax(days, loss_carry_in=0, irrf_carry_in=0, darf_carry_in=0)
print(mt)
'''),
    code(r'''
def year(mean_day, sd_day, contracts_day, rng):
    loss = irrf = darf_c = 0.0
    net = tax = 0.0
    for _ in range(12):
        d = rng.normal(mean_day, sd_day, 21) - fees.cost(contracts_day)
        mt = monthly_day_trade_tax(list(d), loss, irrf, darf_c)
        loss, irrf, darf_c = mt.loss_carry_out, mt.irrf_carry_out, mt.darf_carry_out
        net += d.sum(); tax += mt.darf + mt.irrf_withheld
    return net, tax - irrf

rng = np.random.default_rng(1)
res = np.array([year(150, 1500, 400, rng) for _ in range(500)])
nets, taxes = res[:, 0], res[:, 1]
after = nets - taxes
fig, ax = plt.subplots()
bins = np.linspace(np.percentile(after, 0.5), np.percentile(after, 99.5), 40)
ax.hist(after[nets >= 0], bins=bins, color=BLUE, alpha=0.85, label="profitable years")
ax.hist(after[nets < 0], bins=bins, color=RED, alpha=0.85, label="losing years (tax still paid)")
ax.axvline(0, color=INK, lw=0.8); ax.legend(fontsize=8)
ax.set_xlabel("annual result after fees and tax (R$)")
ax.set_title("R$150/day edge, R$1,500/day s.d., 400 contracts/day")
plt.show()
print(f"P(losing year) = {np.mean(nets < 0):.0%};  average tax paid in losing years: R$ {taxes[nets < 0].mean():,.0f}")
'''),
    md(r'''
## Exercises

1. Find the smallest daily gross edge that makes the after-tax result positive with 90% probability over a year (sd R\$300/day, 400 contracts/day).
2. Compare a strategy with the same annual mean but monthly results that are twice as volatile. How much more tax does it pay, on average?
3. Update `FeeModel` with today's real B3 fee for your volume band (cite the price-list version in a comment) and re-run.
'''),
]


def build(only: str = "", execute: bool = True) -> None:
    NB.mkdir(exist_ok=True)
    for name, cells in NOTEBOOKS.items():
        if not name.startswith(only):
            continue
        nb = new_notebook(cells=cells, metadata={
            "kernelspec": {"name": "python3", "display_name": "Python 3", "language": "python"},
            "language_info": {"name": "python"}})
        path = NB / f"{name}.ipynb"
        if execute:
            from nbclient import NotebookClient
            NotebookClient(nb, timeout=900, kernel_name="python3",
                           resources={"metadata": {"path": str(NB)}}).execute()
        nbformat.write(nb, path)
        print("wrote", path.relative_to(ROOT))


if __name__ == "__main__":
    args = [a for a in sys.argv[1:] if not a.startswith("--")]
    build(args[0] if args else "", execute="--no-exec" not in sys.argv)
