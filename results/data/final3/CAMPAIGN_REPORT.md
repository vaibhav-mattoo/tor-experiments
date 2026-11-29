# Final campaign (central curve: Shadow's smooth spline)

FINAL = `ours_c1` + `{'probe_timing': 'lifetime', 'committee_probe': True, 'cp_budget': 1000, 'committee_size': 100, 'ref_theta_guard': 0.25, 'ref_theta_middle': 0.25, 'aggregate_rule': 'median', 'ref_period': 15, 'loss': 'logutil', 'eta': 0.5, 'mom_k': 8, 'rho_floor': 0.02, 'probe_size': 0.003399604743083004, 'guard_period': 360, 'guard_warm': 2160, 'guard_rule': 'avg_ref', 'cover_r': 15, 'ref_clip': True, 'share_floor': True, 'reading': 'pathmin', 'pm_E': 6, 'pm_leg_only': True, 'logdelay': True, 'cap_mode': 'speedtest', 'cap_sync': True, 'cap_theta': 0.7, 'cap_period_rounds': 8640, 'cap_err': 0.056, 'cap_avg_n': 1}`

Selection: A6b ({'A6+a (gate)': {'static': False, 'switching': True, 'recovery_abs': True, 'attacks': False}, 'A6+b (multiplicative decrease)': {'static': False, 'switching': False, 'recovery_abs': False, 'attacks': False}, 'A6+a+b': {'static': False, 'switching': False, 'recovery_abs': False, 'attacks': False}}) and A6 ({'static': False, 'switching': True, 'recovery_abs': False, 'attacks': False}) not adopted; A5 cap adopted: cap θ=0.7, daily

DELAY-ONLY = `{'probe_timing': 'lifetime', 'committee_probe': True, 'cp_budget': 1000, 'committee_size': 100, 'ref_theta_guard': 0.25, 'ref_theta_middle': 0.25, 'aggregate_rule': 'median', 'ref_period': 15, 'loss': 'logutil', 'eta': 0.5, 'mom_k': 8, 'rho_floor': 0.02, 'probe_size': 0.003399604743083004, 'guard_period': 360, 'guard_warm': 2160, 'guard_rule': 'avg_ref', 'cover_r': 15, 'ref_clip': True, 'share_floor': True, 'reading': 'pathmin', 'pm_E': 6, 'pm_leg_only': True, 'logdelay': True}`

Baselines rerun with the central curve. FlashFlow seed 3000 static σ = 0.67: excess series identical with and without the curve. Joint (quadratic) excess first, then tails, then delay excess D/D* − 1, then the old metric.


## F1 Efficiency vs σ (10 seeds)

Ours: hours 6–8 after the 6-h warm-up; baselines: hours 3–4 of 4 h.

| scheme | condition | excess, joint (%) | RTT > 25 s (%) | p90 RTT (s) | mean RTT (s) | excess, delay (%) | excess, old (%) | FINAL − scheme, joint |
|---|---|---|---|---|---|---|---|---|
| Ours (FINAL) | σ=0 | 6.04 ± 0.16 | 0.000 ± 0.000 | 0.293 ± 0.000 | 0.188 ± 0.001 | 15.43 ± 0.57 | 6.04 ± 0.16 |  |
| Ours (FINAL) | σ=0.25 | 6.83 ± 0.22 | 0.000 ± 0.000 | 0.293 ± 0.000 | 0.191 ± 0.001 | 19.90 ± 1.16 | 6.83 ± 0.22 |  |
| Ours (FINAL) | σ=0.5 | 8.57 ± 0.25 | 0.000 ± 0.000 | 0.304 ± 0.000 | 0.207 ± 0.003 | 34.41 ± 1.89 | 8.57 ± 0.25 |  |
| Ours (FINAL) | σ=0.67 | 8.70 ± 0.21 | 0.000 ± 0.000 | 0.306 ± 0.003 | 0.212 ± 0.004 | 37.65 ± 2.24 | 8.70 ± 0.21 |  |
| Ours (DELAY-ONLY) | σ=0 | 5.99 ± 0.14 | 0.000 ± 0.000 | 0.292 ± 0.002 | 0.188 ± 0.000 | 15.27 ± 0.45 | 5.99 ± 0.14 | +0.05 pp, p = 0.384 |
| Ours (DELAY-ONLY) | σ=0.25 | 6.92 ± 0.26 | 0.000 ± 0.000 | 0.293 ± 0.000 | 0.193 ± 0.002 | 20.89 ± 1.43 | 6.91 ± 0.26 | -0.09 pp, p = 0.187 |
| Ours (DELAY-ONLY) | σ=0.5 | 8.94 ± 0.20 | 0.000 ± 0.000 | 0.306 ± 0.003 | 0.212 ± 0.004 | 37.18 ± 1.84 | 8.89 ± 0.19 | -0.37 pp, p = 0.001 |
| Ours (DELAY-ONLY) | σ=0.67 | 9.16 ± 0.15 | 0.001 ± 0.001 | 0.314 ± 0.004 | 0.222 ± 0.004 | 41.92 ± 1.64 | 9.08 ± 0.14 | -0.46 pp, p = 0.000 |
| FlashFlow (24 h, all at once) | σ=0 | 1.43 ± 0.02 | 0.116 ± 0.108 | 0.293 ± 0.000 | 0.229 ± 0.031 | 12.19 ± 0.35 | 1.43 ± 0.02 | +4.61 pp, p = 0.000 |
| FlashFlow (24 h, all at once) | σ=0.25 | 1.43 ± 0.02 | 0.116 ± 0.108 | 0.293 ± 0.000 | 0.229 ± 0.031 | 12.19 ± 0.35 | 1.43 ± 0.02 | +5.40 pp, p = 0.000 |
| FlashFlow (24 h, all at once) | σ=0.5 | 1.43 ± 0.02 | 0.116 ± 0.108 | 0.293 ± 0.000 | 0.229 ± 0.031 | 12.19 ± 0.35 | 1.43 ± 0.02 | +7.14 pp, p = 0.000 |
| FlashFlow (24 h, all at once) | σ=0.67 | 1.43 ± 0.02 | 0.116 ± 0.108 | 0.293 ± 0.000 | 0.229 ± 0.031 | 12.19 ± 0.35 | 1.43 ± 0.02 | +7.27 pp, p = 0.000 |
| FlashFlow (hourly, staggered) | σ=0 | 1.40 ± 0.02 | 0.072 ± 0.066 | 0.293 ± 0.000 | 0.219 ± 0.024 | 11.48 ± 0.47 | 1.40 ± 0.02 | +4.64 pp, p = 0.000 |
| FlashFlow (hourly, staggered) | σ=0.25 | 1.40 ± 0.02 | 0.072 ± 0.066 | 0.293 ± 0.000 | 0.219 ± 0.024 | 11.48 ± 0.47 | 1.40 ± 0.02 | +5.43 pp, p = 0.000 |
| FlashFlow (hourly, staggered) | σ=0.5 | 1.40 ± 0.02 | 0.072 ± 0.066 | 0.293 ± 0.000 | 0.219 ± 0.024 | 11.48 ± 0.47 | 1.40 ± 0.02 | +7.17 pp, p = 0.000 |
| FlashFlow (hourly, staggered) | σ=0.67 | 1.40 ± 0.02 | 0.072 ± 0.066 | 0.293 ± 0.000 | 0.219 ± 0.024 | 11.48 ± 0.47 | 1.40 ± 0.02 | +7.30 pp, p = 0.000 |
| PeerFlow | σ=0 | 1.10 ± 0.01 | 0.045 ± 0.067 | 0.290 ± 0.004 | 0.204 ± 0.020 | 8.20 ± 0.26 | 1.10 ± 0.01 | +4.94 pp, p = 0.000 |
| PeerFlow | σ=0.25 | 1.18 ± 0.03 | 0.029 ± 0.061 | 0.291 ± 0.003 | 0.202 ± 0.018 | 8.63 ± 0.24 | 1.18 ± 0.03 | +5.65 pp, p = 0.000 |
| PeerFlow | σ=0.5 | 2.44 ± 0.17 | 0.045 ± 0.064 | 0.293 ± 0.000 | 0.213 ± 0.026 | 12.72 ± 0.54 | 2.44 ± 0.17 | +6.13 pp, p = 0.000 |
| PeerFlow | σ=0.67 | 4.37 ± 0.30 | 0.189 ± 0.144 | 0.299 ± 0.004 | 0.274 ± 0.052 | 20.96 ± 1.09 | 4.37 ± 0.30 | +4.34 pp, p = 0.000 |
| Tor (sbws, 5-day averaging) | σ=0 | 7.16 ± 0.17 | 12.608 ± 2.310 | 25.185 ± 7.239 | 4.677 ± 0.861 | 82.66 ± 6.70 | 7.15 ± 0.17 | -1.11 pp, p = 0.000 |
| Tor (sbws, 5-day averaging) | σ=0.25 | 18.12 ± 1.98 | 45.644 ± 2.278 | 39.409 ± 8.381 | 17.279 ± 0.957 | 369.36 ± 50.89 | 16.93 ± 1.52 | -11.29 pp, p = 0.000 |
| Tor (sbws, 5-day averaging) | σ=0.5 | 28.47 ± 2.31 | 58.659 ± 1.191 | 59.471 ± 0.000 | 23.624 ± 0.647 | 612.11 ± 57.88 | 26.00 ± 1.78 | -19.90 pp, p = 0.000 |
| Tor (sbws, 5-day averaging) | σ=0.67 | 33.19 ± 2.68 | 64.429 ± 2.346 | 59.471 ± 0.000 | 26.772 ± 1.332 | 714.07 ± 67.52 | 29.95 ± 1.90 | -24.49 pp, p = 0.000 |
| Tor (fixed weights) | σ=0 | 2.88 ± 0.11 | 2.435 ± 0.798 | 0.345 ± 0.026 | 1.057 ± 0.279 | 36.14 ± 2.99 | 2.87 ± 0.11 | +3.16 pp, p = 0.000 |
| Tor (fixed weights) | σ=0.25 | 9.18 ± 0.49 | 32.710 ± 2.849 | 30.481 ± 0.000 | 11.994 ± 1.167 | 178.03 ± 13.66 | 9.02 ± 0.46 | -2.35 pp, p = 0.000 |
| Tor (fixed weights) | σ=0.5 | 31.07 ± 2.26 | 69.444 ± 2.292 | 59.471 ± 0.000 | 30.275 ± 1.428 | 695.80 ± 57.21 | 28.57 ± 1.96 | -22.50 pp, p = 0.000 |
| Tor (fixed weights) | σ=0.67 | 58.38 ± 5.37 | 80.991 ± 1.749 | 60.330 ± 1.079 | 38.964 ± 1.524 | 1327.34 ± 128.88 | 50.32 ± 4.30 | -49.68 pp, p = 0.000 |


