"""Main course experiments (labs for modules 08, 09, 10, 12, 15).

Usage:
    python scripts/run_experiments.py              # full run (a few minutes)
    python scripts/run_experiments.py --quick      # smaller run

Writes results/experiments.md. Every number in the course that comes from
the simulator was produced by this script (seeded, so it is reproducible).
"""
from __future__ import annotations

import argparse
import sys
import time
from dataclasses import replace
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from hftlab import GLFT, AgentConfig, AvellanedaStoikov, JoinBest  # noqa: E402
from hftlab.calibrate import calibrate_from_sim  # noqa: E402
from hftlab.experiment import markdown_table, run_many, with_latency  # noqa: E402


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--quick", action="store_true")
    args = ap.parse_args()
    n = 8 if args.quick else 24
    seeds = list(range(1000, 1000 + n))
    out: list[str] = ["# hftlab experiment results", "",
                      f"{n} simulated 30-minute sessions per row (seeds "
                      f"{seeds[0]}-{seeds[-1]}). Prices in ticks; 1 tick = "
                      "R$1.00 (WIN). Fees R$0.25/contract/side unless noted.",
                      "Simulated market: NOT calibrated to real B3 data. "
                      "Read the numbers as illustrations of mechanisms.", ""]
    t0 = time.time()

    # ---------------------------------------------------------- calibration
    c = calibrate_from_sim()
    sig, A, k = c["sigma"], c["A"], c["k"]
    out += ["## 1. Calibration (module 08 lab)", "",
            f"* sigma (mid, 1s sampling) = {sig:.3f} ticks/sqrt(s)",
            f"* fill intensity fit lambda(delta) = A exp(-k delta): "
            f"A = {A:.3f}/s, k = {k:.3f}/tick", "",
            "| delta (ticks from mid) | " + " | ".join(f"{d:.1f}" for d in c["deltas"]) + " |",
            "|---|" + "---|" * len(c["deltas"]),
            "| lambda (per s) | " + " | ".join(f"{x:.3f}" for x in c["lambdas"]) + " |", ""]

    base = AgentConfig()   # 0.5 ms each way

    # ------------------------------------------------- strategy comparison
    rows = [run_many(lambda: JoinBest(), seeds, base)]
    for g in (0.05, 0.5):
        for src in ("mid", "wmid", "ref"):
            rows.append(run_many(lambda: GLFT(g, sig, A, k, source=src), seeds,
                                 base, name=f"GLFT γ={g} fair=[{src}]"))
    rows.append(run_many(lambda: AvellanedaStoikov(0.1, sig, k, tau=30, source="mid"),
                         seeds, base, name="A-S γ=0.1 τ=30s fair=[mid]"))
    out += ["## 2. Strategy comparison, 1 ms round-trip latency (modules 08-09)", "",
            markdown_table(rows), "",
            "* capture = average ticks earned vs the mid at the moment of the fill",
            "* markout h = average ticks/contract the mid moved in your favour h "
            "seconds after a passive fill (negative = adverse selection)", ""]

    # --------------------------------------------------------- latency sweep
    rows = []
    for lat_ms in (0.05, 0.25, 0.5, 1.0, 2.5, 5.0, 20.0):
        ag = with_latency(base, lat_ms / 1000)
        rows.append(run_many(lambda: GLFT(0.05, sig, A, k, source="ref"), seeds,
                             ag, name=f"one-way {lat_ms} ms"))
    out += ["## 3. Latency sweep: GLFT γ=0.05 using the lead-market price "
            "(modules 10, 13)", "",
            "Snipers react 0.8 ms + Exp(mean 1.5 ms) after the lead price moves.", "",
            markdown_table(rows), ""]

    # ------------------------------------------------------ fee sensitivity
    rows = []
    for fee in (0.0, 0.10, 0.25, 0.50):
        ag = replace(base, fee_per_side=fee)
        rows.append(run_many(lambda: GLFT(0.05, sig, A, k, source="ref"), seeds,
                             ag, name=f"fee R${fee:.2f}/side"))
        rows.append(run_many(lambda: JoinBest(), seeds, ag,
                             name=f"join_best, fee R${fee:.2f}/side"))
    out += ["## 4. Fee sensitivity (module 15)", "", markdown_table(rows), ""]

    out.append(f"_Runtime: {time.time() - t0:.0f}s._")
    (ROOT / "results").mkdir(exist_ok=True)
    path = ROOT / "results" / "experiments.md"
    # escape R$ so markdown renderers do not read "$...$" as math
    path.write_text("\n".join(out).replace("R$", "R\\$"), encoding="utf-8")
    print("\n".join(out))
    print(f"\nwritten to {path}")


if __name__ == "__main__":
    main()
