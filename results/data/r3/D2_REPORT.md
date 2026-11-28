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


# D2b: probes at the real network's share — k is chosen here

probe_size × 0.093 (simulated probe share ≈ the real network's 0.024 % per unit of k). Same rule as D2, against the base at the same probe share; tuning seeds 1000–1002, consensus guards. Efficiency: excess against the joint optimum (guard, middle and exit all optimised) first, the current metric (optimum given guard load) second.

**Choice: k=2, ρ̂ floor=0.02, real probe share.** NO setting holds the attacker at its capacity share for every f within the cost limit; fallback rule applied.

k = 8 cost when scaled: static +0.20 pp, drop +0.35 pp -> within 0.5 pp; grouped median-of-means not needed.

| setting | k | static σ=0.67, joint (%) | drop 30–60, joint (%) | p90 RTT h3–4 (s) | RTT > 25 s h3–4 (%) | overloaded relays / seed | static σ=0.67, current (%) | drop 30–60, current (%) | static cost vs base (pp) | drop cost vs base (pp) | favour f=0.2 mid/exit (%) | favour f=0.5 mid/exit (%) | favour f=0.8 mid/exit (%) | geo +50 ms mid/exit (%) | attacker capacity (%) | worst favour share (%) | holds | cost ok | probe share sim (%) | probe share real (%) |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| c-cp median (base), real probe share | 1 | 7.57 ± 8.30 | 31.91 ± 56.30 | 31.57 ± 0.00 | 21.83 ± 9.99 | 19.7 ± 11.2 | 1.06 ± 0.04 | 0.97 ± 0.35 | 0.0 | 0.0 | 4.67 / 4.86 | 26.63 / 38.05 | 99.31 / 89.16 | 8.20 / 6.10 | 5.20 | 99.31 | False | True | 0.024 ± 0.001 | 0.0235 |
| k=1, ρ̂ floor=0.02, real probe share | 1 | 7.50 ± 8.28 | 32.13 ± 56.47 | 31.57 ± 0.00 | 21.83 ± 9.99 | 19.7 ± 11.2 | 0.99 ± 0.03 | 1.13 ± 0.29 | -0.07 | 0.16 | 4.72 / 4.86 | 6.11 / 5.80 | 99.80 / 94.28 | 8.14 / 6.07 | 5.20 | 99.8 | False | True | 0.024 ± 0.001 | 0.0235 |
| k=2, ρ̂ floor=0.02, real probe share | 2 | 7.52 ± 8.27 | 32.10 ± 56.43 | 31.57 ± 0.00 | 21.83 ± 9.99 | 19.7 ± 11.2 | 1.00 ± 0.04 | 1.11 ± 0.31 | -0.05 | 0.14 | 4.80 / 4.88 | 5.28 / 5.13 | 99.04 / 88.32 | 8.14 / 6.09 | 5.20 | 99.04 | False | True | 0.047 ± 0.003 | 0.047 |
| k=4, ρ̂ floor=0.02, real probe share | 4 | 7.60 ± 8.27 | 32.18 ± 56.52 | 31.57 ± 0.00 | 21.83 ± 9.99 | 19.7 ± 11.2 | 1.08 ± 0.04 | 1.17 ± 0.27 | 0.02 | 0.2 | 4.95 / 4.92 | 5.20 / 5.03 | 83.14 / 37.75 | 8.07 / 6.06 | 5.20 | 83.14 | False | False | 0.095 ± 0.005 | 0.094 |
| k=8, ρ̂ floor=0.02, real probe share | 8 | 7.78 ± 8.27 | 32.37 ± 56.63 | 31.57 ± 0.00 | 21.83 ± 9.99 | 19.7 ± 11.2 | 1.26 ± 0.05 | 1.32 ± 0.25 | 0.2 | 0.35 | 5.09 / 4.97 | 5.15 / 5.01 | 5.93 / 5.27 | 8.01 / 6.02 | 5.20 | 5.93 | True | False | 0.189 ± 0.009 | 0.188 |


## Costs of k (current metric, vs the base at the same probe share), unscaled (D2) and scaled (D2b)

| k | unscaled: static cost (pp) | unscaled: drop cost (pp) | scaled: static cost (pp) | scaled: drop cost (pp) | probe share real (%) |
|---|---|---|---|---|---|
| 1.0 | -0.07 | 0.2 | -0.07 | 0.16 | 0.0235 |
| 2.0 | 0.36 | 0.49 | -0.05 | 0.14 | 0.047 |
| 4.0 | 1.27 | 1.21 | 0.02 | 0.2 | 0.094 |
| 8.0 | 3.11 | 2.75 | 0.2 | 0.35 | 0.188 |


**Decision after D2b (user):** D6 uses **k = 8**, not the rule's fallback k = 2. This is a deviation from the pre-registered 0.2 pp cost limit:
- **Why k = 8:** it is the only setting that holds favour-new at f = 0.8. The attacker gets 5.9 % / 5.3 % of middle / exit choices, against 5.2 % capacity.
- **Cost, scaled to the real network's probe share:** +0.20 pp static and +0.35 pp after the drop. That is above the 0.2 pp limit but within the 0.5 pp threshold the user set for the grouped test, so grouped median-of-means (D2c) is not run.
- **Probe load:** 0.19 % of real-network traffic.
- **What the rule picked:** k = 2. It holds f = 0.5 but not f = 0.8 (99 % / 88 %).