## F2 Aligned hourly switching and capacity drop (10 seeds; guards fixed in the measurement phase)

Recovery: minutes until the 1-min excess stays within 1.5× its mean over the 30 min before the drop.

| scheme | condition | excess, joint (%) | RTT > 25 s (%) | p90 RTT (s) | mean RTT (s) | excess, delay (%) | excess, old (%) | recovery joint / old (min) [seeds] | FINAL − scheme, joint |
|---|---|---|---|---|---|---|---|---|---|
| Ours (FINAL) | switch | 16.09 ± 1.09 | 9.174 ± 1.858 | 12.683 ± 10.960 | 3.334 ± 0.588 | 117.29 ± 23.75 | 13.75 ± 0.95 |  |  |
| Ours (FINAL) | drop | 14.92 ± 0.29 | 30.306 ± 0.581 | 34.237 ± 0.419 | 13.942 ± 0.247 | 314.71 ± 6.03 | 3.52 ± 0.05 | R-rel – [0/10]; R-abs – [0/10] / R-rel 8.00 ± 0.00 [10/10]; R-abs 8.00 ± 0.00 [10/10] |  |
| Ours (DELAY-ONLY) | switch | 16.23 ± 1.03 | 8.547 ± 1.591 | 11.139 ± 10.253 | 3.148 ± 0.500 | 107.92 ± 21.37 | 13.89 ± 0.96 |  | -0.15 pp, p = 0.111 |
| Ours (DELAY-ONLY) | drop | 14.65 ± 0.30 | 33.943 ± 2.238 | 37.071 ± 1.869 | 15.954 ± 1.178 | 307.78 ± 5.69 | 3.61 ± 0.17 | R-rel 36.00 [1/10]; R-abs 36.00 [1/10] / R-rel 8.00 ± 0.00 [10/10]; R-abs 8.00 ± 0.00 [10/10] | +0.27 pp, p = 0.069 |
| FlashFlow (24 h, all at once) | switch | 23.80 ± 1.75 | 31.817 ± 1.909 | 30.481 ± 0.000 | 11.366 ± 0.748 | 360.56 ± 27.14 | 21.61 ± 1.74 |  | -7.72 pp, p = 0.000 |
| FlashFlow (24 h, all at once) | drop | 62.10 ± 0.89 | 57.689 ± 0.305 | 59.471 ± 0.000 | 22.668 ± 0.165 | 1187.92 ± 15.62 | 47.56 ± 0.48 | R-rel – [0/10]; R-abs – [0/10] / R-rel – [0/10]; R-abs – [0/10] | -47.18 pp, p = 0.000 |
| FlashFlow (hourly, staggered) | switch | 20.68 ± 1.43 | 26.579 ± 1.397 | 30.481 ± 0.000 | 9.343 ± 0.514 | 318.18 ± 27.02 | 18.54 ± 1.33 |  | -4.59 pp, p = 0.000 |
| FlashFlow (hourly, staggered) | drop | 48.86 ± 1.36 | 34.154 ± 0.321 | 30.481 ± 0.000 | 17.906 ± 0.501 | 938.31 ± 25.53 | 35.51 ± 1.39 | R-rel – [0/10]; R-abs – [0/10] / R-rel – [0/10]; R-abs – [0/10] | -33.94 pp, p = 0.000 |
| PeerFlow | switch | 67.25 ± 5.60 | 69.630 ± 1.387 | 59.471 ± 0.000 | 30.719 ± 0.825 | 1248.98 ± 140.60 | 49.97 ± 2.47 |  | -51.17 pp, p = 0.000 |
| PeerFlow | drop | 91.26 ± 8.92 | 75.848 ± 1.683 | 59.471 ± 0.000 | 34.006 ± 1.082 | 1618.09 ± 138.56 | 58.57 ± 1.66 | R-rel 46.25 ± 73.99 [4/10]; R-abs 46.25 ± 73.99 [4/10] / R-rel 35.00 ± 27.15 [10/10]; R-abs 35.00 ± 27.15 [10/10] | -76.34 pp, p = 0.000 |
| Tor (sbws, 5-day averaging) | switch | 82.51 ± 7.33 | 78.165 ± 1.171 | 59.471 ± 0.000 | 36.538 ± 0.984 | 1550.76 ± 178.12 | 63.49 ± 4.38 |  | -66.43 pp, p = 0.000 |
| Tor (sbws, 5-day averaging) | drop | 62.48 ± 7.56 | 84.706 ± 1.231 | 86.967 ± 7.049 | 51.124 ± 1.490 | 1124.69 ± 120.17 | 34.75 ± 2.67 | R-rel 53.00 ± 36.48 [10/10]; R-abs 53.00 ± 36.48 [10/10] / R-rel 23.00 ± 0.00 [10/10]; R-abs 23.00 ± 0.00 [10/10] | -47.57 pp, p = 0.000 |
| Tor (fixed weights) | switch | 88.74 ± 10.18 | 80.078 ± 1.835 | 59.897 ± 0.642 | 38.333 ± 1.561 | 1721.80 ± 251.76 | 68.03 ± 5.05 |  | -72.65 pp, p = 0.000 |
| Tor (fixed weights) | drop | 76.70 ± 6.82 | 91.444 ± 0.464 | 90.707 ± 0.000 | 50.897 ± 0.996 | 1400.93 ± 110.51 | 46.11 ± 4.48 | R-rel 23.00 ± 0.00 [7/10]; R-abs 23.00 ± 0.00 [7/10] / R-rel 23.00 ± 0.00 [10/10]; R-abs 23.00 ± 0.00 [10/10] | -61.79 pp, p = 0.000 |


## Headline (main.tex Table 1 layout)

|  | Ours (FINAL) | Ours (DELAY-ONLY) | FlashFlow (24 h, all at once) | FlashFlow (hourly, staggered) | PeerFlow | Tor (sbws, 5-day averaging) | Tor (fixed weights) |
|---|---|---|---|---|---|---|---|
| Static, σ=0.67 (joint) | 8.70 ± 0.21 | 9.16 ± 0.15 | 1.43 ± 0.02 | 1.40 ± 0.02 | 4.37 ± 0.30 | 33.19 ± 2.68 | 58.38 ± 5.37 |
| Circuits slower than 25 s (static) | 0.000 ± 0.000 | 0.001 ± 0.001 | 0.116 ± 0.108 | 0.072 ± 0.066 | 0.189 ± 0.144 | 64.429 ± 2.346 | 80.991 ± 1.749 |
| Delay excess, static | 37.65 ± 2.24 | 41.92 ± 1.64 | 12.19 ± 0.35 | 11.48 ± 0.47 | 20.96 ± 1.09 | 714.07 ± 67.52 | 1327.34 ± 128.88 |
| Hourly capacity changes (joint) | 16.09 ± 1.09 | 16.23 ± 1.03 | 23.80 ± 1.75 | 20.68 ± 1.43 | 67.25 ± 5.60 | 82.51 ± 7.33 | 88.74 ± 10.18 |
| 30–60 min after a drop, guards fixed (joint) | 14.92 ± 0.29 | 14.65 ± 0.30 | 62.10 ± 0.89 | 48.86 ± 1.36 | 91.26 ± 8.92 | 62.48 ± 7.56 | 76.70 ± 6.82 |
| 30–60 min after a drop (old metric) | 3.52 ± 0.05 | 3.61 ± 0.17 | 47.56 ± 0.48 | 35.51 ± 1.39 | 58.57 ± 1.66 | 34.75 ± 2.67 | 46.11 ± 4.48 |
| Recovery after the drop, old metric (min) [seeds] | R-rel 8.00 ± 0.00 [10/10]; R-abs 8.00 ± 0.00 [10/10] | R-rel 8.00 ± 0.00 [10/10]; R-abs 8.00 ± 0.00 [10/10] | R-rel – [0/10]; R-abs – [0/10] | R-rel – [0/10]; R-abs – [0/10] | R-rel 35.00 ± 27.15 [10/10]; R-abs 35.00 ± 27.15 [10/10] | R-rel 23.00 ± 0.00 [10/10]; R-abs 23.00 ± 0.00 [10/10] | R-rel 23.00 ± 0.00 [10/10]; R-abs 23.00 ± 0.00 [10/10] |
| Recovery after the drop, joint (min) [seeds] | R-rel – [0/10]; R-abs – [0/10] | R-rel 36.00 [1/10]; R-abs 36.00 [1/10] | R-rel – [0/10]; R-abs – [0/10] | R-rel – [0/10]; R-abs – [0/10] | R-rel 46.25 ± 73.99 [4/10]; R-abs 46.25 ± 73.99 [4/10] | R-rel 53.00 ± 36.48 [10/10]; R-abs 53.00 ± 36.48 [10/10] | R-rel 23.00 ± 0.00 [7/10]; R-abs 23.00 ± 0.00 [7/10] |
| Attacker share, MirageFlow n=20 | – | – | 50.52 ± 1.56 | – | – | 46.16 ± 7.20 | – |


## F4 Capture (10 seeds; 6 h after the warm-up)

