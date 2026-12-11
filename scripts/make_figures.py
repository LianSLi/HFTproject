"""Generate every figure used in the course (course/figures/*.svg).

Run:  python scripts/make_figures.py            (about 2-3 minutes)
      python scripts/make_figures.py fig08      (only figures whose name starts so)

Figures that come from simulations are seeded, so they are reproducible.
Numbers quoted from results/experiments.md are read from that file.
"""
from __future__ import annotations

import json
import math
import random
import re
import sys
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402
from matplotlib.patches import FancyArrowPatch, FancyBboxPatch, Rectangle  # noqa: E402

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "scripts"))
OUT = ROOT / "course" / "figures"

INK, BLUE, RED, GREY, LIGHT, TINT = "#14110f", "#1d2bd8", "#d81e5b", "#8a8f98", "#e6e8f0", "#eef0fb"
plt.rcParams.update({
    "font.family": ["Inter", "DejaVu Sans"], "font.size": 10, "axes.titlesize": 11,
    "axes.titleweight": "semibold", "axes.titlelocation": "left", "axes.titlepad": 10,
    "axes.spines.top": False, "axes.spines.right": False, "axes.edgecolor": GREY,
    "axes.labelcolor": INK, "xtick.color": INK, "ytick.color": INK, "text.color": INK,
    "axes.grid": True, "grid.color": LIGHT, "grid.linewidth": 0.8, "axes.axisbelow": True,
    "legend.frameon": False, "svg.fonttype": "path", "figure.facecolor": "white",
    "axes.prop_cycle": matplotlib.cycler(color=[BLUE, RED, GREY, INK]),
})
W = 7.2  # inches


def save(fig, name: str) -> None:
    OUT.mkdir(parents=True, exist_ok=True)
    fig.savefig(OUT / f"{name}.svg", bbox_inches="tight", pad_inches=0.08)
    plt.close(fig)
    print("  wrote", name)


def experiments_table(section: str) -> list[list[str]]:
    txt = (ROOT / "results" / "experiments.md").read_text().replace("R\\$", "R$")
    sec = txt.split(f"## {section}")[1].split("\n## ")[0]
    rows = [r.strip().strip("|").split("|") for r in sec.splitlines() if r.startswith("| ")]
    return [[c.strip() for c in r] for r in rows[1:]]   # drop header


def net(cell: str) -> tuple[float, float]:
    m = re.match(r"(-?[\d.]+) ± ([\d.]+)", cell)
    return float(m.group(1)), float(m.group(2))


# ------------------------------------------------------------------ module 1
def fig01_outcomes():
    labels = ["Lost money", "Earned more than the\nminimum wage", "Earned more than a bank\nteller's starting salary"]
    vals = [97, 1.1, 0.5]
    fig, ax = plt.subplots(figsize=(W, 2.3))
    ax.barh(labels[::-1], vals[::-1], color=[BLUE, BLUE, RED], height=0.55)
    for i, v in enumerate(vals[::-1]):
        ax.text(v + 1, i, f"{v:g}%", va="center", fontweight="semibold")
    ax.set_xlim(0, 108)
    ax.grid(axis="y", visible=False)
    ax.set_xlabel("% of individuals who day-traded mini-index futures on 300+ days (Chague, De-Losso & Giovannetti, 2019)")
    ax.set_title("Persistent day traders in Brazil: almost all lost money")
    save(fig, "fig01_outcomes")


# ------------------------------------------------------------------ module 2
def fig02_order_book():
    from hftlab.lob import BUY, SELL
    from hftlab.sim import Simulation
    sim = Simulation(None, seed=11)
    sim.run()
    bids, asks = sim.book.depth(BUY, 8), sim.book.depth(SELL, 8)
    fig, ax = plt.subplots(figsize=(W, 3.8))
    ax.barh([p for p, _ in bids], [-q for _, q in bids], color=BLUE, height=0.8, label="bids (buy limit orders)")
    ax.barh([p for p, _ in asks], [q for _, q in asks], color=RED, height=0.8, label="asks (sell limit orders)")
    bb, ba = bids[0][0], asks[0][0]
    ax.axhline((bb + ba) / 2, color=INK, lw=1, ls=(0, (3, 3)))
    m = max(q for _, q in bids + asks)
    ax.text(-m * 1.05, (bb + ba) / 2 + 0.12, f"mid = {(bb + ba) / 2:,.1f}", ha="left", va="bottom", fontsize=9)
    ax.text(asks[0][1] + m * 0.03, ba, f"best ask {ba:,}", va="center", fontsize=9, color=RED)
    ax.text(-bids[0][1] - m * 0.03, bb, f"best bid {bb:,}", va="center", ha="right", fontsize=9, color=BLUE)
    ax.set_xlim(-m * 1.35, m * 1.45)
    ax.set_xlabel("contracts resting at each price (bids drawn to the left)")
    ax.set_ylabel("price (ticks)")
    ax.xaxis.set_major_formatter(matplotlib.ticker.FuncFormatter(lambda x, _: f"{abs(x):.0f}"))
    ax.grid(axis="y", visible=False)
    ax.legend(loc="lower right", fontsize=9)
    ax.set_title(f"A limit order book: spread = {ba - bb} tick, liquidity stacked on both sides")
    save(fig, "fig02_order_book")


