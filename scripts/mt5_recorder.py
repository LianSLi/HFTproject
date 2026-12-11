"""Record live B3 order-book snapshots and trades through MetaTrader 5.

STATUS: written against the documented MetaTrader5 Python API but NOT
TESTED in this course's build environment -- the package only runs on
Windows, next to a running MT5 terminal logged in to a broker account
(a demo account is fine) that provides B3 market depth for the symbol.
Expect to debug it on your machine; that is part of the capstone (M16).

Setup (Windows):
    pip install MetaTrader5 pandas
    # open MT5, log in, add WINZ26 (or the current WIN contract) to Market Watch
    python scripts/mt5_recorder.py --symbol WINZ26 --levels 10 --minutes 60

Output: data/<symbol>_<date>_book.csv and data/<symbol>_<date>_trades.csv

Limits you must understand (module 13): this POLLS the terminal (default every
50 ms); it is a research-grade recorder, not an HFT feed. Timestamps are your
PC's clock (sync it: w32tm / NTP) plus the broker's tick time in ms. Snapshots
between polls are lost, so order-level events (adds/cancels) cannot be
reconstructed exactly -- good enough to study imbalance, spreads, depth,
OFI at 1 s horizons and to calibrate sigma, A and k; NOT good enough for
queue-position-accurate backtests (for that you need B3 order-level data).
"""
from __future__ import annotations

import argparse
import csv
import time
from datetime import datetime, timedelta
from pathlib import Path


def main() -> None:
    import MetaTrader5 as mt5   # Windows only

    ap = argparse.ArgumentParser()
    ap.add_argument("--symbol", required=True, help="e.g. WINZ26, WDOF27")
    ap.add_argument("--levels", type=int, default=10)
    ap.add_argument("--minutes", type=float, default=60)
    ap.add_argument("--poll_ms", type=float, default=50)
    args = ap.parse_args()

    if not mt5.initialize():
        raise SystemExit(f"MT5 initialize failed: {mt5.last_error()}")
    sym = args.symbol
    if not mt5.symbol_select(sym, True):
        raise SystemExit(f"symbol_select({sym}) failed: {mt5.last_error()}")
    if not mt5.market_book_add(sym):
        raise SystemExit(f"market_book_add({sym}) failed -- does your broker "
                         f"provide depth for this symbol? {mt5.last_error()}")

    out = Path("data"); out.mkdir(exist_ok=True)
    day = datetime.now().strftime("%Y%m%d")
    fb = open(out / f"{sym}_{day}_book.csv", "a", newline="")
    ft = open(out / f"{sym}_{day}_trades.csv", "a", newline="")
    wb, wt = csv.writer(fb), csv.writer(ft)
    L = args.levels
    wb.writerow(["local_ns"] + [f"{s}{i}_{f}" for s in ("b", "a")
                                for i in range(1, L + 1) for f in ("px", "qty")])
    wt.writerow(["local_ns", "time_msc", "last", "volume", "flags", "bid", "ask"])

    last_row = None
    last_msc = int(time.time() * 1000) - 1000
    t_end = time.time() + 60 * args.minutes
    try:
        while time.time() < t_end:
            book = mt5.market_book_get(sym)
            if book:
                bids = sorted([(b.price, b.volume) for b in book
                               if b.type == mt5.BOOK_TYPE_BUY], reverse=True)[:L]
                asks = sorted([(b.price, b.volume) for b in book
                               if b.type == mt5.BOOK_TYPE_SELL])[:L]
                bids += [("", "")] * (L - len(bids))
                asks += [("", "")] * (L - len(asks))
                row = [x for lvl in bids for x in lvl] + [x for lvl in asks for x in lvl]
                if row != last_row:                      # only record changes
                    wb.writerow([time.time_ns()] + row)
                    last_row = row
            # trades since the last one we saw (broker tick time, ms)
            ticks = mt5.copy_ticks_from(sym, datetime.fromtimestamp(last_msc / 1000)
                                        - timedelta(seconds=1), 10_000,
                                        mt5.COPY_TICKS_TRADE)
            if ticks is not None and len(ticks):
                # keep every trade newer than the last ms we saw (several
                # trades can share one ms; trades split across two polls
                # within the same ms can still be missed -- known limitation)
                new = ticks[ticks["time_msc"] > last_msc]
                now_ns = time.time_ns()
                for tk in new:
                    wt.writerow([now_ns, tk["time_msc"], tk["last"],
                                 tk["volume"], tk["flags"], tk["bid"], tk["ask"]])
                if len(new):
                    last_msc = int(new["time_msc"].max())
            time.sleep(args.poll_ms / 1000)
    finally:
        mt5.market_book_release(sym)
        mt5.shutdown()
        fb.close(); ft.close()


if __name__ == "__main__":
    main()
