"""Benchmark hftlab's Python order book on the same order stream as
cpp/bench.cpp, and check that both books produce identical results (Module 13).

Run:  python scripts/bench_python_lob.py [n_ops]
If cpp/bench has been built (g++ -O2 -std=c++17 -o cpp/bench cpp/bench.cpp),
it is run on the same stream and the checksums are compared.
Writes results/lob_benchmark.json.
"""
from __future__ import annotations

import json
import subprocess
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from hftlab.lob import BUY, SELL, OrderBook  # noqa: E402

MASK = (1 << 64) - 1


def make_stream(n: int, seed: int = 42) -> list[tuple]:
    x = seed

    def nxt() -> int:
        nonlocal x
        x = (x * 6364136223846793005 + 1442695040888963407) & MASK
        return x >> 33

    ops, issued = [], 0
    for _ in range(n):
        r = nxt() % 100
        if r < 50:
            side = BUY if nxt() % 2 == 0 else SELL
            price = (9995 if side == BUY else 9999) + nxt() % 8
            qty = 1 + nxt() % 5
            ops.append((0, side, price, qty))
            issued += 1
        elif r < 85:
            ops.append((1, issued - nxt() % 12))
        else:
            side = BUY if nxt() % 2 == 0 else SELL
            ops.append((2, side, 1 + nxt() % 10))
            issued += 1
    return ops


def run_python(ops: list[tuple]) -> dict:
    book = OrderBook()
    n_fills = filled = notional = 0
    t0 = time.perf_counter()
    for op in ops:
        if op[0] == 0:
            _, fills = book.submit_limit(op[1], op[2], op[3], "x", 0.0)
        elif op[0] == 1:
            book.cancel(op[1])
            continue
        else:
            fills = book.submit_market(op[1], op[2], "x", 0.0)
        for f in fills:
            n_fills += 1
            filled += f.qty
            notional += f.price * f.qty
    dt = time.perf_counter() - t0
    resting = {s: sum(book._level_qty[s].values()) for s in (BUY, SELL)}
    return {"lang": "Python", "ops": len(ops), "ns_per_op": dt / len(ops) * 1e9,
            "fills": n_fills, "filled_qty": filled, "notional": notional,
            "bid_qty": resting[BUY], "ask_qty": resting[SELL]}


def main() -> None:
    n = int(sys.argv[1]) if len(sys.argv) > 1 else 200_000
    py = run_python(make_stream(n))
    print(json.dumps(py))
    out = {"python": py}
    exe = ROOT / "cpp" / "bench"
    if exe.exists():
        cpp = json.loads(subprocess.run([str(exe), str(n)], capture_output=True,
                                        text=True, check=True).stdout)
        print(json.dumps(cpp))
        keys = ("fills", "filled_qty", "notional", "bid_qty", "ask_qty")
        same = all(py[k] == cpp[k] for k in keys)
        print("checksums identical:", same)
        print(f"speed-up: {py['ns_per_op'] / cpp['ns_per_op']:.0f}x")
        out["cpp"], out["identical"] = cpp, same
    (ROOT / "results").mkdir(exist_ok=True)
    (ROOT / "results" / "lob_benchmark.json").write_text(json.dumps(out, indent=1))


if __name__ == "__main__":
    main()