# ------------------------------------------------------------------ module 3
def fig03_hawkes():
    rng = np.random.default_rng(3)
    T, mu, alpha, beta = 60.0, 0.5, 0.8, 1.2       # branching ratio alpha/beta = 2/3
    # Ogata thinning
    t, ev = 0.0, []
    while t < T:
        lam_bar = mu + sum(alpha * math.exp(-beta * (t - s)) for s in ev) + alpha
        t += rng.exponential(1 / lam_bar)
        lam_t = mu + sum(alpha * math.exp(-beta * (t - s)) for s in ev)
        if t < T and rng.random() < lam_t / lam_bar:
            ev.append(t)
    rate = mu / (1 - alpha / beta)
    pois = np.cumsum(rng.exponential(1 / rate, 200))
    pois = pois[pois < T]
    grid = np.linspace(0, T, 3000)
    lam = mu + np.array([sum(alpha * math.exp(-beta * (g - s)) for s in ev if s < g) for g in grid])
    fig, axes = plt.subplots(2, 1, figsize=(W, 3.6), sharex=True, gridspec_kw={"height_ratios": [1, 2.2]})
    axes[0].eventplot([pois], colors=GREY, lineoffsets=0, linelengths=0.8)
    axes[0].set_yticks([]); axes[0].grid(False)
    axes[0].set_title(f"Same average rate ({rate:.1f} events/s): Poisson (top) vs self-exciting Hawkes (bottom)")
    axes[1].plot(grid, lam, color=BLUE, lw=1.2)
    axes[1].eventplot([ev], colors=RED, lineoffsets=-0.35, linelengths=0.5)
    axes[1].axhline(mu, color=GREY, lw=0.8, ls=":")
    axes[1].text(-0.5, mu + 0.08, "baseline μ", ha="left", fontsize=8, color=GREY)
    axes[1].set_ylim(-0.7, lam.max() + 0.3)
    axes[1].set_ylabel("intensity λ(t)")
    axes[1].set_xlabel("time (s); ticks below the curve are events. Each event raises λ, so events cluster")
    save(fig, "fig03_hawkes")


# ------------------------------------------------------------------ module 4
def fig04_glosten_milgrom():
    from lab_glosten_milgrom import quotes, simulate
    fig, (a, b) = plt.subplots(1, 2, figsize=(W, 3.0))
    mus = np.linspace(0, 0.95, 60)
    a.plot(mus, [quotes(0.5, m, 100, 101)[1] - quotes(0.5, m, 100, 101)[0] for m in mus], color=BLUE, lw=2)
    a.set_xlabel("share of informed traders μ")
    a.set_ylabel("bid-ask spread (V_H - V_L = 1)")
    a.set_title("Spread = μ (V_H - V_L) at π = ½")
    path, _, _, v = simulate(0.2, 40, random.Random(21))
    i = [p[0] for p in path]
    b.fill_between(i, [p[1] for p in path], [p[2] for p in path], color=TINT, step="post")
    b.step(i, [p[2] for p in path], where="post", color=RED, lw=1.4, label="ask")
    b.step(i, [p[1] for p in path], where="post", color=BLUE, lw=1.4, label="bid")
    b.axhline(v, color=INK, lw=1, ls=(0, (3, 3)))
    b.text(39, v + (0.03 if v > 100.5 else -0.08), f"true value {v:g}", ha="right", fontsize=8)
    b.set_xlabel("trade number (μ = 0.2)")
    b.set_title("Quotes learn the value; spread narrows")
    b.legend(loc="center right", fontsize=8)
    fig.tight_layout(w_pad=2.5)
    save(fig, "fig04_glosten_milgrom")


