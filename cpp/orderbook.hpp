// Price-time priority limit order book in C++ (Module 13).
//
// Same rules as hftlab/lob.py, so the two can be checked against each other
// on the same order stream (see bench.cpp and scripts/bench_python_lob.py).
//
// The design choices are the classic low-latency ones:
//   * prices are integer ticks and index straight into a flat array of levels
//     (no hashing, no tree), around a base price fixed at start-up;
//   * orders live in a preallocated pool (std::vector) and each level is an
//     intrusive doubly-linked FIFO list of pool indices, so a cancel is O(1)
//     (Python's deque.remove is O(queue length));
//   * the best bid / ask are cached and only rescanned when the best level
//     empties (the scan stops at the next non-empty level);
//   * no allocation on the hot path once the pool has grown.
#pragma once

#include <cstdint>
#include <vector>

namespace hft {

enum Side : int { BUY = 1, SELL = -1 };

struct Fill {
    int64_t price;
    int64_t qty;
    int64_t maker_oid;
    int64_t taker_oid;
};

class OrderBook {
public:
    // Prices must stay in [base - half_range, base + half_range).
    OrderBook(int64_t base_price, int64_t half_range)
        : lo_(base_price - half_range), n_(2 * half_range),
          bid_lv_(n_), ask_lv_(n_) {
        pool_.reserve(1 << 20);
        loc_.reserve(1 << 20);
        loc_.push_back(-1);  // oid 0 unused; oids start at 1 as in Python
    }

    int64_t best_bid() const { return best_bid_; }   // INT64_MIN if empty
    int64_t best_ask() const { return best_ask_; }   // INT64_MAX if empty
    int64_t qty_at(Side s, int64_t px) const { return lv(s, px).qty; }

    // Limit order: match what crosses, rest the remainder. Returns the oid
    // (an oid is consumed even if the order fills completely).
    int64_t submit_limit(Side side, int64_t price, int64_t qty,
                         std::vector<Fill>& fills) {
        int64_t oid = next_oid_++;
        loc_.push_back(-1);
        qty = match(side, qty, price, true, oid, fills);
        if (qty > 0) rest(side, price, qty, oid);
        return oid;
    }

    void submit_market(Side side, int64_t qty, std::vector<Fill>& fills) {
        int64_t oid = next_oid_++;
        loc_.push_back(-1);
        match(side, qty, 0, false, oid, fills);
    }

    bool cancel(int64_t oid) {
        if (oid <= 0 || oid >= next_oid_) return false;
        int32_t i = loc_[oid];
        if (i < 0) return false;
        Node& o = pool_[i];
        Level& L = lv(o.side, o.price);
        unlink(L, i);
        L.qty -= o.qty;
        loc_[oid] = -1;
        free_.push_back(i);
        if (L.head < 0) on_level_empty(o.side, o.price);
        return true;
    }

    int64_t resting_qty(Side s) const {
        int64_t t = 0;
        for (const Level& L : (s == BUY ? bid_lv_ : ask_lv_)) t += L.qty;
        return t;
    }

private:
    struct Node {
        int64_t oid, price, qty;
        Side side;
        int32_t prev, next;
    };
    struct Level {
        int32_t head = -1, tail = -1;
        int64_t qty = 0;
    };

    Level& lv(Side s, int64_t px) {
        return (s == BUY ? bid_lv_ : ask_lv_)[static_cast<size_t>(px - lo_)];
    }
    const Level& lv(Side s, int64_t px) const {
        return (s == BUY ? bid_lv_ : ask_lv_)[static_cast<size_t>(px - lo_)];
    }

    void rest(Side side, int64_t price, int64_t qty, int64_t oid) {
        int32_t i;
        if (!free_.empty()) { i = free_.back(); free_.pop_back(); }
        else { i = static_cast<int32_t>(pool_.size()); pool_.push_back({}); }
        pool_[i] = Node{oid, price, qty, side, -1, -1};
        Level& L = lv(side, price);
        if (L.tail < 0) { L.head = L.tail = i; ++nlev_[side == BUY]; }
        else { pool_[L.tail].next = i; pool_[i].prev = L.tail; L.tail = i; }
        L.qty += qty;
        loc_[oid] = i;
        if (side == BUY) { if (price > best_bid_) best_bid_ = price; }
        else if (price < best_ask_) best_ask_ = price;
    }

    void unlink(Level& L, int32_t i) {
        Node& o = pool_[i];
        if (o.prev >= 0) pool_[o.prev].next = o.next; else L.head = o.next;
        if (o.next >= 0) pool_[o.next].prev = o.prev; else L.tail = o.prev;
    }

    // Rescan for the new best after the best level empties.
    void on_level_empty(Side s, int64_t px) {
        if (--nlev_[s == BUY] == 0) {          // side is now empty: no scan
            if (s == BUY) best_bid_ = INT64_MIN; else best_ask_ = INT64_MAX;
            return;
        }
        if (s == BUY) {
            if (px != best_bid_) return;
            int64_t p = px - 1;
            while (p >= lo_ && lv(BUY, p).head < 0) --p;
            best_bid_ = (p >= lo_) ? p : INT64_MIN;
        } else {
            if (px != best_ask_) return;
            int64_t p = px + 1, hi = lo_ + n_;
            while (p < hi && lv(SELL, p).head < 0) ++p;
            best_ask_ = (p < hi) ? p : INT64_MAX;
        }
    }

    int64_t match(Side side, int64_t qty, int64_t limit, bool has_limit,
                  int64_t taker_oid, std::vector<Fill>& fills) {
        Side opp = side == BUY ? SELL : BUY;
        while (qty > 0) {
            int64_t best = (opp == SELL) ? best_ask_ : best_bid_;
            if (best == INT64_MAX || best == INT64_MIN) break;
            if (has_limit && ((side == BUY && best > limit) ||
                              (side == SELL && best < limit))) break;
            Level& L = lv(opp, best);
            while (qty > 0 && L.head >= 0) {
                int32_t i = L.head;
                Node& m = pool_[i];
                int64_t traded = qty < m.qty ? qty : m.qty;
                m.qty -= traded;
                qty -= traded;
                L.qty -= traded;
                fills.push_back(Fill{best, traded, m.oid, taker_oid});
                if (m.qty == 0) {
                    unlink(L, i);
                    loc_[m.oid] = -1;
                    free_.push_back(i);
                }
            }
            if (L.head < 0) on_level_empty(opp, best);
        }
        return qty;
    }

    int64_t lo_, n_;
    std::vector<Level> bid_lv_, ask_lv_;
    std::vector<Node> pool_;
    std::vector<int32_t> free_;
    std::vector<int32_t> loc_;   // oid -> pool index, -1 if not resting
    int64_t nlev_[2] = {0, 0};   // non-empty levels per side ([1] = bids)
    int64_t next_oid_ = 1;
    int64_t best_bid_ = INT64_MIN, best_ask_ = INT64_MAX;
};

}  // namespace hft