| strategy | seeds | accomplices' share (%) | accomplices' capacity (%) | excess, joint (%) | excess, delay (%) | excess, old (%) | honest-majority failures (% of updates), max over seeds | movement bound: updates over e^θp / updates |
|---|---|---|---|---|---|---|---|---|
| honest | 10 | 9.90 ± 0.39 | 9.94 | 8.52 ± 0.17 | 33.79 ± 1.82 | 8.52 ± 0.17 | 0.00 | 171/5760 |
| persistent | 1 | 11.79 | 10.18 | 9.44 | 42.64 | 9.44 | 0.89 | 156/576 |
| bait-and-switch | 0 | – | – | – |  | – |  | – |
| extreme β=0.2 | 0 | – | – | – |  | – |  | – |
| extreme β=0.3 | 0 | – | – | – |  | – |  | – |


## F5 RTT distribution vs FlashFlow (24 h) and Tor fixed weights (paired, 10 seeds)

| condition | vs | p50 Ours / flashflow (s) | p50 diff | p90 Ours / flashflow (s) | p90 diff | p99 Ours / flashflow (s) | p99 diff | RTT > 25 s Ours / other (%) | > 25 s diff | p50 Ours / vanilla (s) | p90 Ours / vanilla (s) | p99 Ours / vanilla (s) |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| σ=0.67 | FlashFlow (24 h, all at once) | 0.191 ± 0.002 / 0.179 ± 0.000 | +11.7 ms, p = 0.000 | 0.306 ± 0.003 / 0.293 ± 0.000 | +12.7 ms, p = 0.000 | 0.894 ± 0.096 / 0.447 ± 0.021 | +447.5 ms, p = 0.000 | 0.000 ± 0.000 / 0.116 ± 0.108 | -0.116 pp, p = 0.038 | nan | nan | nan |
| σ=0.67 | Tor (fixed weights) | nan | -30289.9 ms, p = 0.000 | nan | -60024.4 ms, p = 0.000 | nan | -89812.4 ms, p = 0.000 | 0.000 ± 0.000 / 80.991 ± 1.749 | -80.991 pp, p = 0.000 | 0.191 ± 0.002 / 30.481 ± 0.000 | 0.306 ± 0.003 / 60.330 ± 1.079 | 0.894 ± 0.096 / 90.707 ± 0.000 |
| switch | FlashFlow (24 h, all at once) | 0.199 ± 0.004 / 0.240 ± 0.006 | -41.6 ms, p = 0.000 | 12.683 ± 10.960 / 30.481 ± 0.000 | -17797.4 ms, p = 0.005 | 30.481 ± 0.000 / 59.471 ± 0.000 | -28990.1 ms, p = 0.000 | 9.174 ± 1.858 / 31.817 ± 1.909 | -22.642 pp, p = 0.000 | nan | nan | nan |
| switch | Tor (fixed weights) | nan | -30282.3 ms, p = 0.000 | nan | -47213.4 ms, p = 0.000 | nan | -60225.7 ms, p = 0.000 | 9.174 ± 1.858 / 80.078 ± 1.835 | -70.904 pp, p = 0.000 | 0.199 ± 0.004 / 30.481 ± 0.000 | 12.683 ± 10.960 / 59.897 ± 0.642 | 30.481 ± 0.000 / 90.707 ± 0.000 |


## F6 Guard guessing (σ = 0.67)

| linked circuits | guard guessed, Ours (%) | Tor fixed weights (%) |
|---|---|---|
| 200 | 3.60 ± 0.85 | 3.64 |
| 1000 | 3.60 ± 0.85 | 3.64 |


## F3 12-h aligned hourly switching (5 seeds)

|  |
|


## F7 Gaming (5 seeds; attacker 5 % of relays; favour probes false-alarm 0.1)

| attack | window | middle share (%) | exit share (%) | max ratio to fair share | excess, joint (%) | attacker capacity (%) |
|---|---|---|---|---|---|---|
| drop φ=0.2 | hours 6–8 | – | – | nan | – | – |
| drop φ=0.5 | hours 6–8 | – | – | nan | – | – |
| selective DoS | hours 6–8 | – | – | nan | – | – |
| favour-new f=0.5 | hours 6–8 | – | – | nan | – | – |
| favour-new f=0.8 | hours 6–8 | – | – | nan | – | – |
| favour probes a=0.8 | hours 6–8 | – | – | nan | – | – |
| favour probes a=0.9 | hours 6–8 | – | – | nan | – | – |
| favour probes a=0.95 | hours 6–8 | – | – | nan | – | – |
| favour probes a=0.99 | hours 6–8 | – | – | nan | – | – |
| geo spoof +50 ms | hours 6–8 | – | – | nan | – | – |
| baseline inflation +150 ms (first 2 h) | hours 2–8 | – | – | nan | – | – |
| MirageFlow n=20 + favour probes a=0.95 | hours 6–8 | – | – | nan | – | – |
| favour tests | hours 6–8 | – | – | nan | – | – |
| none (fair share) | hours 6–8 | – | – | nan | – | – |


## F8 MirageFlow (5 seeds)

| cluster n | scheme | attacker share (%) | middle / exit (%) | attacker capacity (%) |
|---|---|---|---|---|
| 5 | Ours (FINAL) | – | – / – | – |
| 5 | FlashFlow (24 h), own guards | 20.35 ± 1.01 | 20.15 ± 1.53 / 20.54 ± 1.31 | 4.92 |
| 5 | Tor (sbws, 5-day), own guards | 17.82 ± 2.84 | 17.69 ± 3.48 / 17.95 ± 2.49 | 4.92 |
| 20 | Ours (FINAL) | – | – / – | – |
| 20 | FlashFlow (24 h), own guards | 50.52 ± 1.56 | 50.21 ± 2.32 / 50.83 ± 2.00 | 4.92 |
| 20 | Tor (sbws, 5-day), own guards | 46.16 ± 7.20 | 44.50 ± 6.66 / 47.81 ± 8.50 | 4.92 |


## S Sensitivity to the queue curve (FINAL and FlashFlow 24 h)

| curve | seeds | condition | FINAL joint (%) | FlashFlow 24 h joint (%) | FINAL / FlashFlow RTT > 25 s (%) | FINAL / FlashFlow delay (%) | FINAL recovery old [seeds] |
|---|---|---|---|---|---|---|---|
| smooth central (Shadow spline) | 10 | σ=0.67 | 8.70 ± 0.21 | 1.43 ± 0.02 | 0.000 ± 0.000 / 0.116 ± 0.108 | 37.65 ± 2.24 / 12.19 ± 0.35 |  |
| smooth central (Shadow spline) | 10 | switch | 16.09 ± 1.09 | 23.80 ± 1.75 | 9.174 ± 1.858 / 31.817 ± 1.909 | 117.29 ± 23.75 / 360.56 ± 27.14 |  |
| smooth central (Shadow spline) | 10 | drop | 14.92 ± 0.29 | 62.10 ± 0.89 | 30.306 ± 0.581 / 57.689 ± 0.305 | 314.71 ± 6.03 / 1187.92 ± 15.62 | R-rel 8.00 ± 0.00 [10/10]; R-abs 8.00 ± 0.00 [10/10] |
| isotonic (sensitivity) | 5 | σ=0.67 | – | – | – / – | – / – |  |
| isotonic (sensitivity) | 5 | switch | – | – | – / – | – / – |  |
| isotonic (sensitivity) | 5 | drop | – | – | – / – | – / – |  |
| band lower edge (low) | 5 | σ=0.67 | – | – | – / – | – / – |  |
| band lower edge (low) | 5 | switch | – | – | – / – | – / – |  |
| band lower edge (low) | 5 | drop | – | – | – / – | – / – |  |
| band upper edge (high) | 5 | σ=0.67 | – | – | – / – | – / – |  |
| band upper edge (high) | 5 | switch | – | – | – / – | – / – |  |
| band upper edge (high) | 5 | drop | – | – | – / – | – / – |  |


## F9 Ablation of FINAL (3 seeds)

'− coverage' also disables the share floor.

| arm | static joint (%) | static RTT > 25 s (%) | static delay / old (%) | drop joint / old (%) | recovery old (min) [seeds] |
|---|---|---|---|---|---|
| final | – | – | – / – | – / – |  |
| − leg-only reading (whole probe path) | – | – | – / – | – / – |  |
| − coordinate cap on the baseline | – | – | – / – | – / – |  |
| − step limit (band) | – | – | – / – | – / – |  |
| − median-of-means (k = 1) | – | – | – / – | – / – |  |
| − coverage | – | – | – / – | – / – |  |
| − logarithmic cost (delay loss, η = 10) | – | – | – / – | – / – |  |
| − committee-only probing (all relays probe) | – | – | – / – | – / – |  |
| − cap / anchoring (= DELAY-ONLY) | – | – | – / – | – / – |  |


## F10 Scaling (3 seeds)

| relays | condition | scheme | joint (%) | old (%) | recovery old [seeds] |
|---|---|---|---|---|---|
| 1500 | σ=0.67 | Ours (FINAL) | – | – |  |
| 1500 | σ=0.67 | FlashFlow (24 h) | 1.42 ± 0.03 | 1.42 ± 0.03 |  |
| 1500 | drop | Ours (FINAL) | – | – |  |
| 1500 | drop | FlashFlow (24 h) | 62.49 ± 1.32 | 48.08 ± 1.15 | R-rel – [0/3]; R-abs – [0/3] |
| 3000 | σ=0.67 | Ours (FINAL) | – | – |  |
| 3000 | σ=0.67 | FlashFlow (24 h) | 1.41 ± 0.06 | 1.41 ± 0.06 |  |
| 3000 | drop | Ours (FINAL) | – | – |  |
| 3000 | drop | FlashFlow (24 h) | 62.48 ± 0.12 | 47.92 ± 0.06 | R-rel – [0/3]; R-abs – [0/3] |


## Per-update movement bound (every FINAL run with step logs)

| item | runs | cap bound: violating updates / updates | max π̄/cap | movement bound |log(π̄'/π̄)| ≤ θp=0.25: updates over / updates | runs with any movement violation | max |log(π̄'/π̄)| |
|---|---|---|---|---|---|---|
| F1 | 40 | 0/15360 | 1.000000 | 219/15360 | 23/40 | 3.756 |
| F2 | 20 | 0/7680 | 1.000000 | 747/7680 | 20/20 | 3.756 |
| F4 | 11 | 0/6336 | 1.000000 | 327/6336 | 11/11 | 3.756 |