# ------------------------------------------------------------------ module 5
def fig05_pnl_decomposition():
    from lab_pnl_decomposition import decompose
    from hftlab import GLFT, JoinBest, Simulation
    from hftlab.calibrate import calibrate_from_sim
    c = calibrate_from_sim()
    strats = [("join the best\nbid and ask", lambda: JoinBest()),
              ("GLFT, fair value\n= own mid", lambda: GLFT(0.05, c["sigma"], c["A"], c["k"], source="mid")),
              ("GLFT, fair value\n= lead market", lambda: GLFT(0.05, c["sigma"], c["A"], c["k"], source="ref"))]
    comp = {k: [] for k in ("capture", "adverse", "inventory", "fees", "net")}
    for _, mk in strats:
        acc = {k: 0.0 for k in comp}
        for seed in range(2000, 2008):
            sim = Simulation(mk(), seed=seed)
            r = sim.run()
            d = decompose(sim)
            acc["capture"] += d["capture"]; acc["adverse"] += d["adverse"]
            acc["inventory"] += d["inventory"]; acc["fees"] -= r.fees
            acc["net"] += d["total"] - r.fees
        for k in comp:
            comp[k].append(acc[k] / 8)
    fig, ax = plt.subplots(figsize=(W, 3.4))
    x = np.arange(3)
    wbar = 0.16
    cols = {"capture": BLUE, "adverse": RED, "inventory": GREY, "fees": "#f2a1bd", "net": INK}
    names = {"capture": "[1] spread capture", "adverse": "[2] adverse selection (1 s)",
             "inventory": "[3] inventory", "fees": "fees", "net": "net P&L"}
    for j, k in enumerate(comp):
        ax.bar(x + (j - 2) * wbar, comp[k], wbar, color=cols[k], label=names[k])
    ax.axhline(0, color=INK, lw=0.8)
    ax.set_xticks(x, [s for s, _ in strats])
    ax.set_ylabel("R$ per 30-min session")
    ax.legend(ncol=2, fontsize=8, loc="lower right")
    ax.set_title("Where market-making P&L comes from (8 simulated sessions each)")
    save(fig, "fig05_pnl_decomposition")


# ------------------------------------------------------------------ module 6
def fig06_queue():
    fig, ax = plt.subplots(figsize=(W, 2.3))
    ax.set_xlim(0, 12); ax.set_ylim(-0.55, 3.2); ax.axis("off")
    rng = random.Random(5)
    for row, (lab, price, col, n) in enumerate([("ask 100,005", 100005, RED, 5), ("bid 100,000", 100000, BLUE, 6)]):
        y = 2.0 - row * 1.4
        ax.text(0.0, y + 0.3, lab, fontsize=10, fontweight="semibold", va="center")
        x = 2.3
        for k in range(n):
            q = rng.randint(1, 4)
            w = 0.45 * q
            me = (row == 1 and k == n - 1)
            ax.add_patch(FancyBboxPatch((x, y), w, 0.6, boxstyle="round,pad=0,rounding_size=0.06",
                                        fc=col if not me else "white", ec=col, lw=1.5))
            ax.text(x + w / 2, y + 0.3, f"{q}" if not me else "you", ha="center", va="center",
                    color="white" if not me else col, fontsize=9, fontweight="semibold")
            x += w + 0.08
    ax.text(2.3, 3.05, "front of the queue: filled first", fontsize=9, color=INK)
    ax.text(0.0, -0.05, "Each block is one order (its size in contracts), oldest on the left. Incoming market sells fill the bid queue "
            "from the left;\nyour new order joins at the back and waits for everything in front of it to trade or cancel.",
            fontsize=8.5, color="#444", va="top")
    ax.set_title("Price-time priority: at each price, a first-in-first-out queue", loc="left")
    save(fig, "fig06_queue")


def fig06_session():
    from hftlab.sim import Simulation
    sim = Simulation(None, seed=4)
    sim.run()
    n = sim._ns
    t, bid, ask, V = sim.sample_t[:n], sim.sample_bid[:n], sim.sample_ask[:n], sim.sample_V[:n]
    m = (t >= 600) & (t <= 720)
    fig, ax = plt.subplots(figsize=(W, 3.0))
    ax.fill_between(t[m], bid[m], ask[m], step="post", color=TINT)
    ax.step(t[m], ask[m], where="post", color=RED, lw=1.1, label="best ask")
    ax.step(t[m], bid[m], where="post", color=BLUE, lw=1.1, label="best bid")
    ax.plot(t[m], V[m], color=INK, lw=0.9, alpha=0.8, label="lead-market price V")
    ax.set_xlabel("time in session (s)")
    ax.set_ylabel("price (ticks)")
    ax.ticklabel_format(axis="y", useOffset=False, style="plain")
    ax.legend(ncol=3, fontsize=8, loc="upper left")
    ax.set_title("Two minutes of the hftlab market: the book follows a lead price, with a lag")
    save(fig, "fig06_session")


