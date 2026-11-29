# R1: queue-curve robustness (round-6 final version; tuning seeds 1000–1002)

Rule: A1 (report only; tuning seeds, round-6 final version): static σ = 0.67 and drop under the isotonic, central, low and high curves; joint, delay and old excess, tails, recovery.

| condition | version | excess, joint (%) | excess, delay (%) | excess, old (%) | mean RTT (s) | p90 RTT (s) | RTT > 25 s (%) | recovery joint / old (min) [seeds] |
|---|---|---|---|---|---|---|---|---|
| static σ=0.67 | isotonic (sensitivity) | 7.47 ± 0.96 | 27.59 ± 9.75 | 7.41 ± 0.74 | 0.231 ± 0.035 | 0.318 ± 0.016 | 0.00 ± 0.00 |  |
| drop (30–60 min) | isotonic (sensitivity) | 13.19 ± 3.39 | 386.14 ± 94.68 | 2.52 ± 0.07 | 9.307 ± 0.290 | 30.481 ± 0.000 | 24.95 ± 1.65 | 44.00 [1/3] / 10.00 ± 0.00 [3/3] |
| static σ=0.67 | isotonic (sensitivity) — FlashFlow 24 h | 1.39 ± 0.09 | 7.38 ± 1.38 | 1.39 ± 0.09 | 0.204 ± 0.015 | 0.293 ± 0.000 | 0.00 ± 0.00 |  |
| static σ=0.67 | smooth central (Shadow spline) | 9.41 ± 0.83 | 50.15 ± 12.58 | 9.34 ± 0.69 | 0.268 ± 0.087 | 0.342 ± 0.046 | 0.00 ± 0.01 |  |
| drop (30–60 min) | smooth central (Shadow spline) | 13.67 ± 2.51 | 279.81 ± 41.83 | 2.53 ± 0.36 | 8.991 ± 0.620 | 30.481 ± 0.000 | 24.72 ± 2.53 | 26.50 ± 44.47 [2/3] / 8.00 ± 0.00 [3/3] |
| static σ=0.67 | smooth central (Shadow spline) — FlashFlow 24 h | 1.39 ± 0.09 | 11.15 ± 1.64 | 1.39 ± 0.09 | 0.198 ± 0.015 | 0.293 ± 0.000 | 0.00 ± 0.00 |  |
| static σ=0.67 | band lower edge (low) | 8.31 ± 0.78 | 28.63 ± 3.70 | 8.26 ± 0.71 | 0.238 ± 0.049 | 0.315 ± 0.028 | 0.00 ± 0.00 |  |
| drop (30–60 min) | band lower edge (low) | 13.83 ± 2.43 | 104.21 ± 15.74 | 2.89 ± 0.34 | 9.767 ± 2.403 | 30.481 ± 0.000 | 24.80 ± 2.38 | 51.00 [1/3] / 9.33 ± 2.87 [3/3] |
| static σ=0.67 | band lower edge (low) — FlashFlow 24 h | 1.39 ± 0.09 | 8.33 ± 0.62 | 1.39 ± 0.09 | 0.192 ± 0.015 | 0.283 ± 0.000 | 0.00 ± 0.00 |  |
| static σ=0.67 | band upper edge (high) | 6.83 ± 0.83 | 43.63 ± 11.59 | 6.79 ± 0.69 | 0.236 ± 0.027 | 0.330 ± 0.017 | 0.00 ± 0.00 |  |
| drop (30–60 min) | band upper edge (high) | 12.72 ± 2.67 | 374.56 ± 54.08 | 2.05 ± 0.34 | 8.676 ± 0.291 | 30.481 ± 0.000 | 25.40 ± 1.57 | – [0/3] / 9.33 ± 2.87 [3/3] |
| static σ=0.67 | band upper edge (high) — FlashFlow 24 h | 1.39 ± 0.09 | 12.70 ± 2.46 | 1.39 ± 0.09 | 0.208 ± 0.015 | 0.304 ± 0.000 | 0.00 ± 0.00 |  |

