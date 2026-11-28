# D2: median-of-means against favour-new (tuning seeds 1000–1002, consensus guards as in N1/N2)

Rule (fixed before the run): hold: for every f in {0.2, 0.5, 0.8}, the attacker's mean middle AND exit share (hours 3-4) <= 1.2 x its capacity share; cost: static and 30-60-min-after-drop excess each <= base + 0.2 pp; among settings meeting both, the cheapest (lowest k, i.e. probe load), then the lowest mean of static and drop excess. If none holds the attacker, the setting with the lowest worst-case attacker share among those meeting the cost limit (reported as a contradiction).

**Choice: k=1, ρ̂ floor=0.02.** NO setting holds the attacker at its capacity share for every f within the cost limit; fallback rule applied.

Each member takes k probe slots per relay per window (each with the B_c = 1000 allocation q(u)), averages the raw geo-corrected residuals of the readings that arrive, and forms ρ̂ and its log from the average. Probe load grows linearly in k.

| setting | k | ρ̂ floor | static σ=0.67 (%) | drop 30–60 (%) | favour f=0.2 mid/exit (%) | favour f=0.5 mid/exit (%) | favour f=0.8 mid/exit (%) | geo +50 ms mid/exit (%) | no attack mid/exit (%) | attacker capacity (%) | worst favour share (%) | holds | cost ok | probe share sim (%) | probe share real (%) |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| c-cp median (base) | 1 | 0.02 | 1.47 ± 0.06 | 1.26 ± 0.42 | 4.69 / 4.86 | 30.19 / 41.66 | 99.35 / 88.94 | 8.16 / 6.08 | 5.17 / 5.00 | 5.20 | 99.35 | False | True | 0.253 ± 0.014 | 0.0235 |
| k=1, ρ̂ floor=0.02 | 1 | 0.02 | 1.40 ± 0.03 | 1.46 ± 0.32 | 4.69 / 4.84 | 6.16 / 5.89 | 99.81 / 93.13 | 8.12 / 6.06 | 5.18 / 5.00 | 5.20 | 99.81 | False | True | 0.255 ± 0.016 | 0.0235 |
| k=1, ρ̂ floor=0.1 | 1 | 0.1 | 1.40 ± 0.04 | 1.47 ± 0.35 | 4.70 / 4.84 | 5.73 / 5.77 | 99.73 / 92.43 | 8.12 / 6.06 | 5.18 / 4.98 | 5.20 | 99.73 | False | False | 0.255 ± 0.015 | 0.0235 |
| k=1, ρ̂ floor=0.2 | 1 | 0.2 | 1.40 ± 0.03 | 1.50 ± 0.40 | 4.69 / 4.85 | 6.19 / 5.66 | 99.66 / 91.56 | 8.14 / 6.07 | 5.17 / 4.99 | 5.20 | 99.66 | False | False | 0.254 ± 0.016 | 0.0235 |
| k=2, ρ̂ floor=0.02 | 2 | 0.02 | 1.83 ± 0.07 | 1.75 ± 0.39 | 4.81 / 4.89 | 5.40 / 5.19 | 99.18 / 91.24 | 8.14 / 6.07 | 5.19 / 5.00 | 5.20 | 99.18 | False | False | 0.509 ± 0.028 | 0.047 |
| k=2, ρ̂ floor=0.1 | 2 | 0.1 | 1.83 ± 0.08 | 1.74 ± 0.40 | 4.80 / 4.88 | 5.43 / 5.12 | 98.91 / 90.07 | 8.14 / 6.06 | 5.18 / 4.99 | 5.20 | 98.91 | False | False | 0.508 ± 0.026 | 0.047 |
| k=2, ρ̂ floor=0.2 | 2 | 0.2 | 1.83 ± 0.06 | 1.75 ± 0.39 | 4.81 / 4.89 | 5.38 / 5.10 | 98.91 / 85.85 | 8.14 / 6.07 | 5.18 / 4.99 | 5.20 | 98.91 | False | False | 0.508 ± 0.026 | 0.047 |
| k=4, ρ̂ floor=0.02 | 4 | 0.02 | 2.74 ± 0.10 | 2.47 ± 0.43 | 4.95 / 4.93 | 5.20 / 5.04 | 78.40 / 26.20 | 8.07 / 6.00 | 5.19 / 5.00 | 5.20 | 78.4 | False | False | 1.015 ± 0.050 | 0.094 |
| k=4, ρ̂ floor=0.1 | 4 | 0.1 | 2.74 ± 0.11 | 2.46 ± 0.43 | 4.96 / 4.92 | 5.22 / 5.03 | 83.81 / 23.21 | 8.08 / 6.00 | 5.18 / 5.00 | 5.20 | 83.81 | False | False | 1.014 ± 0.049 | 0.094 |
| k=4, ρ̂ floor=0.2 | 4 | 0.2 | 2.74 ± 0.12 | 2.46 ± 0.43 | 4.96 / 4.94 | 5.24 / 5.04 | 77.32 / 37.33 | 8.05 / 6.01 | 5.19 / 4.99 | 5.20 | 77.32 | False | False | 1.013 ± 0.047 | 0.094 |
| k=8, ρ̂ floor=0.02 | 8 | 0.02 | 4.58 ± 0.23 | 4.01 ± 0.58 | 5.11 / 4.97 | 5.16 / 4.98 | 5.86 / 5.28 | 7.94 / 5.90 | 5.20 / 5.00 | 5.20 | 5.86 | True | False | 2.022 ± 0.089 | 0.188 |
| k=8, ρ̂ floor=0.1 | 8 | 0.1 | 4.58 ± 0.21 | 4.01 ± 0.56 | 5.09 / 4.97 | 5.15 / 4.99 | 5.90 / 5.31 | 7.93 / 5.90 | 5.20 / 4.99 | 5.20 | 5.9 | True | False | 2.019 ± 0.089 | 0.188 |
| k=8, ρ̂ floor=0.2 | 8 | 0.2 | 4.59 ± 0.21 | 4.00 ± 0.58 | 5.10 / 4.98 | 5.16 / 5.00 | 5.97 / 5.24 | 7.92 / 5.91 | 5.20 / 4.99 | 5.20 | 5.97 | True | False | 2.019 ± 0.085 | 0.188 |