# ------------------------------------------------------------------ module 7
def fig07_queue_model():
    from hftlab.sim import Simulation
    xs, ys, ups = [], [], []
    for seed in range(5):
        sim = Simulation(None, seed=seed)
        sim.run()
        n = sim._ns
        mid, bq, aq = sim.sample_mid[:n], sim.sample_bq[:n], sim.sample_aq[:n]
        spread = sim.sample_ask[:n] - sim.sample_bid[:n]
        nxt, j = np.full(n, -1), -1
        for i in range(n - 1, -1, -1):
            if i + 1 < n and mid[i + 1] != mid[i]:
                j = i + 1
            nxt[i] = j
        for i in range(n):
            if nxt[i] < 0 or spread[i] != 1 or bq[i] <= 0 or aq[i] <= 0:
                continue
            xs.append(bq[i]); ys.append(aq[i]); ups.append(mid[nxt[i]] > mid[i])
    x, y, up = np.array(xs), np.array(ys), np.array(ups)
    imb = x / (x + y)
    edges = np.linspace(0, 1, 11)
    cx, obs, th = [], [], []
    for lo, hi in zip(edges[:-1], edges[1:]):
        m = (imb >= lo) & (imb < hi)
        if m.sum() < 50:
            continue
        cx.append((lo + hi) / 2); obs.append(up[m].mean())
        th.append(np.mean(2 / np.pi * np.arctan(x[m] / y[m])))
    g = np.linspace(0.01, 0.99, 200)
    fig, ax = plt.subplots(figsize=(W, 3.2))
    ax.plot(g, 2 / np.pi * np.arctan(g / (1 - g)), color=GREY, lw=1.5, label="two-queue diffusion: (2/π) arctan(x/y)")
    ax.plot(cx, obs, "o-", color=BLUE, lw=2, label="observed in hftlab")
    ax.axhline(0.5, color=LIGHT, lw=1)
    ax.set_xlabel("bid share of the top of book  x / (x + y)")
    ax.set_ylabel("P(next mid move is up)")
    ax.set_ylim(0, 1)
    ax.legend(fontsize=8, loc="upper left")
    ax.set_title("Queue imbalance predicts the next move: right sign, flatter than the formula")
    save(fig, "fig07_queue_model")


# ------------------------------------------------------------------ module 8
def fig08_intensity():
    from hftlab.calibrate import calibrate_from_sim
    c = calibrate_from_sim()
    d, lam = np.array(c["deltas"]), np.array(c["lambdas"])
    g = np.linspace(0.4, 4.1, 100)
    fig, ax = plt.subplots(figsize=(W, 2.9))
    ax.semilogy(d, lam, "o", color=BLUE, ms=6, label="measured in hftlab")
    ax.semilogy(g, c["A"] * np.exp(-c["k"] * g), color=RED, lw=1.5,
                label=f"fit  λ(δ) = {c['A']:.2f} e^(-{c['k']:.2f} δ)")
    ax.set_xlabel("δ = distance of a quote from the mid (ticks)")
    ax.set_ylabel("fills per second (log)")
    ax.legend(fontsize=8)
    ax.set_title("Fill intensity falls roughly exponentially with distance from the mid")
    save(fig, "fig08_intensity")


def fig08_quotes():
    from hftlab import GLFT
    from hftlab.calibrate import calibrate_from_sim
    c = calibrate_from_sim()
    q = np.arange(-5, 6)
    fig, ax = plt.subplots(figsize=(W, 3.2))
    for g, ls in ((0.05, "-"), (0.5, "--")):
        s = GLFT(g, c["sigma"], c["A"], c["k"])
        skew = s.sigma * s.c2
        half = s.c1 + 0.5 * skew
        ax.plot(q, half - skew * q, ls, color=RED, lw=1.8, label=f"ask - fair value, γ = {g}")
        ax.plot(q, -half - skew * q, ls, color=BLUE, lw=1.8, label=f"bid - fair value, γ = {g}")
    ax.axhline(0, color=INK, lw=0.8)
    ax.set_xlabel("inventory q (contracts; positive = long)")
    ax.set_ylabel("quote offset from fair value (ticks)")
    ax.legend(fontsize=8, ncol=2, loc="upper right")
    ax.set_title("GLFT quotes: a constant half-spread plus a skew that sheds inventory")
    save(fig, "fig08_quotes")