## A1 Interval regret vs the regret-of-the-reference lemma bound (comparator: best relay with ≥ 0.01 % of capacity)

| run | position | interval | intervals | regret per update | bound: KL + step + bias | KL / step / bias terms | intervals with regret > bound |
|---|---|---|---|---|---|---|---|
| static σ=0.67 | middle | 1 h | 10 | 2.488 | 5.661 | 3.169 / 0.0178 / 2.474 | 0 |
| static σ=0.67 | exit | 1 h | 10 | 2.555 | 2.840 | 0.282 / 0.0234 / 2.534 | 0 |
| static σ=0 | middle | 1 h | 10 | 2.155 | 5.363 | 3.205 / 0.0102 / 2.148 | 0 |
| static σ=0 | exit | 1 h | 10 | 2.307 | 2.690 | 0.379 / 0.0182 / 2.293 | 0 |
| drop | middle | 1 h | 10 | 2.678 | 3.054 | 0.433 / 0.0192 / 2.602 | 0 |
| drop | exit | 1 h | 10 | 2.424 | 2.775 | 0.369 / 0.0248 / 2.381 | 0 |


## A1 Equilibrium gap and utilisation spread

| run | equilibrium gap after warm-up (% of |Ψ*|) | utilisation spread (CV) |
|---|---|---|
| static σ=0.67 | 3.581 | 0.392 |
| static σ=0 | 2.743 | 0.397 |
| drop | 3.050 | 0.470 |


## A2 (analysis) Implied-loss bias

| run | position | mean |Eℓ̃ − ℓ| | share-weighted | attacked relays: mean (Eℓ̃ − ℓ) |
|---|---|---|---|---|
| static σ=0.67 | mid | 0.817 ± 0.027 | 0.287 ± 0.023 | – |
| static σ=0.67 | exit | 0.424 ± 0.020 | 0.183 ± 0.006 | – |


## A4 (analysis) Real-network costs

| quantity | value |
|---|---|
| probe share of relay-carried traffic (%) | 0.188 |
| speed / spare-capacity test share (%) | 0.0694 |
| agreement share (%) (200 members × 41.2 KB/s) | 0.0104 |
| total overhead (%) | 0.268 |
| probes sent per member (KB/s), middle / exit | 304.0 / 308.0 |
| probe traffic received per probed relay (KB/s), mean / max | 9.52 / 135.2 |
| agreement: KB/s per member / latency per 150-s period | 41.2 / 4.9 s (interactive consistency, 100 members per position; final2 A4) |
| client proof per circuit (Merkle leaf 64 B + path 448 B per hop; guard, middle, exit ×3 for the exit; 64-B signature) | 2.62 KB (6 cells) |
| real network: probe bytes / client bytes per (guard member, middle relay) pair per period, median (members by seats) | 0.024 |
| same, smallest seat-decile members | 2.780 |


## C7 Cold start from consensus weights (10 seeds)

| σ | metric | first 10 min (%) | measurement level (%) | time to within 1 pp (h) | stuck idle-looking relay-hours (h ≥ 2), total over seeds |
|---|---|---|---|---|---|
| 0 | joint | 3.75 | 6.04 | 1.88 | 16 |
| 0 | old | 3.74 | 6.04 | 1.90 | 16 |
| 0.67 | joint | 46.53 | 8.71 | 2.26 | 113 |
| 0.67 | old | 39.08 | 8.71 | 2.26 | 113 |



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



# PILOT REPORT (Phase 0; diagnostic only; tuning seeds 1000–1002, central curve, 654 relays)

Rule: Phase 0 (diagnostic only, tuning seeds 1000–1002, central curve, 654 relays): versions = round-6 final (delay-only); A4 arms η=0.5/k=16/logutil, η=1/k=16/logdelay, η=0.5/k=8/logdelay; A5 cap θ=0.7 daily (synchronised) on the round-6 final; A6 anchored on the round-6 final. Conditions: static σ = 0.67, aligned switching, drop, favour probes a = 0.99, MirageFlow n = 20 (+ passive for the fair share). Baselines: FlashFlow (24 h and hourly) and Tor fixed weights. Targets: static σ = 0.67 joint excess vs FlashFlow (24 h): green ≤ +0.3 pp, amber ≤ +2 pp, else red; aligned switching joint excess vs FlashFlow (hourly, staggered): green lower, amber within +1 pp, else red; recovery after the drop (old metric): green ≤ 20 min in all seeds, amber ≤ 45 min in all seeds, else red; share of circuits with RTT > 25 s, static σ = 0.67: green ≤ FlashFlow (24 h), amber ≤ 2× FlashFlow, else red; real-network overhead (probes + speed/spare tests + agreement, % of relay-carried bytes): green ≤ 0.3 %, amber ≤ 0.6 %, else red; favour probes a = 0.99 (false alarm 0.1): attacker share ÷ passive share, max over middle/exit: green ≤ 2×, amber ≤ 3×, else red; MirageFlow n = 20: attacker share ÷ passive share, max over middle/exit: green ≤ 2×, amber ≤ 3×, else red. The pilot does not replace any Phase-A rule.

Each cell: value vs reference, then the colour.

| version | static joint (%) vs FF24 | RTT > 25 s static (%) vs FF24 | delay excess static (%) | switching joint (%) vs FF hourly | recovery old (min), max over seeds | overhead (%) | favour probes a=0.99: mid / exit (%), max ratio | MirageFlow n=20: mid / exit (%), max ratio | greens |
|---|---|---|---|---|---|---|---|---|---|
| round-6 final (delay-only) | 9.41 ± 0.83 vs 1.39 (+8.01 pp): red | 0.003 vs 0.002: amber | 50.15 ± 12.58 | 19.99 ± 4.14 vs 20.19 (-0.20 pp): green | 8.0 [3/3]: green | 0.198 (probes 0.188, tests 0.000, agreement 0.0104): green | 68.94 / 63.26, 14.32×: red | 6.03 / 4.98, 1.25×: green | 4 |
| η=0.5, k=16, logutil | 9.34 ± 0.75 vs 1.39 (+7.95 pp): red | 0.003 vs 0.002: amber | 46.10 ± 9.10 | 19.92 ± 3.66 vs 20.19 (-0.27 pp): green | 10.0 [3/3]: green | 0.386 (probes 0.376, tests 0.000, agreement 0.0104): amber | 65.85 / 61.78, 13.60×: red | 5.83 / 4.91, 1.20×: green | 3 |
| η=1, k=16, logdelay | 9.27 ± 0.88 vs 1.39 (+7.88 pp): red | 0.000 vs 0.002: green | 45.11 ± 7.79 | 20.19 ± 3.25 vs 20.19 (+0.00 pp): amber | 8.0 [3/3]: green | 0.386 (probes 0.376, tests 0.000, agreement 0.0104): amber | 99.91 / 99.95, 20.82×: red | 5.75 / 4.89, 1.20×: green | 3 |
| η=0.5, k=8, logdelay | 8.77 ± 1.16 vs 1.39 (+7.38 pp): red | 0.000 vs 0.002: green | 40.17 ± 12.34 | 19.42 ± 3.36 vs 20.19 (-0.76 pp): green | 8.0 [3/3]: green | 0.198 (probes 0.188, tests 0.000, agreement 0.0104): green | 99.59 / 99.87, 20.24×: red | 5.85 / 4.98, 1.19×: green | 5 |
| A5 cap θ=0.7 daily (on round-6 final) | 8.99 ± 0.32 vs 1.39 (+7.60 pp): red | 0.000 vs 0.002: green | 46.30 ± 3.80 | 20.08 ± 3.73 vs 20.19 (-0.11 pp): green | 8.0 [3/3]: green | 0.268 (probes 0.188, tests 0.069, agreement 0.0104): green | 10.70 / 10.02, 2.20×: amber | 5.59 / 4.57, 1.15×: green | 5 |
| A6 anchored (on round-6 final) | 1.79 ± 0.04 vs 1.39 (+0.40 pp): amber | 0.000 vs 0.002: green | 6.55 ± 0.19 | 16.00 ± 3.80 vs 20.19 (-4.19 pp): green | nan [0/3]: red | 0.231 (probes 0.188, tests 0.033, agreement 0.0104): green | 5.93 / 5.99, 1.20×: green | 6.13 / 5.22, 1.15×: green | 5 |


Baselines (same seeds and curve):

| baseline | static joint / delay (%) | RTT > 25 s static (%) | switching joint (%) | drop recovery old [seeds] |
|---|---|---|---|---|
| FlashFlow (24 h, all at once) | 1.39 ± 0.09 / 11.15 ± 1.64 | 0.002 ± 0.002 | 22.94 ± 5.55 | – [0/3] |
| FlashFlow (hourly, staggered) | 1.38 ± 0.11 / 11.26 ± 2.51 | 0.066 ± 0.272 | 20.19 ± 6.07 | – [0/3] |
| Tor (fixed weights) | 68.19 ± 67.60 / 1545.39 ± 1580.64 | 82.389 ± 0.713 | 93.49 ± 67.03 | 15.33 ± 32.99 [3/3] |


