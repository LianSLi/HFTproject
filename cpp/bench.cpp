// Benchmark and cross-check for cpp/orderbook.hpp (Module 13).
//
// Build:  g++ -O2 -std=c++17 -o cpp/bench cpp/bench.cpp
// Run:    ./cpp/bench 2000000          (number of operations)
//
// The order stream comes from a 64-bit LCG, so scripts/bench_python_lob.py
// generates exactly the same stream for hftlab's Python book. Both print the
// same checksums (fills, filled quantity, notional, resting quantity): equal
// checksums mean the two books implement the same matching rules.
#include <algorithm>
#include <chrono>
#include <cstdio>
#include <cstdlib>
#include <vector>

#include "orderbook.hpp"

using namespace hft;

struct Lcg {
    uint64_t x;
    uint64_t next() {
        x = x * 6364136223846793005ULL + 1442695040888963407ULL;
        return x >> 33;
    }
};

struct Op { int kind; Side side; int64_t price, qty, target; };  // 0 limit, 1 cancel, 2 market

std::vector<Op> make_stream(int64_t n, uint64_t seed) {
    Lcg g{seed};
    std::vector<Op> ops;
    ops.reserve(n);
    int64_t issued = 0;
    for (int64_t i = 0; i < n; ++i) {
        uint64_t r = g.next() % 100;
        if (r < 50) {
            Side s = (g.next() % 2 == 0) ? BUY : SELL;
            int64_t px = (s == BUY ? 9995 : 9999) + static_cast<int64_t>(g.next() % 8);
            int64_t q = 1 + static_cast<int64_t>(g.next() % 5);
            ops.push_back({0, s, px, q, 0});
            ++issued;
        } else if (r < 85) {
            int64_t back = static_cast<int64_t>(g.next() % 12);
            ops.push_back({1, BUY, 0, 0, issued - back});
        } else {
            Side s = (g.next() % 2 == 0) ? BUY : SELL;
            int64_t q = 1 + static_cast<int64_t>(g.next() % 10);
            ops.push_back({2, s, 0, q, 0});
            ++issued;
        }
    }
    return ops;
}

int main(int argc, char** argv) {
    int64_t n = argc > 1 ? std::atoll(argv[1]) : 2000000;
    std::vector<Op> ops = make_stream(n, 42);

    // 1) throughput + checksums
    OrderBook book(10000, 4096);
    std::vector<Fill> fills;
    fills.reserve(64);
    int64_t n_fills = 0, filled = 0, notional = 0;
    auto t0 = std::chrono::steady_clock::now();
    for (const Op& op : ops) {
        fills.clear();
        if (op.kind == 0) book.submit_limit(op.side, op.price, op.qty, fills);
        else if (op.kind == 1) book.cancel(op.target);
        else book.submit_market(op.side, op.qty, fills);
        for (const Fill& f : fills) { ++n_fills; filled += f.qty; notional += f.price * f.qty; }
    }
    auto t1 = std::chrono::steady_clock::now();
    double ns = std::chrono::duration<double, std::nano>(t1 - t0).count() / n;

    // 2) per-operation latency distribution (timer overhead included)
    OrderBook b2(10000, 4096);
    std::vector<double> lat;
    lat.reserve(n);
    for (const Op& op : ops) {
        fills.clear();
        auto a = std::chrono::steady_clock::now();
        if (op.kind == 0) b2.submit_limit(op.side, op.price, op.qty, fills);
        else if (op.kind == 1) b2.cancel(op.target);
        else b2.submit_market(op.side, op.qty, fills);
        auto b = std::chrono::steady_clock::now();
        lat.push_back(std::chrono::duration<double, std::nano>(b - a).count());
    }
    std::sort(lat.begin(), lat.end());
    auto pct = [&](double p) { return lat[static_cast<size_t>(p * (lat.size() - 1))]; };

    std::printf("{\"lang\": \"C++\", \"ops\": %lld, \"ns_per_op\": %.1f, "
                "\"p50_ns\": %.0f, \"p99_ns\": %.0f, \"p999_ns\": %.0f, "
                "\"fills\": %lld, \"filled_qty\": %lld, \"notional\": %lld, "
                "\"bid_qty\": %lld, \"ask_qty\": %lld}\n",
                (long long)n, ns, pct(0.5), pct(0.99), pct(0.999),
                (long long)n_fills, (long long)filled, (long long)notional,
                (long long)book.resting_qty(BUY), (long long)book.resting_qty(SELL));
    return 0;
}
