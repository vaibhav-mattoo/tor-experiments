# P4: step size

Rule (pre-registered): η ∈ {0.5, 1} with the P1-P3 version, static σ = 0.67 and drop (tuning seeds): keep η = 1 unless η = 0.5 is at least as good on both (old metric and joint excess both ≤).

**Choice: η = 1.**

| step | static σ=0.67 joint / old (%) | drop joint / old (%) | recovery (min) [seeds] |
|---|---|---|---|
| η = 1 | 1.41 ± 0.08 / 1.40 ± 0.05 | 12.05 ± 0.76 / 2.36 ± 0.09 | 47.33 ± 2.87 [3/3] |
| η = 0.5 | 1.46 ± 0.09 / 1.45 ± 0.05 | 16.48 ± 0.76 / 6.30 ± 0.24 | – [0/3] |
