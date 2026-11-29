# Queue curves w(ρ) used in this round (ms)

Source: `shadow/results/w_fit_smooth.json` (smooth monotone spline: intercept + logistic steps (width 0.04) at rho = 0, 0.1, ..., 0.9, 0.95 with non-negative coefficients (NNLS on the cells), made strictly increasing (+1 us per grid step where flat); band = 1,000 cluster-bootstrap refits over (network, relay)); 1087 cells, 86 relays. linear from ρ = 0.98 to 1 with the 0.95–0.98 slope; strictly increasing (+1 µs where flat). Low/high = Shadow's pointwise bootstrap band edges q_lo / q_hi. Isotonic = `shadow/results/w_fit.json` (sensitivity only).

| ρ | isotonic (sensitivity) | smooth central (Shadow spline) | band lower edge (low) | band upper edge (high) |
|---|---|---|---|---|
| 0.0 | 1.36 | 2.16 | 0.55 | 3.20 |
| 0.1 | 5.05 | 4.41 | 3.60 | 5.52 |
| 0.2 | 5.55 | 7.56 | 6.12 | 8.53 |
| 0.3 | 10.58 | 10.45 | 8.13 | 11.67 |
| 0.4 | 10.58 | 10.93 | 8.93 | 12.31 |
| 0.5 | 10.59 | 11.04 | 9.26 | 12.55 |
| 0.6 | 13.20 | 11.13 | 9.30 | 13.28 |
| 0.7 | 13.33 | 11.25 | 9.48 | 14.07 |
| 0.8 | 13.70 | 12.57 | 11.29 | 15.34 |
| 0.85 | 17.19 | 15.88 | 13.62 | 19.23 |
| 0.9 | 20.68 | 25.08 | 17.07 | 36.03 |
| 0.95 | 44.58 | 42.45 | 22.58 | 68.40 |
| 1.0 | 68.47 | 61.16 | 27.94 | 103.53 |


Hot-relay threshold for A6: w(0.85) on the central curve = 15.881 ms.