**Most greens: a three-way tie at 5 of 7 — η=0.5/k=8/logdelay, A5 cap θ=0.7 daily, and A6 anchored.** (The script's tie-break listed A5; it is a tie.) A6 is the only version near the static target (+0.40 pp, amber; every other version is +7.4 to +8.0 pp, red) and the only one green on favour probes, but it fails recovery after the drop (0/3 seeds).



## Intervention item 1: drop excess in absolute terms

Ours: drop at 6 h 37 min; its runs end 83 min after the drop, so the second window is 60–83 min. Baselines: 4-h runs. Recovery: R-rel = registered rule (smoothed excess stays within 1.5× the 30-min pre-drop mean); R-abs = within max(1.5× pre-drop, pre-drop + 2 pp).

| version | old: pre-drop (30 min before) | old: 30–60 min | old: 60–83 min (run ends) | old: recovery | joint: pre-drop (30 min before) | joint: 30–60 min | joint: 60–83 min (run ends) | joint: recovery | old: 60–90 min | joint: 60–90 min |
|---|---|---|---|---|---|---|---|---|---|---|
| round-6 final (delay-only) | 9.47 ± 0.65 | 2.53 ± 0.36 | 2.31 ± 0.25 | R-rel 8.00 ± 0.00 [3/3]; R-abs 8.00 ± 0.00 [3/3] | 9.53 ± 0.72 | 13.67 ± 2.51 | 13.43 ± 2.61 | R-rel 26.50 ± 44.47 [2/3]; R-abs 26.50 ± 44.47 [2/3] |  |  |
| η=0.5, k=16, logutil | 9.37 ± 0.73 | 2.76 ± 0.84 | 2.45 ± 0.49 | R-rel 8.67 ± 2.87 [3/3]; R-abs 8.67 ± 2.87 [3/3] | 9.43 ± 0.70 | 13.76 ± 2.41 | 13.41 ± 2.76 | R-rel 28.00 ± 0.00 [2/3]; R-abs 28.00 ± 0.00 [2/3] |  |  |
| η=1, k=16, logdelay | 9.32 ± 0.94 | 3.85 ± 0.69 | 3.64 ± 0.64 | R-rel 8.00 ± 0.00 [3/3]; R-abs 8.00 ± 0.00 [3/3] | 9.38 ± 0.97 | 15.23 ± 1.23 | 14.99 ± 1.04 | R-rel 81.00 [1/3]; R-abs 81.00 [1/3] |  |  |
| η=0.5, k=8, logdelay | 8.82 ± 0.88 | 3.43 ± 0.53 | 3.27 ± 0.48 | R-rel 8.00 ± 0.00 [3/3]; R-abs 8.00 ± 0.00 [3/3] | 8.88 ± 1.03 | 14.65 ± 2.29 | 14.47 ± 2.33 | R-rel 57.00 [1/3]; R-abs 57.00 [1/3] |  |  |
| A5 cap θ=0.7 daily (on round-6 final) | 9.16 ± 0.34 | 2.74 ± 0.07 | 2.44 ± 0.08 | R-rel 8.00 ± 0.00 [3/3]; R-abs 8.00 ± 0.00 [3/3] | 9.16 ± 0.34 | 14.39 ± 1.56 | 14.05 ± 1.47 | R-rel 80.50 ± 6.35 [2/3]; R-abs 80.50 ± 6.35 [2/3] |  |  |
| A6 anchored (on round-6 final) | 1.78 ± 0.05 | 10.58 ± 1.33 | 8.44 ± 1.09 | R-rel – [0/3]; R-abs – [0/3] | 1.78 ± 0.04 | 21.22 ± 1.28 | 18.87 ± 1.00 | R-rel – [0/3]; R-abs – [0/3] |  |  |
| FlashFlow (24 h, all at once) | 1.39 ± 0.09 | 47.58 ± 1.53 |  | R-rel – [0/3]; R-abs – [0/3] | 1.39 ± 0.09 | 62.12 ± 1.77 |  | R-rel – [0/3]; R-abs – [0/3] | 47.63 ± 1.32 | 62.18 ± 1.53 |
| FlashFlow (hourly, staggered) | 1.39 ± 0.09 | 34.91 ± 6.34 |  | R-rel – [0/3]; R-abs – [0/3] | 1.39 ± 0.09 | 48.20 ± 6.85 |  | R-rel – [0/3]; R-abs – [0/3] | 27.88 ± 4.90 | 40.48 ± 5.27 |
| Tor (fixed weights) | 59.77 ± 58.72 | 49.27 ± 29.09 |  | R-rel 15.33 ± 32.99 [3/3]; R-abs 15.33 ± 32.99 [3/3] | 70.59 ± 76.67 | 96.80 ± 125.59 |  | R-rel 23.00 ± 0.00 [3/3]; R-abs 23.00 ± 0.00 [3/3] | 49.17 ± 29.16 | 96.67 ± 125.55 |


A6 vs the delay-only versions (absolute excess, 30–60 min):

- vs round-6 final (delay-only), old 30–60 min: A6 10.58 % vs 2.53 % → A6 HIGHER in absolute terms
- vs round-6 final (delay-only), joint 30–60 min: A6 21.22 % vs 13.67 % → A6 HIGHER in absolute terms
- vs η=0.5, k=16, logutil, old 30–60 min: A6 10.58 % vs 2.76 % → A6 HIGHER in absolute terms
- vs η=0.5, k=16, logutil, joint 30–60 min: A6 21.22 % vs 13.76 % → A6 HIGHER in absolute terms
- vs η=1, k=16, logdelay, old 30–60 min: A6 10.58 % vs 3.85 % → A6 HIGHER in absolute terms
- vs η=1, k=16, logdelay, joint 30–60 min: A6 21.22 % vs 15.23 % → A6 HIGHER in absolute terms
- vs η=0.5, k=8, logdelay, old 30–60 min: A6 10.58 % vs 3.43 % → A6 HIGHER in absolute terms
- vs η=0.5, k=8, logdelay, joint 30–60 min: A6 21.22 % vs 14.65 % → A6 HIGHER in absolute terms

## CHECKPOINT 2 — FINAL version's targets (Phase-A runs, tuning seeds)

FINAL = `{'probe_timing': 'lifetime', 'committee_probe': True, 'cp_budget': 1000, 'committee_size': 100, 'ref_theta_guard': 0.25, 'ref_theta_middle': 0.25, 'aggregate_rule': 'median', 'ref_period': 15, 'loss': 'logutil', 'eta': 0.5, 'mom_k': 8, 'rho_floor': 0.02, 'probe_size': 0.003399604743083004, 'guard_period': 360, 'guard_warm': 2160, 'guard_rule': 'avg_ref', 'cover_r': 15, 'ref_clip': True, 'share_floor': True, 'reading': 'pathmin', 'pm_E': 6, 'pm_leg_only': True, 'logdelay': True, 'cap_mode': 'speedtest', 'cap_sync': True, 'cap_theta': 0.7, 'cap_period_rounds': 8640, 'cap_err': 0.056, 'cap_avg_n': 1}`

| version | static joint (%) vs FF24 | RTT > 25 s static (%) vs FF24 | delay excess static (%) | switching joint (%) vs FF hourly | recovery old (min), max over seeds | overhead (%) | favour probes a=0.99: mid / exit (%), max ratio | MirageFlow n=20: mid / exit (%), max ratio | greens |
|---|---|---|---|---|---|---|---|---|---|
| FINAL: A4 + A5 cap | 8.44 ± 0.64 vs 1.39 (+7.05 pp): red | 0.009 vs 0.002: red | 37.18 ± 3.73 | 19.39 ± 2.90 vs 20.19 (-0.80 pp): green | 8.0 [3/3]: green | 0.268 (probes 0.188, tests 0.069, agreement 0.0104): green | 10.70 / 10.02, 2.19×: amber | 5.57 / 4.64, 1.14×: green | 4 |


## CHECKPOINT 3 — FINAL headline on report seeds 3000–3009 (95 % CIs), scored on the pilot targets

FINAL = `{'probe_timing': 'lifetime', 'committee_probe': True, 'cp_budget': 1000, 'committee_size': 100, 'ref_theta_guard': 0.25, 'ref_theta_middle': 0.25, 'aggregate_rule': 'median', 'ref_period': 15, 'loss': 'logutil', 'eta': 0.5, 'mom_k': 8, 'rho_floor': 0.02, 'probe_size': 0.003399604743083004, 'guard_period': 360, 'guard_warm': 2160, 'guard_rule': 'avg_ref', 'cover_r': 15, 'ref_clip': True, 'share_floor': True, 'reading': 'pathmin', 'pm_E': 6, 'pm_leg_only': True, 'logdelay': True, 'cap_mode': 'speedtest', 'cap_sync': True, 'cap_theta': 0.7, 'cap_period_rounds': 8640, 'cap_err': 0.056, 'cap_avg_n': 1}`

| scheme | condition | excess, joint (%) | RTT > 25 s (%) | p90 RTT (s) | mean RTT (s) | excess, delay (%) | excess, old (%) | recovery joint / old (min) [seeds] | FINAL − scheme, joint |
|---|---|---|---|---|---|---|---|---|---|
| Ours (FINAL) | σ=0.67 | 8.70 ± 0.21 | 0.000 ± 0.000 | 0.306 ± 0.003 | 0.212 ± 0.004 | 37.65 ± 2.24 | 8.70 ± 0.21 |  |  |
| Ours (FINAL) | switch | 16.09 ± 1.09 | 9.174 ± 1.858 | 12.683 ± 10.960 | 3.334 ± 0.588 | 117.29 ± 23.75 | 13.75 ± 0.95 |  |  |
| Ours (FINAL) | drop | 14.92 ± 0.29 | 30.306 ± 0.581 | 34.237 ± 0.419 | 13.942 ± 0.247 | 314.71 ± 6.03 | 3.52 ± 0.05 | R-rel – [0/10]; R-abs – [0/10] / R-rel 8.00 ± 0.00 [10/10]; R-abs 8.00 ± 0.00 [10/10] |  |
| Ours (DELAY-ONLY) | σ=0.67 | 9.16 ± 0.15 | 0.001 ± 0.001 | 0.314 ± 0.004 | 0.222 ± 0.004 | 41.92 ± 1.64 | 9.08 ± 0.14 |  | -0.46 pp, p = 0.000 |
| Ours (DELAY-ONLY) | switch | 16.23 ± 1.03 | 8.547 ± 1.591 | 11.139 ± 10.253 | 3.148 ± 0.500 | 107.92 ± 21.37 | 13.89 ± 0.96 |  | -0.15 pp, p = 0.111 |
| Ours (DELAY-ONLY) | drop | 14.65 ± 0.30 | 33.943 ± 2.238 | 37.071 ± 1.869 | 15.954 ± 1.178 | 307.78 ± 5.69 | 3.61 ± 0.17 | R-rel 36.00 [1/10]; R-abs 36.00 [1/10] / R-rel 8.00 ± 0.00 [10/10]; R-abs 8.00 ± 0.00 [10/10] | +0.27 pp, p = 0.069 |
| FlashFlow (24 h, all at once) | σ=0.67 | 1.43 ± 0.02 | 0.116 ± 0.108 | 0.293 ± 0.000 | 0.229 ± 0.031 | 12.19 ± 0.35 | 1.43 ± 0.02 |  | +7.27 pp, p = 0.000 |
| FlashFlow (24 h, all at once) | switch | 23.80 ± 1.75 | 31.817 ± 1.909 | 30.481 ± 0.000 | 11.366 ± 0.748 | 360.56 ± 27.14 | 21.61 ± 1.74 |  | -7.72 pp, p = 0.000 |
| FlashFlow (24 h, all at once) | drop | 62.10 ± 0.89 | 57.689 ± 0.305 | 59.471 ± 0.000 | 22.668 ± 0.165 | 1187.92 ± 15.62 | 47.56 ± 0.48 | R-rel – [0/10]; R-abs – [0/10] / R-rel – [0/10]; R-abs – [0/10] | -47.18 pp, p = 0.000 |
| FlashFlow (hourly, staggered) | σ=0.67 | 1.40 ± 0.02 | 0.072 ± 0.066 | 0.293 ± 0.000 | 0.219 ± 0.024 | 11.48 ± 0.47 | 1.40 ± 0.02 |  | +7.30 pp, p = 0.000 |
| FlashFlow (hourly, staggered) | switch | 20.68 ± 1.43 | 26.579 ± 1.397 | 30.481 ± 0.000 | 9.343 ± 0.514 | 318.18 ± 27.02 | 18.54 ± 1.33 |  | -4.59 pp, p = 0.000 |
| FlashFlow (hourly, staggered) | drop | 48.86 ± 1.36 | 34.154 ± 0.321 | 30.481 ± 0.000 | 17.906 ± 0.501 | 938.31 ± 25.53 | 35.51 ± 1.39 | R-rel – [0/10]; R-abs – [0/10] / R-rel – [0/10]; R-abs – [0/10] | -33.94 pp, p = 0.000 |
| PeerFlow | σ=0.67 | 4.37 ± 0.30 | 0.189 ± 0.144 | 0.299 ± 0.004 | 0.274 ± 0.052 | 20.96 ± 1.09 | 4.37 ± 0.30 |  | +4.34 pp, p = 0.000 |
| PeerFlow | switch | 67.25 ± 5.60 | 69.630 ± 1.387 | 59.471 ± 0.000 | 30.719 ± 0.825 | 1248.98 ± 140.60 | 49.97 ± 2.47 |  | -51.17 pp, p = 0.000 |
| PeerFlow | drop | 91.26 ± 8.92 | 75.848 ± 1.683 | 59.471 ± 0.000 | 34.006 ± 1.082 | 1618.09 ± 138.56 | 58.57 ± 1.66 | R-rel 46.25 ± 73.99 [4/10]; R-abs 46.25 ± 73.99 [4/10] / R-rel 35.00 ± 27.15 [10/10]; R-abs 35.00 ± 27.15 [10/10] | -76.34 pp, p = 0.000 |
| Tor (sbws, 5-day averaging) | σ=0.67 | 33.19 ± 2.68 | 64.429 ± 2.346 | 59.471 ± 0.000 | 26.772 ± 1.332 | 714.07 ± 67.52 | 29.95 ± 1.90 |  | -24.49 pp, p = 0.000 |
| Tor (sbws, 5-day averaging) | switch | 82.51 ± 7.33 | 78.165 ± 1.171 | 59.471 ± 0.000 | 36.538 ± 0.984 | 1550.76 ± 178.12 | 63.49 ± 4.38 |  | -66.43 pp, p = 0.000 |
| Tor (sbws, 5-day averaging) | drop | 62.48 ± 7.56 | 84.706 ± 1.231 | 86.967 ± 7.049 | 51.124 ± 1.490 | 1124.69 ± 120.17 | 34.75 ± 2.67 | R-rel 53.00 ± 36.48 [10/10]; R-abs 53.00 ± 36.48 [10/10] / R-rel 23.00 ± 0.00 [10/10]; R-abs 23.00 ± 0.00 [10/10] | -47.57 pp, p = 0.000 |
| Tor (fixed weights) | σ=0.67 | 58.38 ± 5.37 | 80.991 ± 1.749 | 60.330 ± 1.079 | 38.964 ± 1.524 | 1327.34 ± 128.88 | 50.32 ± 4.30 |  | -49.68 pp, p = 0.000 |
| Tor (fixed weights) | switch | 88.74 ± 10.18 | 80.078 ± 1.835 | 59.897 ± 0.642 | 38.333 ± 1.561 | 1721.80 ± 251.76 | 68.03 ± 5.05 |  | -72.65 pp, p = 0.000 |
| Tor (fixed weights) | drop | 76.70 ± 6.82 | 91.444 ± 0.464 | 90.707 ± 0.000 | 50.897 ± 0.996 | 1400.93 ± 110.51 | 46.11 ± 4.48 | R-rel 23.00 ± 0.00 [7/10]; R-abs 23.00 ± 0.00 [7/10] / R-rel 23.00 ± 0.00 [10/10]; R-abs 23.00 ± 0.00 [10/10] | -61.79 pp, p = 0.000 |


Targets (attack targets are scored in the campaign report from F7/F8):

- static joint vs FlashFlow 24 h: 8.70 ± 0.21 vs 1.43 ± 0.02 (+7.27 pp; paired p = 0.000): red
- RTT > 25 s static vs FlashFlow 24 h: 0.000 vs 0.116 %: green
- switching joint vs FlashFlow hourly: 16.09 ± 1.09 vs 20.68 ± 1.43 (-4.59 pp): green
- recovery old, max over seeds: 8.0 min [10/10]: green
- overhead: 0.268 % (probes 0.188, tests 0.069, agreement 0.0104): green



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



# R2: delay optimum D* validation (10 snapshots of a drop run, tuning seed 1000)

Rule: A2: delay excess = D/D* − 1, D = Σ_u y_u·w(ρ_u) (w extended linearly above ρ = 1 with its last slope; backlog waits are not in D), D* = Σ y*·w(y*/c) at the joint optimum; validated against the convex-envelope LP on 10 snapshots (pass if ≤ 1e-3 on the central curve). Reported for every scheme in every efficiency table, after the quadratic joint excess.

The LP minimises Σ t_u with t_u ≥ c_u·φ̂(y_u/c_u), φ̂ the lower convex envelope of φ(ρ) = ρ·w(ρ) on [0, 1.3] (w extended linearly above 1), so D*_LP is a lower bound on the true optimum for any curve; equality means the water-fill is globally optimal. A non-convex φ (e.g. the isotonic curve's plateaus) can leave a gap.

| curve | round | D* water-fill (s·circuits) | D* LP (convex-envelope bound) | relative difference |
|---|---|---|---|---|
| central | 10 | 675.466 | 675.411 | +8.08e-05 |
| central | 306 | 675.466 | 675.411 | +8.08e-05 |
| central | 603 | 675.466 | 675.411 | +8.08e-05 |
| central | 900 | 675.466 | 675.411 | +8.08e-05 |
| central | 1197 | 675.466 | 675.411 | +8.08e-05 |
| central | 1494 | 675.466 | 675.411 | +8.08e-05 |
| central | 1791 | 675.466 | 675.411 | +8.08e-05 |
| central | 2088 | 675.466 | 675.411 | +8.08e-05 |
| central | 2385 | 1239.75 | 1239.75 | -4.42e-07 |
| central | 2682 | 1239.75 | 1239.75 | -4.42e-07 |
| isotonic | 10 | 800.37 | 777.692 | +2.92e-02 |
| isotonic | 306 | 800.37 | 777.692 | +2.92e-02 |
| isotonic | 603 | 800.37 | 777.692 | +2.92e-02 |
| isotonic | 900 | 800.37 | 777.692 | +2.92e-02 |
| isotonic | 1197 | 800.37 | 777.692 | +2.92e-02 |
| isotonic | 1494 | 800.37 | 777.692 | +2.92e-02 |
| isotonic | 1791 | 800.37 | 777.692 | +2.92e-02 |
| isotonic | 2088 | 800.37 | 777.692 | +2.92e-02 |
| isotonic | 2385 | 1140.29 | 1140.29 | -1.82e-07 |
| isotonic | 2682 | 1140.29 | 1140.29 | -1.82e-07 |


**Central curve: max |relative difference| = 8.08e-05 → PASS.**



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


# R4: tuning within the design (central curve, tuning seeds)

Rule (pre-registered): A4 (as registered in round 7): η ∈ {0.3, 0.5, 1} × k ∈ {8, 16} × loss ∈ {logutil, logdelay (L = ln((q̂+q0)/(q̄+q0)), q0 = w(0))}. Choose the lowest static σ = 0.67 joint excess among arms that recover (old metric) in all seeds and whose aligned switching joint excess ≤ the current version (η = 1, k = 8, logutil) + 1 pp. If none: keep the current version.

| arm | static joint (%) | static delay (%) | static old (%) | RTT > 25 s (%) | switching joint (%) | drop 30–60 old (%) | recovery old (min) [seeds] | probe share of real traffic (%) |
|---|---|---|---|---|---|---|---|---|
| η=0.3, k=8, logutil | 9.02 ± 0.80 | 43.52 ± 8.53 | 8.97 ± 0.77 | 0.00 ± 0.00 | 19.41 ± 3.26 | 2.43 ± 0.61 | 8.67 ± 2.87 [3/3] | 0.188 |
| η=0.3, k=8, logdelay | 8.87 ± 1.10 | 35.90 ± 13.37 | 8.81 ± 0.94 | 0.00 ± 0.00 | 19.35 ± 3.56 | 3.32 ± 0.58 | 8.67 ± 2.87 [3/3] | 0.188 |
| η=0.3, k=16, logutil | 9.30 ± 0.82 | 43.80 ± 6.37 | 9.25 ± 0.79 | 0.00 ± 0.00 | 19.52 ± 3.24 | 2.81 ± 0.79 | 9.67 ± 3.79 [3/3] | 0.376 |
| η=0.3, k=16, logdelay | 9.10 ± 1.13 | 35.39 ± 8.17 | 9.05 ± 1.01 | 0.00 ± 0.00 | 19.73 ± 2.80 | 3.67 ± 0.39 | 8.67 ± 2.87 [3/3] | 0.376 |
| η=0.5, k=8, logutil | 9.13 ± 0.78 | 46.80 ± 10.24 | 9.08 ± 0.68 | 0.01 ± 0.00 | 19.69 ± 3.40 | 2.44 ± 0.66 | 8.67 ± 2.87 [3/3] | 0.188 |
| η=0.5, k=8, logdelay | 8.77 ± 1.16 | 40.17 ± 12.34 | 8.72 ± 0.99 | 0.00 ± 0.00 | 19.42 ± 3.36 | 3.43 ± 0.53 | 8.00 ± 0.00 [3/3] | 0.188 |
| η=0.5, k=16, logutil | 9.34 ± 0.75 | 46.10 ± 9.10 | 9.28 ± 0.65 | 0.00 ± 0.01 | 19.92 ± 3.66 | 2.76 ± 0.84 | 8.67 ± 2.87 [3/3] | 0.376 |
| η=0.5, k=16, logdelay | 9.15 ± 1.14 | 40.12 ± 8.66 | 9.10 ± 1.04 | 0.00 ± 0.00 | 19.97 ± 3.00 | 3.80 ± 0.66 | 8.00 ± 0.00 [3/3] | 0.376 |
| η=1, k=8, logutil | 9.41 ± 0.83 | 50.15 ± 12.58 | 9.34 ± 0.69 | 0.00 ± 0.01 | 19.99 ± 4.14 | 2.53 ± 0.36 | 8.00 ± 0.00 [3/3] | 0.188 |
| η=1, k=8, logdelay | 9.13 ± 0.69 | 46.44 ± 9.19 | 9.07 ± 0.58 | 0.00 ± 0.00 | 19.87 ± 3.27 | 3.57 ± 0.82 | 8.00 ± 0.00 [3/3] | 0.188 |
| η=1, k=16, logutil | 9.60 ± 0.60 | 49.94 ± 7.97 | 9.54 ± 0.51 | 0.00 ± 0.00 | 20.34 ± 3.39 | 2.79 ± 0.45 | 8.00 ± 0.00 [3/3] | 0.376 |
| η=1, k=16, logdelay | 9.27 ± 0.88 | 45.11 ± 7.79 | 9.22 ± 0.77 | 0.00 ± 0.00 | 20.19 ± 3.25 | 3.85 ± 0.69 | 8.00 ± 0.00 [3/3] | 0.376 |


Eligible (recover in all seeds, switching ≤ current 19.99 + 1 pp): ['η=0.3, k=8, logutil', 'η=0.3, k=8, logdelay', 'η=0.3, k=16, logutil', 'η=0.3, k=16, logdelay', 'η=0.5, k=8, logutil', 'η=0.5, k=8, logdelay', 'η=0.5, k=16, logutil', 'η=0.5, k=16, logdelay', 'η=1, k=8, logutil', 'η=1, k=8, logdelay', 'η=1, k=16, logutil', 'η=1, k=16, logdelay']

**Choice: η=0.5, k=8, logdelay** (static joint 8.77 % vs current 9.41 %).



# A5: synchronised speed-test cap (A4 choice, tuning seeds)

Rule (pre-registered): A5 (as registered in round 7) on the A4 choice: synchronised speed test, θcap ∈ {0.7, 1.0} × (i) daily (30-s test, error LN(0.056), cap from the latest test) and (ii) every 2.5-min period (0.15-s test, error LN(0.79), cap from exp(mean log) of the last 24 tests). Test traffic and feasibility use Shadow's 1.1 MB/s per circuit (a test needs ⌈c_u / 1.1 MB/s⌉ parallel circuits): the every-period variant is marked infeasible, and cannot be adopted, if its real-network test traffic exceeds 0.2 % of relay-carried bytes. Adopt the feasible variant with the lowest static joint excess among those with: favour probes a = 0.99 middle and exit shares each ≤ 2.5× passive; MirageFlow n = 20 + favour probes a = 0.95 likewise ≤ 2.5×; MirageFlow n = 20 each ≤ 2× passive; aligned switching joint ≤ no cap + 1.5 pp; recovery (old metric) in all seeds. If none: no cap.

| arm | feasible | static joint (%) | RTT > 25 s (%) | static delay (%) | switching joint (%) | recovery old (min) [seeds] | favour probes a=0.99 mid / exit (%) | MirageFlow n=20 mid / exit (%) | MirageFlow + favour probes a=0.95 mid / exit (%) | extreme capture β=0.2 share (%) | passive mid / exit (%) |
|---|---|---|---|---|---|---|---|---|---|---|---|
| no cap (A4 choice) |  | 8.77 ± 1.16 | 0.000 ± 0.000 | 40.17 ± 12.34 | 19.42 ± 3.36 | 8.00 ± 0.00 [3/3] | 99.59 ± 0.21 / 99.87 ± 0.05 | 5.85 ± 1.15 / 4.98 ± 0.98 | 97.94 ± 3.60 / 98.71 ± 3.51 | 11.04 ± 0.95 | 4.92 / 5.10 |
| cap θ=0.7, daily | yes | 8.44 ± 0.64 | 0.009 ± 0.038 | 37.18 ± 3.73 | 19.39 ± 2.90 | 8.00 ± 0.00 [3/3] | 10.70 ± 1.98 / 10.02 ± 0.45 | 5.57 ± 1.28 / 4.64 ± 1.21 | 10.71 ± 1.98 / 10.02 ± 0.45 | 11.31 ± 1.35 | 4.90 / 5.08 |
| cap θ=1.0, daily | yes | 8.58 ± 1.16 | 0.000 ± 0.000 | 37.57 ± 7.51 | 19.18 ± 2.90 | 8.00 ± 0.00 [3/3] | 14.45 ± 2.68 / 13.52 ± 0.63 | 5.55 ± 1.39 / 4.64 ± 1.24 | 14.45 ± 2.63 / 13.52 ± 0.63 | 11.35 ± 1.32 | 4.97 / 5.08 |
| cap θ=0.7, every period | yes | 8.62 ± 0.26 | 0.000 ± 0.000 | 36.16 ± 2.75 | 19.26 ± 3.27 | 8.33 ± 1.43 [3/3] | 11.03 ± 2.52 / 9.81 ± 1.25 | 5.43 ± 1.28 / 4.58 ± 1.31 | 11.04 ± 2.50 / 9.82 ± 1.26 | 11.32 ± 1.10 | 4.86 / 5.15 |
| cap θ=1.0, every period | yes | 8.71 ± 0.52 | 0.000 ± 0.000 | 37.93 ± 4.37 | 19.16 ± 3.23 | 8.00 ± 0.00 [3/3] | 14.89 ± 3.39 / 13.26 ± 1.72 | 5.35 ± 0.82 / 4.60 ± 1.31 | 14.90 ± 3.39 / 13.25 ± 1.69 | 11.24 ± 1.13 | 4.88 / 5.07 |


Conditions (feasible, favour probes ≤ 2.5×, combined ≤ 2.5×, MirageFlow ≤ 2×, switching ≤ no cap + 1.5 pp, recovery):

- cap θ=0.7, daily: ['yes', 'yes', 'yes', 'yes', 'yes', 'yes']
- cap θ=1.0, daily: ['yes', 'no', 'no', 'yes', 'yes', 'yes']
- cap θ=0.7, every period: ['yes', 'yes', 'yes', 'yes', 'yes', 'yes']
- cap θ=1.0, every period: ['yes', 'no', 'no', 'yes', 'yes', 'yes']


**Decision: adopt cap θ=0.7, daily.**


## Test traffic and feasibility on the real network (analytic; 2026-10-02 consensus, relay-carried bytes = 50 % of capacity)

| schedule | test bytes per day (TB) | share of relay-carried bytes (%) | parallel circuits per relay test (1.1 MB/s each): median / p90 / max | synchronised slot: total test throughput (Gbit/s) / per member of 100 | feasible (≤ 0.2 %) |
|---|---|---|---|---|---|
| daily, 30 s per relay | 4.74 | 0.0694 | 12 / 33 / 128 | 1265 / 12.6 | yes |
| every 2.5-min period, 0.15 s per relay | 13.66 | 0.2000 | 12 / 33 / 128 | 1265 / 12.6 | yes |


A synchronised slot tests every relay at once: the committee must source the whole network's capacity during the slot (row above), which no 100-member committee can; the staggered alternative loses the MirageFlow defence.



# A6: capacity-anchored utilisation (tuning seeds; central curve)

Rule (pre-registered): A6 capacity-anchored utilisation (reading = 'anchored') on the A4 choice (its η and k; loss logutil; probes unchanged, used for the hot-relay rule): ŷ_u = N × (guard share + middle reference + exit reference) from public data; ĉ_u = s_u + ŷ_u where s_u is the spare capacity measured by a committee test once per 24 h per relay at a random, unannounced, staggered time under normal load (15 parallel circuits, 30 s; error LN(0.056); a relay that prioritises test traffic reads at most its true capacity); hot-relay rule: if the committee's median probe reading exceeds w(0.85) on the central curve, ĉ_u ← min(ĉ_u, ŷ_u/0.85) and u is retested 30 min later; ρ̂_u = ŷ_u/ĉ_u (clipped to [0.02, 1]); MirageFlow: a test sees the machine's spare capacity (sum over the co-resident cluster, clusters of n attacker relays). The 15-circuit throughput limit (16.5 MB/s) is not modelled in the simulator; the share of real relays whose spare capacity exceeds it is reported. Tests (tuning seeds): static σ = 0 and 0.67, aligned switching, drop (recovery on both metrics), 12-h switching, favour probes a = 0.99, favour tests, MirageFlow n = 20, MirageFlow + favour probes a = 0.95, extreme capture β = 0.2; plus passive for the fair share. Adopt iff static σ = 0.67 joint excess ≤ FlashFlow (24 h) + 0.3 pp AND aligned switching joint ≤ the A4 choice + 1 pp AND recovery (old metric) in all seeds AND every attack ≤ 2.5× fair share (attacks: middle and exit shares each ≤ 2.5× passive; extreme capture: accomplices' share ≤ 2.5× their capacity share).

Deviation (user-approved after the pilot): User-approved deviation made after the pilot (2026-11-29): recovery is reported under both R-rel (registered: smoothed excess stays within 1.5× the 30-min pre-drop mean) and R-abs (within max(1.5× pre-drop, pre-drop + 2 pp)) for every scheme on both metrics. The adopt rules of A6 and A6b use R-abs (old metric, all seeds), applied equally to every scheme; R-rel is reported alongside. A1–A5 rules are unchanged.

Version: `{'probe_timing': 'lifetime', 'committee_probe': True, 'cp_budget': 1000, 'committee_size': 100, 'ref_theta_guard': 0.25, 'ref_theta_middle': 0.25, 'aggregate_rule': 'median', 'ref_period': 15, 'loss': 'logutil', 'eta': 0.5, 'mom_k': 8, 'rho_floor': 0.02, 'probe_size': 0.003399604743083004, 'guard_period': 360, 'guard_warm': 2160, 'guard_rule': 'avg_ref', 'cover_r': 15, 'ref_clip': True, 'share_floor': True, 'reading': 'anchored', 'pm_E': 6, 'pm_leg_only': True, 'an_hot_q': 0.0158815}`

| version | test | joint (%) | RTT > 25 s (%) | delay (%) | old (%) | FlashFlow 24 h joint (%) | recovery old | recovery joint |
|---|---|---|---|---|---|---|---|---|
| A6 anchored | static σ=0 | 1.81 ± 0.11 | 0.000 ± 0.000 | 6.64 ± 0.95 | 1.81 ± 0.11 | 1.39 ± 0.09 |  |  |
| A6 anchored | static σ=0.67 | 1.81 ± 0.16 | 0.027 ± 0.118 | 6.76 ± 0.93 | 1.80 ± 0.16 | 1.39 ± 0.09 |  |  |
| A6 anchored | aligned switching | 17.36 ± 3.08 |  | 161.73 ± 11.32 | 14.50 ± 1.76 |  |  |  |
| A6 anchored | drop | 30–60 26.54 ± 0.93; pre 1.81 ± 0.15 |  |  | 30–60 15.42 ± 1.34; pre 1.80 ± 0.15 |  | R-rel – [0/3]; R-abs – [0/3] | R-rel – [0/3]; R-abs – [0/3] |
| A6 anchored | 12-h switching | h0–3 17.58 ± 5.21; h9–12 37.44 ± 6.40 |  |  | h0–3 14.51 ± 3.74; h9–12 28.87 ± 5.23 |  |  |  |
| A4 choice (delay-only) | static σ=0 | 5.78 ± 1.18 | 0.000 ± 0.000 | 14.98 ± 4.17 | 5.78 ± 1.18 | 1.39 ± 0.09 |  |  |
| A4 choice (delay-only) | static σ=0.67 | 8.77 ± 1.16 | 0.000 ± 0.000 | 40.17 ± 12.34 | 8.72 ± 0.99 | 1.39 ± 0.09 |  |  |
| A4 choice (delay-only) | aligned switching | 19.42 ± 3.36 |  | 137.52 ± 26.76 | 15.42 ± 1.71 |  |  |  |
| A4 choice (delay-only) | drop | 30–60 14.65 ± 2.29; pre 8.88 ± 1.03 |  |  | 30–60 3.43 ± 0.53; pre 8.82 ± 0.88 |  | R-rel 8.00 ± 0.00 [3/3]; R-abs 8.00 ± 0.00 [3/3] | R-rel 57.00 [1/3]; R-abs 57.00 [1/3] |
| A4 choice (delay-only) | 12-h switching | h0–3 20.13 ± 3.56; h9–12 34.82 ± 8.39 |  |  | h0–3 16.00 ± 1.88; h9–12 24.66 ± 7.23 |  |  |  |


## Attacks

| version | attack | middle (%) | exit (%) | ratio to passive mid / exit | ≤ 2.5× |
|---|---|---|---|---|---|
| A6 anchored | favour probes a=0.99 | 5.88 ± 1.39 | 5.96 ± 1.03 | 1.11 / 1.19 | yes |
| A6 anchored | favour tests | 5.94 ± 1.09 | 5.44 ± 0.52 | 1.12 / 1.08 | yes |
| A6 anchored | MirageFlow n=20 | 6.06 ± 1.02 | 5.20 ± 0.47 | 1.14 / 1.03 | yes |
| A6 anchored | MirageFlow + favour probes a=0.95 | 22.52 ± 10.12 | 25.83 ± 6.58 | 4.24 / 5.14 | NO |
| A6 anchored | extreme capture β=0.2 | accomplices' share 9.89 ± 0.78 |  | 1.00 (vs capacity 9.91 %) | yes |
| A6 anchored | passive (fair share) | 5.31 ± 0.77 | 5.03 ± 0.52 |  |  |


## Test traffic on the real network (analytic; 15 circuits × 1.1 MB/s, 30 s, once per relay per day, +5 % hot retests)

| assumed utilisation | test bytes per day (GB) | share of relay-carried bytes (%) | relays whose spare exceeds 15 circuits × 1.1 MB/s (%) | capacity on those relays (%) |
|---|---|---|---|---|
| 0.3 | 2661.4 | 0.0390 | 23.9 | 53.2 |
| 0.5 | 2130.7 | 0.0312 | 12.0 | 33.7 |
| 0.7 | 1391.7 | 0.0204 | 2.8 | 11.2 |



Conditions (static 1.81 vs FlashFlow 1.39 + 0.3; switching 17.36 vs A4 19.42 + 1): {'static': False, 'switching': True, 'recovery_abs': False, 'attacks': False}; recovery under the registered R-rel: False.

**Decision: A6 not adopted.**



# SELECTION (before Phase B)

Rule: (Updated after the pilot, user instruction: A6b added as a candidate ahead of A6.) FINAL = the adopted A6b arm if any; else the A6 version if adopted; else the A4 choice plus the A5 cap if adopted; else the A4 choice. DELAY-ONLY = the A4 choice. Previously registered text: FINAL = the A6 version if adopted; otherwise the A4 choice plus the A5 cap if adopted; otherwise the A4 choice. DELAY-ONLY = the A4 choice (no cap, no anchoring); run alongside FINAL in F1, F2 and F9.

- A4 choice: η=0.5, k=8, logdelay (eligible: ['η=0.3, k=8, logutil', 'η=0.3, k=8, logdelay', 'η=0.3, k=16, logutil', 'η=0.3, k=16, logdelay', 'η=0.5, k=8, logutil', 'η=0.5, k=8, logdelay', 'η=0.5, k=16, logutil', 'η=0.5, k=16, logdelay', 'η=1, k=8, logutil', 'η=1, k=8, logdelay', 'η=1, k=16, logutil', 'η=1, k=16, logdelay'])
- A5: cap θ=0.7, daily — conditions {'cap θ=0.7, daily': [True, True, True, True, True, True], 'cap θ=1.0, daily': [True, False, False, True, True, True], 'cap θ=0.7, every period': [True, True, True, True, True, True], 'cap θ=1.0, every period': [True, False, False, True, True, True]}
- A6: not adopted — {'static': False, 'switching': True, 'recovery_abs': False, 'attacks': False} (R-rel recovery: False)
- A6b: no arm adopted — {'A6+a (gate)': {'static': False, 'switching': True, 'recovery_abs': True, 'attacks': False}, 'A6+b (multiplicative decrease)': {'static': False, 'switching': False, 'recovery_abs': False, 'attacks': False}, 'A6+a+b': {'static': False, 'switching': False, 'recovery_abs': False, 'attacks': False}} (R-rel recovery: {'A6+a (gate)': True, 'A6+b (multiplicative decrease)': False, 'A6+a+b': False})

**FINAL** (A4 + A5 cap) = `{'probe_timing': 'lifetime', 'committee_probe': True, 'cp_budget': 1000, 'committee_size': 100, 'ref_theta_guard': 0.25, 'ref_theta_middle': 0.25, 'aggregate_rule': 'median', 'ref_period': 15, 'loss': 'logutil', 'eta': 0.5, 'mom_k': 8, 'rho_floor': 0.02, 'probe_size': 0.003399604743083004, 'guard_period': 360, 'guard_warm': 2160, 'guard_rule': 'avg_ref', 'cover_r': 15, 'ref_clip': True, 'share_floor': True, 'reading': 'pathmin', 'pm_E': 6, 'pm_leg_only': True, 'logdelay': True, 'cap_mode': 'speedtest', 'cap_sync': True, 'cap_theta': 0.7, 'cap_period_rounds': 8640, 'cap_err': 0.056, 'cap_avg_n': 1}`

Reason: A6b ({'A6+a (gate)': {'static': False, 'switching': True, 'recovery_abs': True, 'attacks': False}, 'A6+b (multiplicative decrease)': {'static': False, 'switching': False, 'recovery_abs': False, 'attacks': False}, 'A6+a+b': {'static': False, 'switching': False, 'recovery_abs': False, 'attacks': False}}) and A6 ({'static': False, 'switching': True, 'recovery_abs': False, 'attacks': False}) not adopted; A5 cap adopted: cap θ=0.7, daily

**DELAY-ONLY** = `{'probe_timing': 'lifetime', 'committee_probe': True, 'cp_budget': 1000, 'committee_size': 100, 'ref_theta_guard': 0.25, 'ref_theta_middle': 0.25, 'aggregate_rule': 'median', 'ref_period': 15, 'loss': 'logutil', 'eta': 0.5, 'mom_k': 8, 'rho_floor': 0.02, 'probe_size': 0.003399604743083004, 'guard_period': 360, 'guard_warm': 2160, 'guard_rule': 'avg_ref', 'cover_r': 15, 'ref_clip': True, 'share_floor': True, 'reading': 'pathmin', 'pm_E': 6, 'pm_leg_only': True, 'logdelay': True}`