def fig08_strategies():
    rows = experiments_table("2.")
    names = {"join_best": "join the best bid/ask"}
    labs = [names.get(r[0], r[0].replace("fair=", "fair value ")) for r in rows]
    vals = [net(r[1]) for r in rows]
    fig, ax = plt.subplots(figsize=(W, 3.4))
    y = np.arange(len(rows))[::-1]
    ax.barh(y, [v for v, _ in vals], xerr=[e for _, e in vals], color=[BLUE if v > 0 else RED for v, _ in vals],
            height=0.6, error_kw=dict(ecolor=INK, lw=0.8, capsize=2))
    ax.set_yticks(y, labs, fontsize=8.5)
    for yy, (v, e) in zip(y, vals):
        ax.text(v + (e + 6 if v > 0 else -e - 6), yy, f"{v:+.0f}", va="center", ha="left" if v > 0 else "right", fontsize=8)
    ax.axvline(0, color=INK, lw=0.8)
    ax.set_xlim(-380, 80)
    ax.grid(axis="y", visible=False)
    ax.set_xlabel("net R$ per 30-min session after fees (mean ± s.e., 24 sessions)")
    ax.set_title("Only the strategies with an informational edge (lead-market fair value) make money")
    save(fig, "fig08_strategies")


# ------------------------------------------------------------------ module 9
def fig09_signals():
    from lab_signals import collect
    from hftlab.signals import ofi_increment
    cols = collect(seeds=range(3))
    step = 10
    I_all, dm_all = [], []
    for mid, bq, aq in zip(cols["mid"], cols["bq"], cols["aq"]):
        I = (bq - aq) / np.maximum(bq + aq, 1)
        I_all.append(I[:-step]); dm_all.append(mid[step:] - mid[:-step])
    I, dm = np.concatenate(I_all), np.concatenate(dm_all)
    qs = np.quantile(I, [0, .2, .4, .6, .8, 1])
    means = [dm[(I >= lo) & (I <= hi)].mean() for lo, hi in zip(qs[:-1], qs[1:])]
    X, Y = [], []
    for mid, b, a, bq, aq in zip(cols["mid"], cols["bid"], cols["ask"], cols["bq"], cols["aq"]):
        e = np.zeros(len(mid))
        for i in range(1, len(mid)):
            e[i] = ofi_increment((b[i-1], bq[i-1], a[i-1], aq[i-1]), (b[i], bq[i], a[i], aq[i]))
        for j in range(0, len(mid) - step, step):
            X.append(e[j+1:j+step+1].sum()); Y.append(mid[j+step] - mid[j])
    X, Y = np.array(X), np.array(Y)
    slope, icpt = np.polyfit(X, Y, 1)
    r2 = np.corrcoef(X, Y)[0, 1] ** 2
    fig, (a, b) = plt.subplots(1, 2, figsize=(W, 3.0))
    a.bar(range(1, 6), means, color=[RED if v < 0 else BLUE for v in means], width=0.6)
    a.axhline(0, color=INK, lw=0.8)
    a.set_xticks(range(1, 6), ["most\nask-heavy", "2", "3", "4", "most\nbid-heavy"], fontsize=8)
    a.set_xlabel("queue imbalance quintile")
    a.set_ylabel("mean mid change next 1 s (ticks)")
    a.set_title("Imbalance → next move")
    b.hexbin(X, Y, gridsize=30, cmap="Blues", mincnt=1, bins="log", linewidths=0)
    g = np.linspace(np.percentile(X, 1), np.percentile(X, 99), 10)
    b.plot(g, icpt + slope * g, color=RED, lw=1.8)
    b.set_xlim(np.percentile(X, 0.5), np.percentile(X, 99.5))
    b.set_ylim(-4, 4)
    b.text(0.03, 0.95, f"slope {slope:.4f} tick/contract\nR² = {r2:.2f}", transform=b.transAxes, va="top", fontsize=8)
    b.set_xlabel("order flow imbalance over 1 s (contracts)")
    b.set_ylabel("mid change, same 1 s (ticks)")
    b.set_title("OFI moves prices linearly")
    fig.tight_layout(w_pad=2.5)
    save(fig, "fig09_signals")


# ----------------------------------------------------------------- module 10
def fig10_latency():
    rows = experiments_table("3.")
    lat = [float(re.search(r"([\d.]+) ms", r[0]).group(1)) for r in rows]
    v = np.array([net(r[1]) for r in rows])
    fig, ax = plt.subplots(figsize=(W, 3.2))
    ax.axhspan(0, 40, color=TINT, zorder=0)
    ax.axhline(0, color=INK, lw=0.8)
    ax.errorbar(lat, v[:, 0], yerr=v[:, 1], fmt="o-", color=BLUE, lw=2, ms=6, ecolor=GREY, capsize=3)
    for x, (y, _) in zip(lat, v):
        ax.text(x, y + (5.2 if y > 0 else -6.5), f"{y:+.0f}", ha="center", fontsize=8)
    ax.set_xscale("log")
    ax.set_xticks(lat, [f"{x:g}" for x in lat])
    ax.set_ylim(-28, 38)
    ax.text(0.06, 33, "profitable", fontsize=8, color=BLUE)
    ax.set_xlabel("one-way latency of your orders and market data (ms, log scale)")
    ax.set_ylabel("net R$ per session")
    ax.set_title("Same strategy, same information: the edge disappears between 1 and 2.5 ms")
    save(fig, "fig10_latency")


