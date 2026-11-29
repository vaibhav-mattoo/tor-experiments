# R3: where the static gap comes from (central curve, static σ = 0.67, tuning seeds)

Rule: A3 (report only; tuning seeds, central curve, static σ = 0.67): oracle ladder exact ρ → exact queueing delay through w⁻¹ → real reading k = 8 → k = 32; share of the gap to FlashFlow (24 h) explained by each step.

| arm | excess, joint (%) | excess, delay (%) | excess, old (%) | mean RTT (s) | p90 RTT (s) | RTT > 25 s (%) | gap to FlashFlow (pp) | share of the k = 8 gap (%) |
|---|---|---|---|---|---|---|---|---|
| (a) exact ρ | 1.31 ± 0.02 | 7.96 ± 0.28 | 1.31 ± 0.01 | 0.195 ± 0.000 | 0.290 ± 0.015 | 0.00 ± 0.00 | -0.08 | -1 |
| (b) exact queueing delay → w⁻¹ | 1.46 ± 0.01 | 5.02 ± 0.29 | 1.46 ± 0.01 | 0.182 ± 0.001 | 0.283 ± 0.000 | 0.00 ± 0.00 | +0.07 | 1 |
| (c) real reading, k = 8 | 9.41 ± 0.83 | 50.15 ± 12.58 | 9.34 ± 0.69 | 0.268 ± 0.087 | 0.342 ± 0.046 | 0.00 ± 0.01 | +8.01 | 100 |
| (d) real reading, k = 32 | 10.21 ± 1.02 | 51.76 ± 7.89 | 10.15 ± 0.91 | 0.254 ± 0.042 | 0.338 ± 0.030 | 0.00 ± 0.00 | +8.82 | 110 |
| FlashFlow (24 h) | 1.39 ± 0.09 | 11.15 ± 1.64 | 1.39 ± 0.09 | 0.198 ± 0.015 | 0.293 ± 0.000 | 0.00 ± 0.00 |  |  |


Decomposition of the k = 8 gap to FlashFlow (+8.01 pp):

- learner with exact ρ vs FlashFlow (algorithmic floor): -0.08 pp (-1 %)
- w⁻¹ of the exact delay vs exact ρ (curve inversion): +0.15 pp (2 %)
- real reading k = 8 vs exact delay (measurement noise and bias): +7.94 pp (99 %)
- k = 32 vs k = 8 (noise that more samples remove): +0.81 pp (10 %)
