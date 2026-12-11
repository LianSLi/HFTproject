# hftlab experiment results

24 simulated 30-minute sessions per row (seeds 1000-1023). Prices in ticks; 1 tick = R\$1.00 (WIN). Fees R\$0.25/contract/side unless noted.
Simulated market: NOT calibrated to real B3 data. Read the numbers as illustrations of mechanisms.

## 1. Calibration (module 08 lab)

* sigma (mid, 1s sampling) = 0.834 ticks/sqrt(s)
* fill intensity fit lambda(delta) = A exp(-k delta): A = 0.544/s, k = 1.330/tick

| delta (ticks from mid) | 0.5 | 1.0 | 1.5 | 2.0 | 2.5 | 3.0 | 3.5 | 4.0 |
|---|---|---|---|---|---|---|---|---|
| lambda (per s) | 1.312 | 0.083 | 0.042 | 0.016 | 0.014 | 0.008 | 0.007 | 0.006 |

## 2. Strategy comparison, 1 ms round-trip latency (modules 08-09)

| strategy | net R\$/session (±se) | gross R\$ | fees R\$ | % sessions > 0 | Sharpe/session | contracts | capture (ticks) | markout 1s | markout 10s | avg abs(inv) |
|---|---|---|---|---|---|---|---|---|---|---|
| join_best | -303.5 ± 14.0 | -113.3 | 190.2 | 0% | -4.42 | 761 | +0.52 | -0.02 | -0.13 | 2.5 |
| GLFT γ=0.05 fair=[mid] | -118.7 ± 12.0 | -97.2 | 21.5 | 4% | -2.02 | 86 | +1.07 | -1.10 | -1.19 | 0.9 |
| GLFT γ=0.05 fair=[wmid] | -123.0 ± 13.0 | -96.3 | 26.8 | 0% | -1.93 | 107 | +0.94 | -0.83 | -0.99 | 0.6 |
| GLFT γ=0.05 fair=[ref] | 23.7 ± 4.2 | 33.8 | 10.1 | 92% | 1.14 | 40 | +0.58 | +0.66 | +0.93 | 0.5 |
| GLFT γ=0.5 fair=[mid] | -75.8 ± 6.7 | -60.9 | 14.9 | 0% | -2.30 | 60 | +1.11 | -0.95 | -0.99 | 0.1 |
| GLFT γ=0.5 fair=[wmid] | -73.9 ± 6.1 | -59.9 | 14.0 | 0% | -2.46 | 56 | +1.12 | -0.94 | -1.08 | 0.1 |
| GLFT γ=0.5 fair=[ref] | 15.2 ± 2.5 | 21.4 | 6.1 | 92% | 1.24 | 24 | +0.65 | +0.68 | +0.90 | 0.1 |
| A-S γ=0.1 τ=30s fair=[mid] | -40.4 ± 4.4 | -32.5 | 7.8 | 0% | -1.88 | 31 | +1.44 | -1.01 | -1.01 | 0.0 |

* capture = average ticks earned vs the mid at the moment of the fill
* markout h = average ticks/contract the mid moved in your favour h seconds after a passive fill (negative = adverse selection)

## 3. Latency sweep: GLFT γ=0.05 using the lead-market price (modules 10, 13)

Snipers react 0.8 ms + Exp(mean 1.5 ms) after the lead price moves.

| strategy | net R\$/session (±se) | gross R\$ | fees R\$ | % sessions > 0 | Sharpe/session | contracts | capture (ticks) | markout 1s | markout 10s | avg abs(inv) |
|---|---|---|---|---|---|---|---|---|---|---|
| one-way 0.05 ms | 25.2 ± 5.7 | 35.0 | 9.8 | 79% | 0.90 | 39 | +0.56 | +0.79 | +1.04 | 0.5 |
| one-way 0.25 ms | 20.4 ± 3.9 | 30.0 | 9.6 | 83% | 1.06 | 38 | +0.57 | +0.79 | +1.04 | 0.5 |
| one-way 0.5 ms | 23.7 ± 4.2 | 33.8 | 10.1 | 92% | 1.14 | 40 | +0.58 | +0.66 | +0.93 | 0.5 |
| one-way 1.0 ms | 14.5 ± 4.1 | 25.8 | 11.2 | 75% | 0.73 | 45 | +0.66 | +0.27 | +0.40 | 0.5 |
| one-way 2.5 ms | -2.1 ± 3.9 | 10.2 | 12.3 | 50% | -0.11 | 49 | +0.70 | +0.08 | +0.20 | 0.5 |
| one-way 5.0 ms | -0.9 ± 3.3 | 11.3 | 12.2 | 38% | -0.06 | 49 | +0.68 | +0.03 | +0.13 | 0.5 |
| one-way 20.0 ms | -17.3 ± 5.0 | -3.7 | 13.7 | 21% | -0.71 | 55 | +0.73 | -0.13 | +0.01 | 0.5 |

## 4. Fee sensitivity (module 15)

| strategy | net R\$/session (±se) | gross R\$ | fees R\$ | % sessions > 0 | Sharpe/session | contracts | capture (ticks) | markout 1s | markout 10s | avg abs(inv) |
|---|---|---|---|---|---|---|---|---|---|---|
| fee R\$0.00/side | 33.8 ± 4.4 | 33.8 | 0.0 | 96% | 1.58 | 40 | +0.58 | +0.66 | +0.93 | 0.5 |
| join_best, fee R\$0.00/side | -113.3 ± 14.2 | -113.3 | 0.0 | 0% | -1.62 | 761 | +0.52 | -0.02 | -0.13 | 2.5 |
| fee R\$0.10/side | 29.7 ± 4.3 | 33.8 | 4.0 | 96% | 1.41 | 40 | +0.58 | +0.66 | +0.93 | 0.5 |
| join_best, fee R\$0.10/side | -189.4 ± 14.1 | -113.3 | 76.1 | 0% | -2.74 | 761 | +0.52 | -0.02 | -0.13 | 2.5 |
| fee R\$0.25/side | 23.7 ± 4.2 | 33.8 | 10.1 | 92% | 1.14 | 40 | +0.58 | +0.66 | +0.93 | 0.5 |
| join_best, fee R\$0.25/side | -303.5 ± 14.0 | -113.3 | 190.2 | 0% | -4.42 | 761 | +0.52 | -0.02 | -0.13 | 2.5 |
| fee R\$0.50/side | 13.5 ± 4.2 | 33.8 | 20.2 | 71% | 0.66 | 40 | +0.58 | +0.66 | +0.93 | 0.5 |
| join_best, fee R\$0.50/side | -493.7 ± 13.9 | -113.3 | 380.4 | 0% | -7.24 | 761 | +0.52 | -0.02 | -0.13 | 2.5 |

_Runtime: 491s._