# ----------------------------------------------------------------- module 11
def fig11_execution():
    from lab_execution import cost_stats, trajectory
    X, T, N, sigma, eta, gamma = 200.0, 30.0, 30, 20.0, 0.05, 0.002
    fig, (a, b) = plt.subplots(1, 2, figsize=(W, 3.0))
    lams = [0.0, 1e-5, 1e-4, 1e-3]
    shades = [GREY, "#7d86e8", BLUE, RED]
    for lam, col in zip(lams, shades):
        t, x = trajectory(X, T, N, sigma, eta, lam)
        a.plot(t, x, color=col, lw=1.8, label="λ = 0 (TWAP)" if lam == 0 else f"λ = {lam:.0e}")
    a.set_xlabel("minutes"); a.set_ylabel("contracts still to sell")
    a.set_title("Optimal schedules")
    a.legend(fontsize=8)
    lg = np.logspace(-7, -2.5, 40)
    pts = [cost_stats(trajectory(X, T, N, sigma, eta, l)[1], T, sigma, eta, gamma) for l in lg]
    b.plot([math.sqrt(v) for _, v in pts], [e for e, _ in pts], color=BLUE, lw=2)
    e0, v0 = cost_stats(trajectory(X, T, N, sigma, eta, 0)[1], T, sigma, eta, gamma)
    b.plot([math.sqrt(v0)], [e0], "o", color=GREY, ms=7)
    b.annotate("TWAP", (math.sqrt(v0), e0), xytext=(-40, 10), textcoords="offset points", fontsize=8)
    b.set_xlabel("risk: s.d. of cost"); b.set_ylabel("expected cost")
    b.set_title("Efficient frontier")
    fig.tight_layout(w_pad=2.5)
    save(fig, "fig11_execution")


# ----------------------------------------------------------------- module 12
def fig12_backtest():
    from lab_backtest_bias import naive_touch_fill
    from hftlab import AgentConfig, JoinBest, Simulation
    seeds = range(3000, 3012)
    nv = np.array([naive_touch_fill(s)[0] for s in seeds])
    tv = np.array([Simulation(JoinBest(), agent=AgentConfig(), seed=s).run().net for s in seeds])
    fig, ax = plt.subplots(figsize=(W, 2.6))
    vals = [nv.mean(), tv.mean()]
    errs = [nv.std(ddof=1) / math.sqrt(len(nv)), tv.std(ddof=1) / math.sqrt(len(tv))]
    labs = ["naive replay\n(touch = fill, no latency)", "realistic\n(back of FIFO queue, 0.5 ms)"]
    ax.barh([1, 0], vals, xerr=errs, color=[BLUE, RED], height=0.55, error_kw=dict(ecolor=INK, capsize=3))
    ax.set_yticks([1, 0], labs)
    for yy, v, e in zip([1, 0], vals, errs):
        ax.text(v + (e + 10 if v > 0 else -e - 10), yy, f"{v:+.0f} R$", va="center", ha="left" if v > 0 else "right",
                fontweight="semibold")
    ax.axvline(0, color=INK, lw=0.8)
    ax.set_xlim(-460, 340)
    ax.grid(axis="y", visible=False)
    ax.set_xlabel("net R$ per session, same 12 markets, same strategy (join the best bid/ask)")
    ax.set_title("A naive backtest turns a losing strategy into a winning one")
    save(fig, "fig12_backtest")


# ----------------------------------------------------------------- module 13
def fig13_latency_ladder():
    items = [  # (label, low s, high s, colour)
        ("FPGA strategy decision", 2e-8, 3e-7, BLUE),
        ("C++ strategy decision (colocated)", 1e-7, 5e-6, BLUE),
        ("Python strategy decision", 1e-5, 1e-3, GREY),
        ("cross-connect inside colocation", 1e-7, 3e-6, BLUE),
        ("B3 matching engine (2025)", 3e-4, 3.6e-4, INK),
        ("home to exchange, one way", 1e-3, 2e-2, RED),
        ("broker / platform layers", 1e-3, 5e-2, RED),
    ]
    fig, ax = plt.subplots(figsize=(W, 3.0))
    for i, (lab, lo, hi, col) in enumerate(items[::-1]):
        ax.plot([lo, hi], [i, i], color=col, lw=9, solid_capstyle="round")
        ax.text(hi * 1.6, i, lab, va="center", fontsize=8.5)
    ax.set_xscale("log")
    ax.set_xlim(1e-8, 3)
    ax.set_xticks([1e-8, 1e-7, 1e-6, 1e-5, 1e-4, 1e-3, 1e-2, 1e-1],
                  ["10 ns", "100 ns", "1 µs", "10 µs", "100 µs", "1 ms", "10 ms", "100 ms"])
    ax.set_yticks([]); ax.grid(axis="y", visible=False)
    ax.spines["left"].set_visible(False)
    ax.set_title("Latency budget, orders of magnitude (log scale): who you compete with depends on your tier")
    save(fig, "fig13_latency_ladder")


def fig13_cpp_python():
    path = ROOT / "results" / "lob_benchmark.json"
    if not path.exists():
        print("  skip fig13_cpp_python (run scripts/bench_python_lob.py first)")
        return
    b = json.loads(path.read_text())
    py, cpp = b["python"]["ns_per_op"], b["cpp"]["ns_per_op"]
    fig, ax = plt.subplots(figsize=(W, 2.2))
    ax.barh([1, 0], [py, cpp], color=[GREY, BLUE], height=0.55)
    ax.set_yticks([1, 0], ["Python (hftlab/lob.py)", "C++ (cpp/orderbook.hpp)"])
    ax.text(py * 1.15, 1, f"{py:,.0f} ns", va="center", fontweight="semibold")
    ax.text(cpp * 1.15, 0, f"{cpp:,.0f} ns", va="center", fontweight="semibold")
    ax.set_xscale("log"); ax.set_xlim(5, 2e4)
    ax.set_xticks([10, 100, 1000, 10000], ["10 ns", "100 ns", "1 µs", "10 µs"])
    ax.xaxis.set_minor_locator(matplotlib.ticker.NullLocator())
    ax.grid(axis="y", visible=False)
    ax.set_xlabel(f"mean time per order-book operation, same {b['python']['ops']:,} operations "
                  f"(identical results: {b.get('identical')})")
    ax.set_title(f"The same order book: C++ is about {py / cpp:.0f}× faster")
    save(fig, "fig13_cpp_python")


# ----------------------------------------------------------------- module 14
def fig14_equity():
    from hftlab import GLFT, Simulation
    from hftlab.calibrate import calibrate_from_sim
    c = calibrate_from_sim()
    fig, (a, b) = plt.subplots(1, 2, figsize=(W, 3.0), gridspec_kw={"width_ratios": [1.6, 1]})
    for src, col, lab in (("ref", BLUE, "fair value = lead market"), ("mid", RED, "fair value = own mid")):
        nets = np.array([Simulation(GLFT(0.05, c["sigma"], c["A"], c["k"], source=src), seed=s).run().net
                         for s in range(1000, 1024)])
        eq = np.concatenate([[0], np.cumsum(nets)])
        a.plot(eq, color=col, lw=2, label=lab)
        dd = eq - np.maximum.accumulate(eq)
        if src == "ref":
            b.fill_between(range(len(dd)), dd, 0, color=BLUE, alpha=0.25, step="mid")
            b.plot(dd, color=BLUE, lw=1)
            sr = nets.mean() / nets.std(ddof=1)
            b.set_title(f"Drawdown, lead-market version\n(Sharpe {sr:.2f} per session)")
    a.axhline(0, color=INK, lw=0.8)
    a.set_xlabel("session"); a.set_ylabel("cumulative net R$")
    a.set_title("Equity curves, 24 sessions, GLFT γ = 0.05")
    a.legend(fontsize=8)
    b.set_xlabel("session"); b.set_ylabel("R$ below previous peak")
    fig.tight_layout(w_pad=2.5)
    save(fig, "fig14_equity")


# ----------------------------------------------------------------- module 15
def fig15_fees():
    rows = experiments_table("4.")
    fees = [0.0, 0.10, 0.25, 0.50]
    glft = [net(r[1])[0] for r in rows if not r[0].startswith("join")]
    jb = [net(r[1])[0] for r in rows if r[0].startswith("join")]
    fig, (a, b) = plt.subplots(1, 2, figsize=(W, 2.9))
    a.plot(fees, glft, "o-", color=BLUE, lw=2)
    a.set_title("GLFT, lead-market fair value\n(40 contracts/session)")
    b.plot(fees, jb, "o-", color=RED, lw=2)
    b.set_title("Join the best bid/ask\n(761 contracts/session)")
    for ax, vals in ((a, glft), (b, jb)):
        ax.axhline(0, color=INK, lw=0.8)
        ax.set_xlabel("fee per contract per side (R$)")
        for x, y in zip(fees, vals):
            ax.annotate(f"{y:+.0f}", (x, y), xytext=(0, 7), textcoords="offset points", ha="center", fontsize=8)
    a.set_ylabel("net R$ per session")
    a.set_ylim(-5, 45)
    b.set_ylim(-560, 30)
    fig.tight_layout(w_pad=2.5)
    save(fig, "fig15_fees")


def fig15_tax():
    from lab_tax import year
    from hftlab.brazil import FeeModel
    rng = np.random.default_rng(1)
    fees = FeeModel(b3_per_side=0.25)
    res = np.array([year(150, 1500, 400, fees, rng) for _ in range(800)])
    nets, taxes = res[:, 0], res[:, 1]
    fig, ax = plt.subplots(figsize=(W, 3.0))
    after = nets - taxes
    bins = np.linspace(np.percentile(after, 0.5), np.percentile(after, 99.5), 40)
    ax.hist(after[nets >= 0], bins=bins, color=BLUE, alpha=0.85, label="profitable years (pre-tax)")
    ax.hist(after[nets < 0], bins=bins, color=RED, alpha=0.85, label="losing years (pre-tax), yet tax was paid")
    ax.axvline(0, color=INK, lw=0.8)
    lt = taxes[nets < 0].mean()
    ax.text(0.02, 0.95, f"P(losing year) = {np.mean(nets < 0):.0%}\navg tax paid in a losing year: R$ {lt:,.0f}",
            transform=ax.transAxes, va="top", fontsize=8.5)
    ax.set_xlabel("annual result after fees and day-trade tax (R$)")
    ax.set_ylabel("simulated years")
    ax.legend(fontsize=8, loc="upper right")
    ax.set_title("Monthly taxation of a volatile strategy: R\\$150/day edge, R\\$1,500/day s.d.")
    save(fig, "fig15_tax")


# ----------------------------------------------------------------- module 16
def fig16_gates():
    phases = [("Phase 0", "Infrastructure,\nrecord data", "Gate 0", "≥ 10 clean sessions,\nlatency measured"),
              ("Phase 1", "Research on\nreal data", "Gate 1", "signal beats\nhalf-spread + fees"),
              ("Phase 2", "Strategy +\nhonest backtest", "Gate 2", "out-of-sample net > 0,\ndeflated Sharpe > 95%"),
              ("Phase 3", "Paper, then\nminimal live", "Gate 3", "≥ 20 live sessions\nmatch the backtest"),
              ("Phase 4", "Scale slowly", None, None)]
    fig, ax = plt.subplots(figsize=(W, 2.6))
    ax.set_xlim(0, 10); ax.set_ylim(0, 3.1); ax.axis("off")
    wbox = 1.62
    for i, (ph, desc, gate, crit) in enumerate(phases):
        x = 0.05 + i * 2.0
        ax.add_patch(FancyBboxPatch((x, 1.55), wbox, 1.2, boxstyle="round,pad=0,rounding_size=0.08",
                                    fc=BLUE if i < 4 else INK, ec="none"))
        ax.text(x + wbox / 2, 2.5, ph, ha="center", color="white", fontsize=9, fontweight="bold")
        ax.text(x + wbox / 2, 2.0, desc, ha="center", va="center", color="white", fontsize=8)
        if gate:
            ax.add_patch(FancyArrowPatch((x + wbox + 0.02, 2.15), (x + 2.0 - 0.02, 2.15),
                                         arrowstyle="-|>", mutation_scale=10, color=INK, lw=1))
            ax.text(x + wbox / 2, 1.3, gate, ha="center", fontsize=8.5, fontweight="bold", color=RED)
            ax.text(x + wbox / 2, 1.05, crit, ha="center", va="top", fontsize=7.3, color="#333")
    ax.text(0.05, 0.12, "Fail a gate → stop or go back a phase. Gates are written down before you see results.",
            fontsize=8.5, color=INK)
    ax.set_title("The capstone funnel: each stage is cheap compared with the next", loc="left")
    save(fig, "fig16_gates")


ALL = [fig01_outcomes, fig02_order_book, fig03_hawkes, fig04_glosten_milgrom, fig05_pnl_decomposition,
       fig06_queue, fig06_session, fig07_queue_model, fig08_intensity, fig08_quotes, fig08_strategies,
       fig09_signals, fig10_latency, fig11_execution, fig12_backtest, fig13_latency_ladder,
       fig13_cpp_python, fig14_equity, fig15_fees, fig15_tax, fig16_gates]

if __name__ == "__main__":
    only = sys.argv[1] if len(sys.argv) > 1 else ""
    for f in ALL:
        if f.__name__.startswith(only):
            f()
