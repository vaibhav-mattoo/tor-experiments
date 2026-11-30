# Final campaign (central curve: Shadow's smooth spline)

FINAL = `ours_c1` + `{'probe_timing': 'lifetime', 'committee_probe': True, 'cp_budget': 1000, 'committee_size': 100, 'ref_theta_guard': 0.25, 'ref_theta_middle': 0.25, 'aggregate_rule': 'median', 'ref_period': 15, 'loss': 'logutil', 'eta': 1.0, 'mom_k': 8, 'rho_floor': 0.02, 'probe_size': 0.003399604743083004, 'guard_period': 360, 'guard_warm': 2160, 'guard_rule': 'avg_ref', 'cover_r': 15, 'ref_clip': True, 'share_floor': True, 'reading': 'anchored', 'pm_E': 6, 'pm_leg_only': True, 'an_hot_q': 0.0158815, 'an_simple': True, 'an_ot_thr': 0.9, 'an_ot_min': 300.0, 'an_rmax': 5.0, 'an_retest_lo': 150, 'an_retest_hi': 210, 'an_khat': True, 'an_ot_win': 4, 'an_ot_minc': 3, 'an_fp_from': 2160, 'an_ot_check': False}`

Selection: Step 2: no candidate recovers within 20 min in every seed (excluded: {'A6s−own': 'recovery > 20 min', 'A6s': 'recovery > 20 min; own-traffic FP > 1 %', 'A6+a': 'recovery > 20 min', 'A5u': 'recovery > 20 min'}); shortest worst-seed recovery within 1 pp of FlashFlow: A6s−own

DELAY-ONLY = `{'probe_timing': 'lifetime', 'committee_probe': True, 'cp_budget': 1000, 'committee_size': 100, 'ref_theta_guard': 0.25, 'ref_theta_middle': 0.25, 'aggregate_rule': 'median', 'ref_period': 15, 'loss': 'logutil', 'eta': 0.5, 'mom_k': 8, 'rho_floor': 0.02, 'probe_size': 0.003399604743083004, 'guard_period': 360, 'guard_warm': 2160, 'guard_rule': 'avg_ref', 'cover_r': 15, 'ref_clip': True, 'share_floor': True, 'reading': 'pathmin', 'pm_E': 6, 'pm_leg_only': True, 'logdelay': True}`

Baselines rerun with the central curve. FlashFlow seed 3000 static σ = 0.67: excess series identical with and without the curve. Joint (quadratic) excess first, then tails, then delay excess D/D* − 1, then the old metric.


## F1 Efficiency vs σ (10 seeds)

Ours: hours 6–8 after the 6-h warm-up; baselines: hours 3–4 of 4 h.

| scheme | condition | excess, joint (%) | RTT > 25 s (%) | p90 RTT (s) | mean RTT (s) | excess, delay (%) | excess, old (%) | FINAL − scheme, joint |
|---|---|---|---|---|---|---|---|---|
| Ours (FINAL) | σ=0 | 1.85 ± 0.03 | 0.000 ± 0.000 | 0.283 ± 0.000 | 0.182 ± 0.000 | 6.75 ± 0.17 | 1.85 ± 0.03 |  |
| Ours (FINAL) | σ=0.25 | 1.86 ± 0.03 | 0.000 ± 0.000 | 0.283 ± 0.000 | 0.182 ± 0.000 | 6.84 ± 0.13 | 1.86 ± 0.03 |  |
| Ours (FINAL) | σ=0.5 | 1.88 ± 0.03 | 0.000 ± 0.000 | 0.283 ± 0.000 | 0.182 ± 0.000 | 6.93 ± 0.13 | 1.88 ± 0.03 |  |
| Ours (FINAL) | σ=0.67 | 1.88 ± 0.02 | 0.002 ± 0.004 | 0.283 ± 0.000 | 0.183 ± 0.001 | 7.04 ± 0.17 | 1.88 ± 0.02 |  |
| Ours (DELAY-ONLY) | σ=0 | 5.99 ± 0.14 | 0.000 ± 0.000 | 0.292 ± 0.002 | 0.188 ± 0.000 | 15.27 ± 0.45 | 5.99 ± 0.14 | -4.14 pp, p = 0.000 |
| Ours (DELAY-ONLY) | σ=0.25 | 6.92 ± 0.26 | 0.000 ± 0.000 | 0.293 ± 0.000 | 0.193 ± 0.002 | 20.89 ± 1.43 | 6.91 ± 0.26 | -5.06 pp, p = 0.000 |
| Ours (DELAY-ONLY) | σ=0.5 | 8.94 ± 0.20 | 0.000 ± 0.000 | 0.306 ± 0.003 | 0.212 ± 0.004 | 37.18 ± 1.84 | 8.89 ± 0.19 | -7.06 pp, p = 0.000 |
| Ours (DELAY-ONLY) | σ=0.67 | 9.16 ± 0.15 | 0.001 ± 0.001 | 0.314 ± 0.004 | 0.222 ± 0.004 | 41.92 ± 1.64 | 9.08 ± 0.14 | -7.28 pp, p = 0.000 |
| FlashFlow (24 h, all at once) | σ=0 | 1.43 ± 0.02 | 0.116 ± 0.108 | 0.293 ± 0.000 | 0.229 ± 0.031 | 12.19 ± 0.35 | 1.43 ± 0.02 | +0.42 pp, p = 0.000 |
| FlashFlow (24 h, all at once) | σ=0.25 | 1.43 ± 0.02 | 0.116 ± 0.108 | 0.293 ± 0.000 | 0.229 ± 0.031 | 12.19 ± 0.35 | 1.43 ± 0.02 | +0.43 pp, p = 0.000 |
| FlashFlow (24 h, all at once) | σ=0.5 | 1.43 ± 0.02 | 0.116 ± 0.108 | 0.293 ± 0.000 | 0.229 ± 0.031 | 12.19 ± 0.35 | 1.43 ± 0.02 | +0.45 pp, p = 0.000 |
| FlashFlow (24 h, all at once) | σ=0.67 | 1.43 ± 0.02 | 0.116 ± 0.108 | 0.293 ± 0.000 | 0.229 ± 0.031 | 12.19 ± 0.35 | 1.43 ± 0.02 | +0.45 pp, p = 0.000 |
| FlashFlow (hourly, staggered) | σ=0 | 1.40 ± 0.02 | 0.072 ± 0.066 | 0.293 ± 0.000 | 0.219 ± 0.024 | 11.48 ± 0.47 | 1.40 ± 0.02 | +0.45 pp, p = 0.000 |
| FlashFlow (hourly, staggered) | σ=0.25 | 1.40 ± 0.02 | 0.072 ± 0.066 | 0.293 ± 0.000 | 0.219 ± 0.024 | 11.48 ± 0.47 | 1.40 ± 0.02 | +0.46 pp, p = 0.000 |
| FlashFlow (hourly, staggered) | σ=0.5 | 1.40 ± 0.02 | 0.072 ± 0.066 | 0.293 ± 0.000 | 0.219 ± 0.024 | 11.48 ± 0.47 | 1.40 ± 0.02 | +0.48 pp, p = 0.000 |
| FlashFlow (hourly, staggered) | σ=0.67 | 1.40 ± 0.02 | 0.072 ± 0.066 | 0.293 ± 0.000 | 0.219 ± 0.024 | 11.48 ± 0.47 | 1.40 ± 0.02 | +0.49 pp, p = 0.000 |
| PeerFlow | σ=0 | 1.10 ± 0.01 | 0.045 ± 0.067 | 0.290 ± 0.004 | 0.204 ± 0.020 | 8.20 ± 0.26 | 1.10 ± 0.01 | +0.75 pp, p = 0.000 |
| PeerFlow | σ=0.25 | 1.18 ± 0.03 | 0.029 ± 0.061 | 0.291 ± 0.003 | 0.202 ± 0.018 | 8.63 ± 0.24 | 1.18 ± 0.03 | +0.68 pp, p = 0.000 |
| PeerFlow | σ=0.5 | 2.44 ± 0.17 | 0.045 ± 0.064 | 0.293 ± 0.000 | 0.213 ± 0.026 | 12.72 ± 0.54 | 2.44 ± 0.17 | -0.56 pp, p = 0.000 |
| PeerFlow | σ=0.67 | 4.37 ± 0.30 | 0.189 ± 0.144 | 0.299 ± 0.004 | 0.274 ± 0.052 | 20.96 ± 1.09 | 4.37 ± 0.30 | -2.48 pp, p = 0.000 |
| Tor (sbws, 5-day averaging) | σ=0 | 7.16 ± 0.17 | 12.608 ± 2.310 | 25.185 ± 7.239 | 4.677 ± 0.861 | 82.66 ± 6.70 | 7.15 ± 0.17 | -5.31 pp, p = 0.000 |
| Tor (sbws, 5-day averaging) | σ=0.25 | 18.12 ± 1.98 | 45.644 ± 2.278 | 39.409 ± 8.381 | 17.279 ± 0.957 | 369.36 ± 50.89 | 16.93 ± 1.52 | -16.26 pp, p = 0.000 |
| Tor (sbws, 5-day averaging) | σ=0.5 | 28.47 ± 2.31 | 58.659 ± 1.191 | 59.471 ± 0.000 | 23.624 ± 0.647 | 612.11 ± 57.88 | 26.00 ± 1.78 | -26.59 pp, p = 0.000 |
| Tor (sbws, 5-day averaging) | σ=0.67 | 33.19 ± 2.68 | 64.429 ± 2.346 | 59.471 ± 0.000 | 26.772 ± 1.332 | 714.07 ± 67.52 | 29.95 ± 1.90 | -31.30 pp, p = 0.000 |
| Tor (fixed weights) | σ=0 | 2.88 ± 0.11 | 2.435 ± 0.798 | 0.345 ± 0.026 | 1.057 ± 0.279 | 36.14 ± 2.99 | 2.87 ± 0.11 | -1.03 pp, p = 0.000 |
| Tor (fixed weights) | σ=0.25 | 9.18 ± 0.49 | 32.710 ± 2.849 | 30.481 ± 0.000 | 11.994 ± 1.167 | 178.03 ± 13.66 | 9.02 ± 0.46 | -7.32 pp, p = 0.000 |
| Tor (fixed weights) | σ=0.5 | 31.07 ± 2.26 | 69.444 ± 2.292 | 59.471 ± 0.000 | 30.275 ± 1.428 | 695.80 ± 57.21 | 28.57 ± 1.96 | -29.19 pp, p = 0.000 |
| Tor (fixed weights) | σ=0.67 | 58.38 ± 5.37 | 80.991 ± 1.749 | 60.330 ± 1.079 | 38.964 ± 1.524 | 1327.34 ± 128.88 | 50.32 ± 4.30 | -56.50 pp, p = 0.000 |


## F2 Aligned hourly switching and capacity drop (10 seeds; guards fixed in the measurement phase)

Recovery (headline, registered amendment 4): minutes until the smoothed (1-min) old-metric excess falls below 5 % and stays below it to the end of the run, else 'never'. Reported alongside: R-rel (stays within 1.5× its mean over the 30 min before the drop) and R-abs (within max(1.5× pre-drop, pre-drop + 2 pp)).

| scheme | condition | excess, joint (%) | RTT > 25 s (%) | p90 RTT (s) | mean RTT (s) | excess, delay (%) | excess, old (%) | recovery, 5 %-absolute old (min) [seeds] (headline) | recovery joint / old (min) [seeds] | FINAL − scheme, joint |
|---|---|---|---|---|---|---|---|---|---|---|
| Ours (FINAL) | switch | 11.96 ± 1.13 | 7.769 ± 1.746 | 6.410 ± 9.076 | 2.862 ± 0.569 | 85.70 ± 22.39 | 9.90 ± 0.80 |  |  |  |
| Ours (FINAL) | drop | 11.95 ± 0.18 | 27.807 ± 0.394 | 30.481 ± 0.000 | 9.863 ± 0.139 | 255.02 ± 3.60 | 2.04 ± 0.04 | 18.80 ± 0.66 [10/10] | R-rel – [0/10]; R-abs – [0/10] / R-rel 31.30 ± 0.90 [10/10]; R-abs 23.20 ± 0.45 [10/10]; 5 %-abs 18.80 ± 0.66 [10/10] |  |
| Ours (DELAY-ONLY) | switch | 16.23 ± 1.03 | 8.547 ± 1.591 | 11.139 ± 10.253 | 3.148 ± 0.500 | 107.92 ± 21.37 | 13.89 ± 0.96 |  |  | -4.27 pp, p = 0.000 |
| Ours (DELAY-ONLY) | drop | 14.65 ± 0.30 | 33.943 ± 2.238 | 37.071 ± 1.869 | 15.954 ± 1.178 | 307.78 ± 5.69 | 3.61 ± 0.17 | 23.20 ± 1.25 [10/10] | R-rel 36.00 [1/10]; R-abs 36.00 [1/10] / R-rel 8.00 ± 0.00 [10/10]; R-abs 8.00 ± 0.00 [10/10]; 5 %-abs 23.20 ± 1.25 [10/10] | -2.70 pp, p = 0.000 |
| FlashFlow (24 h, all at once) | switch | 23.80 ± 1.75 | 31.817 ± 1.909 | 30.481 ± 0.000 | 11.366 ± 0.748 | 360.56 ± 27.14 | 21.61 ± 1.74 |  |  | -11.84 pp, p = 0.000 |
| FlashFlow (24 h, all at once) | drop | 62.10 ± 0.89 | 57.689 ± 0.305 | 59.471 ± 0.000 | 22.668 ± 0.165 | 1187.92 ± 15.62 | 47.56 ± 0.48 | never in 10/10 seeds | R-rel – [0/10]; R-abs – [0/10] / R-rel – [0/10]; R-abs – [0/10]; 5 %-abs never in 10/10 seeds | -50.15 pp, p = 0.000 |
| FlashFlow (hourly, staggered) | switch | 20.68 ± 1.43 | 26.579 ± 1.397 | 30.481 ± 0.000 | 9.343 ± 0.514 | 318.18 ± 27.02 | 18.54 ± 1.33 |  |  | -8.71 pp, p = 0.000 |
| FlashFlow (hourly, staggered) | drop | 48.86 ± 1.36 | 34.154 ± 0.321 | 30.481 ± 0.000 | 17.906 ± 0.501 | 938.31 ± 25.53 | 35.51 ± 1.39 | 137.50 ± 38.61 [10/10] | R-rel – [0/10]; R-abs – [0/10] / R-rel – [0/10]; R-abs – [0/10]; 5 %-abs 137.50 ± 38.61 [10/10] | -36.91 pp, p = 0.000 |
| PeerFlow | switch | 67.25 ± 5.60 | 69.630 ± 1.387 | 59.471 ± 0.000 | 30.719 ± 0.825 | 1248.98 ± 140.60 | 49.97 ± 2.47 |  |  | -55.29 pp, p = 0.000 |
| PeerFlow | drop | 91.26 ± 8.92 | 75.848 ± 1.683 | 59.471 ± 0.000 | 34.006 ± 1.082 | 1618.09 ± 138.56 | 58.57 ± 1.66 | never in 10/10 seeds | R-rel 46.25 ± 73.99 [4/10]; R-abs 46.25 ± 73.99 [4/10] / R-rel 35.00 ± 27.15 [10/10]; R-abs 35.00 ± 27.15 [10/10]; 5 %-abs never in 10/10 seeds | -79.31 pp, p = 0.000 |
| Tor (sbws, 5-day averaging) | switch | 82.51 ± 7.33 | 78.165 ± 1.171 | 59.471 ± 0.000 | 36.538 ± 0.984 | 1550.76 ± 178.12 | 63.49 ± 4.38 |  |  | -70.55 pp, p = 0.000 |
| Tor (sbws, 5-day averaging) | drop | 62.48 ± 7.56 | 84.706 ± 1.231 | 86.967 ± 7.049 | 51.124 ± 1.490 | 1124.69 ± 120.17 | 34.75 ± 2.67 | never in 10/10 seeds | R-rel 53.00 ± 36.48 [10/10]; R-abs 53.00 ± 36.48 [10/10] / R-rel 23.00 ± 0.00 [10/10]; R-abs 23.00 ± 0.00 [10/10]; 5 %-abs never in 10/10 seeds | -50.54 pp, p = 0.000 |
| Tor (fixed weights) | switch | 88.74 ± 10.18 | 80.078 ± 1.835 | 59.897 ± 0.642 | 38.333 ± 1.561 | 1721.80 ± 251.76 | 68.03 ± 5.05 |  |  | -76.78 pp, p = 0.000 |
| Tor (fixed weights) | drop | 76.70 ± 6.82 | 91.444 ± 0.464 | 90.707 ± 0.000 | 50.897 ± 0.996 | 1400.93 ± 110.51 | 46.11 ± 4.48 | never in 10/10 seeds | R-rel 23.00 ± 0.00 [7/10]; R-abs 23.00 ± 0.00 [7/10] / R-rel 23.00 ± 0.00 [10/10]; R-abs 23.00 ± 0.00 [10/10]; 5 %-abs never in 10/10 seeds | -64.76 pp, p = 0.000 |


## Headline (main.tex Table 1 layout)

|  | Ours (FINAL) | Ours (DELAY-ONLY) | FlashFlow (24 h, all at once) | FlashFlow (hourly, staggered) | PeerFlow | Tor (sbws, 5-day averaging) | Tor (fixed weights) |
|---|---|---|---|---|---|---|---|
| Static, σ=0.67 (joint) | 1.88 ± 0.02 | 9.16 ± 0.15 | 1.43 ± 0.02 | 1.40 ± 0.02 | 4.37 ± 0.30 | 33.19 ± 2.68 | 58.38 ± 5.37 |
| Circuits slower than 25 s (static) | 0.002 ± 0.004 | 0.001 ± 0.001 | 0.116 ± 0.108 | 0.072 ± 0.066 | 0.189 ± 0.144 | 64.429 ± 2.346 | 80.991 ± 1.749 |
| Delay excess, static | 7.04 ± 0.17 | 41.92 ± 1.64 | 12.19 ± 0.35 | 11.48 ± 0.47 | 20.96 ± 1.09 | 714.07 ± 67.52 | 1327.34 ± 128.88 |
| Hourly capacity changes (joint) | 11.96 ± 1.13 | 16.23 ± 1.03 | 23.80 ± 1.75 | 20.68 ± 1.43 | 67.25 ± 5.60 | 82.51 ± 7.33 | 88.74 ± 10.18 |
| 30–60 min after a drop, guards fixed (joint) | 11.95 ± 0.18 | 14.65 ± 0.30 | 62.10 ± 0.89 | 48.86 ± 1.36 | 91.26 ± 8.92 | 62.48 ± 7.56 | 76.70 ± 6.82 |
| 30–60 min after a drop (old metric) | 2.04 ± 0.04 | 3.61 ± 0.17 | 47.56 ± 0.48 | 35.51 ± 1.39 | 58.57 ± 1.66 | 34.75 ± 2.67 | 46.11 ± 4.48 |
| Recovery after the drop: old-metric excess < 5 % for good (min) [seeds] (headline) | 18.80 ± 0.66 [10/10] | 23.20 ± 1.25 [10/10] | never in 10/10 seeds | 137.50 ± 38.61 [10/10] | never in 10/10 seeds | never in 10/10 seeds | never in 10/10 seeds |
| Recovery after the drop, old metric, R-rel / R-abs (min) [seeds] | R-rel 31.30 ± 0.90 [10/10]; R-abs 23.20 ± 0.45 [10/10]; 5 %-abs 18.80 ± 0.66 [10/10] | R-rel 8.00 ± 0.00 [10/10]; R-abs 8.00 ± 0.00 [10/10]; 5 %-abs 23.20 ± 1.25 [10/10] | R-rel – [0/10]; R-abs – [0/10]; 5 %-abs never in 10/10 seeds | R-rel – [0/10]; R-abs – [0/10]; 5 %-abs 137.50 ± 38.61 [10/10] | R-rel 35.00 ± 27.15 [10/10]; R-abs 35.00 ± 27.15 [10/10]; 5 %-abs never in 10/10 seeds | R-rel 23.00 ± 0.00 [10/10]; R-abs 23.00 ± 0.00 [10/10]; 5 %-abs never in 10/10 seeds | R-rel 23.00 ± 0.00 [10/10]; R-abs 23.00 ± 0.00 [10/10]; 5 %-abs never in 10/10 seeds |
| Recovery after the drop, joint (min) [seeds] | R-rel – [0/10]; R-abs – [0/10] | R-rel 36.00 [1/10]; R-abs 36.00 [1/10] | R-rel – [0/10]; R-abs – [0/10] | R-rel – [0/10]; R-abs – [0/10] | R-rel 46.25 ± 73.99 [4/10]; R-abs 46.25 ± 73.99 [4/10] | R-rel 53.00 ± 36.48 [10/10]; R-abs 53.00 ± 36.48 [10/10] | R-rel 23.00 ± 0.00 [7/10]; R-abs 23.00 ± 0.00 [7/10] |
| Attacker share, MirageFlow n=20 | 5.45 ± 0.60 | – | 50.52 ± 1.56 | – | – | 46.16 ± 7.20 | – |


## F4 Capture (10 seeds; 6 h after the warm-up)

| strategy | seeds | accomplices' share (%) | accomplices' capacity (%) | excess, joint (%) | excess, delay (%) | excess, old (%) | honest-majority failures (% of updates), max over seeds | movement bound: updates over e^θp / updates |
|---|---|---|---|---|---|---|---|---|
| persistent | 10 | 10.01 ± 0.20 | 9.94 | 1.80 ± 0.03 | 6.82 ± 0.13 | 1.80 ± 0.03 | 1.24 | 0/5760 |
| bait-and-switch | 10 | 9.97 ± 0.19 | 9.94 | 1.80 ± 0.03 | 6.82 ± 0.18 | 1.80 ± 0.03 | 0.00 | 0/5760 |
| extreme β=0.2 | 10 | 9.92 ± 0.20 | 9.94 | 1.80 ± 0.02 | 6.80 ± 0.14 | 1.79 ± 0.02 | 1.23 | 0/5760 |
| extreme β=0.3 | 10 | 9.83 ± 0.18 | 9.94 | 1.76 ± 0.02 | 7.45 ± 0.56 | 1.75 ± 0.02 | 2.31 | 0/5760 |


## F5 RTT distribution vs FlashFlow (24 h) and Tor fixed weights (paired, 10 seeds)

| condition | vs | p50 Ours / other (s) | p50 diff | p90 Ours / other (s) | p90 diff | p99 Ours / other (s) | p99 diff | RTT > 25 s Ours / other (%) | > 25 s diff |
|---|---|---|---|---|---|---|---|---|---|
| σ=0.67 | FlashFlow (24 h, all at once) | 0.179 ± 0.000 / 0.179 ± 0.000 | +0.0 ms, p = 1.000 | 0.283 ± 0.000 / 0.293 ± 0.000 | -10.1 ms, p = 0.000 | 0.383 ± 0.005 / 0.447 ± 0.021 | -63.4 ms, p = 0.000 | 0.002 ± 0.004 / 0.116 ± 0.108 | -0.115 pp, p = 0.041 |
| σ=0.67 | Tor (fixed weights) | 0.179 ± 0.000 / 30.481 ± 0.000 | -30301.6 ms, p = 0.000 | 0.283 ± 0.000 / 60.330 ± 1.079 | -60047.2 ms, p = 0.000 | 0.383 ± 0.005 / 90.707 ± 0.000 | -90323.3 ms, p = 0.000 | 0.002 ± 0.004 / 80.991 ± 1.749 | -80.989 pp, p = 0.000 |
| switch | FlashFlow (24 h, all at once) | 0.188 ± 0.002 / 0.240 ± 0.006 | -52.5 ms, p = 0.000 | 6.410 ± 9.076 / 30.481 ± 0.000 | -24071.4 ms, p = 0.000 | 30.481 ± 0.000 / 59.471 ± 0.000 | -28990.1 ms, p = 0.000 | 7.769 ± 1.746 / 31.817 ± 1.909 | -24.048 pp, p = 0.000 |
| switch | Tor (fixed weights) | 0.188 ± 0.002 / 30.481 ± 0.000 | -30293.2 ms, p = 0.000 | 6.410 ± 9.076 / 59.897 ± 0.642 | -53487.4 ms, p = 0.000 | 30.481 ± 0.000 / 90.707 ± 0.000 | -60225.7 ms, p = 0.000 | 7.769 ± 1.746 / 80.078 ± 1.835 | -72.309 pp, p = 0.000 |
| drop | FlashFlow (24 h, all at once) | 0.265 ± 0.004 / 30.481 ± 0.000 | -30216.0 ms, p = 0.000 | 30.481 ± 0.000 / 59.471 ± 0.000 | -28990.1 ms, p = 0.000 | 52.393 ± 3.249 / 90.707 ± 0.000 | -38313.8 ms, p = 0.000 | 27.807 ± 0.394 / 57.689 ± 0.305 | -29.882 pp, p = 0.000 |
| drop | Tor (fixed weights) | 0.265 ± 0.004 / 59.471 ± 0.000 | -59206.1 ms, p = 0.000 | 30.481 ± 0.000 / 90.707 ± 0.000 | -60225.7 ms, p = 0.000 | 52.393 ± 3.249 / 90.707 ± 0.000 | -38313.8 ms, p = 0.000 | 27.807 ± 0.394 / 91.444 ± 0.464 | -63.637 pp, p = 0.000 |


## F6 Guard guessing (σ = 0.67)

| linked circuits | guard guessed, Ours (%) | Tor fixed weights (%) |
|---|---|---|
| 200 | 3.60 ± 0.85 | 3.64 |
| 1000 | 3.60 ± 0.85 | 3.64 |


## F3 12-h aligned hourly switching (5 seeds)

| scheme | metric | first switch to end (%) | 0–3 h (%) | 3–6 h (%) | 6–9 h (%) | 9–12 h (%) |
|---|---|---|---|---|---|---|
| Ours (FINAL) | joint | 22.77 ± 2.55 | 13.19 ± 2.02 | 21.15 ± 1.37 | 25.07 ± 4.80 | 29.79 ± 5.35 |
| Ours (FINAL) | delay | 162.70 ± 45.12 | 87.25 ± 29.52 | 152.08 ± 44.39 | 180.63 ± 62.82 | 216.83 ± 87.08 |
| Ours (FINAL) | old | 16.84 ± 0.96 | 10.88 ± 1.09 | 15.76 ± 1.09 | 18.43 ± 2.32 | 20.95 ± 2.08 |
| FlashFlow (24 h, all at once) | joint | 47.56 ± 4.64 | 25.50 ± 3.18 | 47.36 ± 7.02 | 55.89 ± 7.71 | 57.37 ± 4.44 |
| FlashFlow (24 h, all at once) | delay | 679.70 ± 85.00 | 389.28 ± 44.30 | 695.57 ± 130.15 | 776.66 ± 158.44 | 797.33 ± 48.74 |
| FlashFlow (24 h, all at once) | old | 40.67 ± 3.35 | 23.05 ± 3.17 | 40.69 ± 5.15 | 47.02 ± 4.63 | 48.40 ± 3.26 |
| FlashFlow (hourly, staggered) | joint | 30.56 ± 3.47 | 19.70 ± 2.10 | 32.58 ± 9.12 | 32.90 ± 5.15 | 34.42 ± 3.64 |
| FlashFlow (hourly, staggered) | delay | 478.87 ± 65.06 | 311.60 ± 41.98 | 532.64 ± 173.58 | 498.80 ± 116.41 | 530.52 ± 50.32 |
| FlashFlow (hourly, staggered) | old | 25.59 ± 2.32 | 18.00 ± 2.19 | 26.97 ± 6.36 | 26.92 ± 2.99 | 28.32 ± 2.53 |
| PeerFlow | joint | 53.51 ± 4.06 | 53.82 ± 3.40 | 49.10 ± 6.51 | 55.19 ± 6.50 | 56.45 ± 4.28 |
| PeerFlow | delay | 796.57 ± 77.81 | 967.39 ± 102.58 | 720.90 ± 124.94 | 764.71 ± 141.29 | 782.92 ± 52.48 |
| PeerFlow | old | 45.32 ± 2.95 | 45.06 ± 1.99 | 42.19 ± 4.54 | 46.73 ± 4.00 | 47.77 ± 3.32 |


## F7 Gaming (5 seeds; attacker 5 % of relays; favour probes false-alarm 0.1)

| attack | window | middle share (%) | exit share (%) | max ratio to fair share | largest transient gain | excess, joint (%) | attacker capacity (%) |
|---|---|---|---|---|---|---|---|
| drop φ=0.2 | hours 6–8 | 0.33 ± 0.17 | 0.00 ± 0.00 | 0.07 | 0.14 | 6.41 ± 0.32 | 4.92 |
| drop φ=0.5 | hours 6–8 | 0.00 ± 0.00 | 0.00 ± 0.00 | 0.00 | 0.00 | 6.66 ± 0.22 | 4.92 |
| selective DoS | hours 6–8 | 4.86 ± 0.56 | 0.00 ± 0.00 | 0.99 | 1.12 | 3.60 ± 0.13 | 4.92 |
| favour-new f=0.5 | hours 6–8 | 2.01 ± 0.14 | 1.91 ± 0.15 | 0.41 | 0.47 | 3.75 ± 0.10 | 4.92 |
| favour-new f=0.8 | hours 6–8 | 3.03 ± 0.37 | 2.70 ± 0.31 | 0.62 | 0.95 | 2.90 ± 0.09 | 4.92 |
| favour probes a=0.8 | hours 6–8 | 5.00 ± 0.45 | 5.24 ± 0.20 | 1.04 | 1.13 | 1.88 ± 0.05 | 4.92 |
| favour probes a=0.95 | hours 6–8 | 5.64 ± 0.93 | 5.29 ± 0.16 | 1.15 | 1.43 | 2.43 ± 0.80 | 4.92 |
| favour probes a=0.99 | hours 6–8 | 5.64 ± 0.93 | 5.35 ± 0.14 | 1.15 | 1.43 | 2.44 ± 0.80 | 4.92 |
| favour tests | hours 6–8 | 5.17 ± 0.47 | 5.16 ± 0.30 | 1.05 | 1.27 | 1.93 ± 0.03 | 4.92 |
| favour tests + favour probes a=0.95 (single relay) | hours 6–8 | 0.17 ± 0.14 | 0.00 ± 0.00 | 1.46 | 3.24 | 1.91 ± 0.09 | 0.05 |
| favour members a=0.5 | hours 6–8 | 2.41 ± 0.26 | 2.56 ± 0.15 | 0.51 | 0.89 | 3.17 ± 0.19 | 4.92 |
| favour members a=0.87 | hours 6–8 | 5.62 ± 0.98 | 5.28 ± 0.16 | 1.14 | 1.44 | 2.40 ± 0.79 | 4.92 |
| dishonest members (framing) | hours 7–12 | accomplices 10.52 ± 0.45 |  | 1.05 | – | 5.38 ± 0.34 | 10.00 |
| geo spoof +50 ms | hours 6–8 | 4.90 ± 0.45 | 4.97 ± 0.29 | 1.00 | 1.11 | 1.91 ± 0.05 | 4.92 |
| baseline inflation +150 ms (first 2 h) | hours 2–8 | 4.83 ± 0.45 | 3.66 ± 0.28 | 0.98 | 1.34 | 3.20 ± 0.09 | 4.92 |
| none, single relay (fair share) | hours 6–8 | 0.12 ± 0.15 | 0.00 ± 0.00 | 1.00 | 3.20 | 1.87 ± 0.04 | 0.05 |
| none (fair share) | hours 6–8 | 4.92 ± 0.46 | 5.02 ± 0.27 | 1.00 | 1.12 | 1.87 ± 0.04 | 4.92 |


## F8 MirageFlow (5 seeds)

| attack | scheme | attacker share (%) | middle / exit (%) | attacker capacity (%) |
|---|---|---|---|---|
| MirageFlow n=5 | Ours (FINAL) | 5.21 ± 0.31 | 5.27 ± 0.54 / 5.16 ± 0.22 | 4.92 |
| MirageFlow n=5 | FlashFlow (24 h), own guards | 20.35 ± 1.01 | 20.15 ± 1.53 / 20.54 ± 1.31 | 4.92 |
| MirageFlow n=5 | Tor (sbws, 5-day), own guards | 17.82 ± 2.84 | 17.69 ± 3.48 / 17.95 ± 2.49 | 4.92 |
| MirageFlow n=20, one /24 | Ours (FINAL) | 5.45 ± 0.60 | 5.54 ± 0.93 / 5.36 ± 0.37 | 4.92 |
| MirageFlow n=20, one /24 | FlashFlow (24 h), own guards | 50.52 ± 1.56 | 50.21 ± 2.32 / 50.83 ± 2.00 | 4.92 |
| MirageFlow n=20, one /24 | FlashFlow (hourly), own guards | 50.82 ± 0.97 | 50.41 ± 1.71 / 51.23 ± 0.70 | 4.92 |
| MirageFlow n=20, one /24 | Tor (sbws, 5-day), own guards | 46.16 ± 7.20 | 44.50 ± 6.66 / 47.81 ± 8.50 | 4.92 |
| MirageFlow n=20, distinct /24s | Ours (FINAL) | 5.45 ± 0.60 | 5.54 ± 0.93 / 5.36 ± 0.37 | 4.92 |
| MirageFlow n=20 + favour probes a=0.95, one /24 | Ours (FINAL) | 14.84 ± 3.81 | 15.20 ± 3.52 / 14.48 ± 4.20 | 4.92 |
| MirageFlow n=20 + favour probes a=0.95, one /24 | FlashFlow (24 h), own guards | 50.52 ± 1.56 | 50.21 ± 2.32 / 50.83 ± 2.00 | 4.92 |
| MirageFlow n=20 + favour probes a=0.95, one /24 | FlashFlow (hourly), own guards | 50.82 ± 0.97 | 50.41 ± 1.71 / 51.23 ± 0.70 | 4.92 |
| MirageFlow n=20 + favour probes a=0.95, one /24 | Tor (sbws, 5-day), own guards | 46.16 ± 7.20 | 44.50 ± 6.66 / 47.81 ± 8.50 | 4.92 |
| MirageFlow n=20 + favour probes a=0.95, distinct /24s | Ours (FINAL) | 14.84 ± 3.81 | 15.20 ± 3.52 / 14.48 ± 4.20 | 4.92 |
| MirageFlow n=20 + favour probes a=0.95 + favour tests | Ours (FINAL) | 59.30 ± 2.19 | 61.74 ± 2.79 / 56.86 ± 4.53 | 4.92 |
| MirageFlow n=20 + favour probes a=0.95 + favour tests | FlashFlow (24 h), own guards | 50.52 ± 1.56 | 50.21 ± 2.32 / 50.83 ± 2.00 | 4.92 |
| MirageFlow n=20 + favour probes a=0.95 + favour tests | FlashFlow (hourly), own guards | 50.82 ± 0.97 | 50.41 ± 1.71 / 51.23 ± 0.70 | 4.92 |
| MirageFlow n=20 + favour probes a=0.95 + favour tests | Tor (sbws, 5-day), own guards | 46.16 ± 7.20 | 44.50 ± 6.66 / 47.81 ± 8.50 | 4.92 |
| MirageFlow n=20 + favour probes a=0.95 + favour tests, distinct /24s | Ours (FINAL) | 59.30 ± 2.19 | 61.74 ± 2.79 / 56.86 ± 4.53 | 4.92 |


## S Sensitivity to the queue curve (FINAL and FlashFlow 24 h)

| curve | seeds | condition | FINAL joint (%) | FlashFlow 24 h joint (%) | FINAL / FlashFlow RTT > 25 s (%) | FINAL / FlashFlow delay (%) | FINAL recovery old [seeds] |
|---|---|---|---|---|---|---|---|
| smooth central (Shadow spline) | 10 | σ=0.67 | 1.88 ± 0.02 | 1.43 ± 0.02 | 0.002 ± 0.004 / 0.116 ± 0.108 | 7.04 ± 0.17 / 12.19 ± 0.35 |  |
| smooth central (Shadow spline) | 10 | switch | 11.96 ± 1.13 | 23.80 ± 1.75 | 7.769 ± 1.746 / 31.817 ± 1.909 | 85.70 ± 22.39 / 360.56 ± 27.14 |  |
| smooth central (Shadow spline) | 10 | drop | 11.95 ± 0.18 | 62.10 ± 0.89 | 27.807 ± 0.394 / 57.689 ± 0.305 | 255.02 ± 3.60 / 1187.92 ± 15.62 | R-rel 31.30 ± 0.90 [10/10]; R-abs 23.20 ± 0.45 [10/10]; 5 %-abs 18.80 ± 0.66 [10/10] |
| isotonic (sensitivity) | 5 | σ=0.67 | 1.91 ± 0.05 | 1.41 ± 0.04 | 0.000 ± 0.000 / 0.134 ± 0.224 | 3.48 ± 0.20 / 8.04 ± 0.56 |  |
| isotonic (sensitivity) | 5 | switch | 12.49 ± 2.35 | 23.46 ± 3.23 | 7.979 ± 2.590 / 32.784 ± 3.392 | 77.43 ± 41.23 / 381.45 ± 50.48 |  |
| isotonic (sensitivity) | 5 | drop | 12.01 ± 0.35 | 62.51 ± 1.69 | 27.910 ± 0.173 / 57.792 ± 0.691 | 362.27 ± 8.30 / 1664.25 ± 37.34 | R-rel 32.20 ± 1.36 [5/5]; R-abs 24.00 ± 1.24 [5/5]; 5 %-abs 18.80 ± 1.36 [5/5] |
| band lower edge (low) | 5 | σ=0.67 | 1.92 ± 0.10 | 1.41 ± 0.04 | 0.000 ± 0.000 / 0.134 ± 0.224 | 7.43 ± 0.48 / 8.71 ± 0.34 |  |
| band lower edge (low) | 5 | switch | 12.85 ± 2.46 | 23.46 ± 3.23 | 7.999 ± 2.658 / 32.781 ± 3.392 | 39.56 ± 13.45 / 136.24 ± 15.78 |  |
| band lower edge (low) | 5 | drop | 12.02 ± 0.49 | 62.51 ± 1.69 | 27.472 ± 0.616 / 57.792 ± 0.691 | 93.04 ± 3.45 / 443.69 ± 9.69 | R-rel 30.00 ± 2.63 [5/5]; R-abs 22.60 ± 1.11 [5/5]; 5 %-abs 18.00 ± 0.00 [5/5] |
| band upper edge (high) | 5 | σ=0.67 | 1.86 ± 0.06 | 1.41 ± 0.04 | 0.000 ± 0.000 / 0.134 ± 0.224 | 6.15 ± 0.20 / 13.80 ± 0.84 |  |
| band upper edge (high) | 5 | switch | 12.29 ± 2.45 | 23.46 ± 3.23 | 8.141 ± 2.254 / 32.786 ± 3.392 | 120.57 ± 50.06 / 559.53 ± 72.29 |  |
| band upper edge (high) | 5 | drop | 11.93 ± 0.28 | 62.51 ± 1.69 | 28.455 ± 0.756 / 57.792 ± 0.691 | 359.26 ± 7.54 / 1676.07 ± 30.26 | R-rel 33.60 ± 1.11 [5/5]; R-abs 26.00 ± 1.52 [5/5]; 5 %-abs 20.60 ± 0.68 [5/5] |


## F9 Ablation of FINAL (3 seeds)

'− coverage' also disables the share floor.

| arm | static joint (%) | static RTT > 25 s (%) | static delay / old (%) | drop joint / old (%) | recovery old (min) [seeds] |
|---|---|---|---|---|---|
| final | 1.87 ± 0.09 | 0.000 ± 0.000 | 6.91 ± 0.37 / 1.87 ± 0.09 | 11.72 ± 0.65 / 2.02 ± 0.07 | R-rel 31.00 ± 2.48 [3/3]; R-abs 23.00 ± 0.00 [3/3]; 5 %-abs 18.33 ± 1.43 [3/3] |
| − speed tests (= DELAY-ONLY) | 9.33 ± 0.62 | 0.000 ± 0.000 | 43.32 ± 7.47 / 9.20 ± 0.65 | 14.61 ± 0.32 / 3.79 ± 0.13 | R-rel 8.00 ± 0.00 [3/3]; R-abs 8.00 ± 0.00 [3/3]; 5 %-abs 24.33 ± 1.43 [3/3] |
| − probe check | 9.06 ± 7.07 | 28.079 ± 17.462 | 225.80 ± 197.14 / 8.39 ± 6.91 | 66.89 ± 5.55 / 52.42 ± 3.44 | R-rel – [0/3]; R-abs – [0/3]; 5 %-abs never in 3/3 seeds |
| − own-traffic check | 1.87 ± 0.09 | 0.000 ± 0.000 | 6.91 ± 0.37 / 1.87 ± 0.09 | 11.72 ± 0.65 / 2.02 ± 0.07 | R-rel 31.00 ± 2.48 [3/3]; R-abs 23.00 ± 0.00 [3/3]; 5 %-abs 18.33 ± 1.43 [3/3] |
| − leg-only reading (whole probe path) | 1.98 ± 0.14 | 0.197 ± 0.846 | 8.44 ± 4.09 / 1.92 ± 0.01 | 15.88 ± 0.31 / 5.98 ± 0.71 | R-rel – [0/3]; R-abs 74.00 ± 12.71 [2/3]; 5 %-abs 57.00 ± 17.21 [3/3] |
| − step limit (band) | 1.88 ± 0.11 | 0.001 ± 0.001 | 6.91 ± 0.58 / 1.87 ± 0.11 | 11.62 ± 0.64 / 1.97 ± 0.06 | R-rel 30.67 ± 1.43 [3/3]; R-abs 23.00 ± 0.00 [3/3]; 5 %-abs 18.00 ± 0.00 [3/3] |
| − median-of-means (k = 1) | 1.48 ± 0.20 | 0.000 ± 0.000 | 8.14 ± 0.75 / 1.44 ± 0.20 | 11.20 ± 0.32 / 2.04 ± 0.18 | R-rel 40.33 ± 1.43 [3/3]; R-abs 28.00 ± 0.00 [3/3]; 5 %-abs 22.00 ± 2.48 [3/3] |
| − coverage | 3.70 ± 0.77 | 0.000 ± 0.000 | 9.36 ± 1.35 / 3.68 ± 0.76 | 14.47 ± 0.76 / 3.82 ± 0.45 | R-rel 25.67 ± 6.25 [3/3]; R-abs 25.67 ± 6.25 [3/3]; 5 %-abs 32.00 ± 4.30 [3/3] |
| − logarithmic cost (delay loss, η = 10) | 8.34 ± 0.26 | 0.010 ± 0.039 | 20.90 ± 3.18 / 8.19 ± 0.31 | 15.55 ± 2.91 / 4.12 ± 0.57 | R-rel 10.33 ± 1.43 [3/3]; R-abs 10.33 ± 1.43 [3/3]; 5 %-abs 34.00 ± 8.96 [3/3] |
| − committee-only probing (all relays probe) | 3.27 ± 0.02 | 0.000 ± 0.000 | 8.53 ± 0.57 / 3.27 ± 0.02 | 13.24 ± 0.87 / 3.49 ± 0.19 | R-rel 27.33 ± 2.87 [3/3]; R-abs 25.67 ± 1.43 [3/3]; 5 %-abs 27.33 ± 2.87 [3/3] |


## F10 Scaling (3 seeds)

| relays | condition | scheme | joint (%) | old (%) | recovery old [seeds] |
|---|---|---|---|---|---|
| 1500 | σ=0.67 | Ours (FINAL) | 1.88 ± 0.04 | 1.88 ± 0.04 |  |
| 1500 | σ=0.67 | FlashFlow (24 h) | 1.42 ± 0.03 | 1.42 ± 0.03 |  |
| 1500 | drop | Ours (FINAL) | 12.16 ± 1.30 | 2.02 ± 0.25 | R-rel 31.67 ± 2.87 [3/3]; R-abs 23.67 ± 2.87 [3/3]; 5 %-abs 19.33 ± 2.87 [3/3] |
| 1500 | drop | FlashFlow (24 h) | 62.49 ± 1.32 | 48.08 ± 1.15 | R-rel – [0/3]; R-abs – [0/3]; 5 %-abs never in 3/3 seeds |
| 3000 | σ=0.67 | Ours (FINAL) | 1.76 ± 0.03 | 1.76 ± 0.04 |  |
| 3000 | σ=0.67 | FlashFlow (24 h) | 1.41 ± 0.06 | 1.41 ± 0.06 |  |
| 3000 | drop | Ours (FINAL) | 11.83 ± 0.35 | 2.05 ± 0.02 | R-rel 33.67 ± 2.87 [3/3]; R-abs 25.33 ± 1.43 [3/3]; 5 %-abs 20.00 ± 0.00 [3/3] |
| 3000 | drop | FlashFlow (24 h) | 62.48 ± 0.12 | 47.92 ± 0.06 | R-rel – [0/3]; R-abs – [0/3]; 5 %-abs never in 3/3 seeds |


## Per-update movement bound (every FINAL run with step logs)

| item | runs | cap bound: violating updates / updates | max π̄/cap | movement bound |log(π̄'/π̄)| ≤ θp=0.25: updates over / updates | runs with any movement violation | max |log(π̄'/π̄)| |
|---|---|---|---|---|---|---|
| F1 | 40 | – (no cap) | – | 0/15360 | 0/40 | 0.250 |
| F2 | 20 | – (no cap) | – | 0/7680 | 0/20 | 0.250 |
| F4 | 40 | – (no cap) | – | 0/23040 | 0/40 | 0.250 |
| F7 | 85 | – (no cap) | – | 0/33600 | 0/85 | 0.250 |
| F8 | 50 | – (no cap) | – | 0/13440 | 0/50 | 0.250 |


## A1 Interval regret vs the regret-of-the-reference lemma bound (comparator: best relay with ≥ 0.01 % of capacity)

| run | position | interval | intervals | regret per update | bound: KL + step + bias | KL / step / bias terms | intervals with regret > bound |
|---|---|---|---|---|---|---|---|
| static σ=0.67 | middle | 1 h | 10 | 1.684 | 2.122 | 0.355 / 0.0002 / 1.767 | 0 |
| static σ=0.67 | exit | 1 h | 10 | 0.753 | 1.068 | 0.297 / 0.0001 / 0.771 | 0 |
| static σ=0 | middle | 1 h | 10 | 1.763 | 5.006 | 3.206 / 0.0002 / 1.800 | 0 |
| static σ=0 | exit | 1 h | 10 | 1.000 | 1.386 | 0.314 / 0.0001 / 1.072 | 0 |
| switching (12 h) | middle | 1 h | 55 | 2.103 | 10.285 | 8.169 / 0.0011 / 2.114 | 0 |
| switching (12 h) | middle | 3 h | 15 | 2.080 | 3.464 | 1.380 / 0.0010 / 2.083 | 0 |
| switching (12 h) | exit | 1 h | 55 | 2.181 | 2.435 | 0.254 / 0.0010 / 2.180 | 0 |
| switching (12 h) | exit | 3 h | 15 | 2.163 | 2.248 | 0.085 / 0.0010 / 2.162 | 0 |
| drop | middle | 1 h | 10 | 1.718 | 2.231 | 0.354 / 0.0015 / 1.875 | 0 |
| drop | exit | 1 h | 10 | 0.970 | 1.225 | 0.267 / 0.0009 / 0.958 | 0 |
| extreme capture β=0.2 | middle | 1 h | 50 | 1.845 | 2.267 | 0.400 / 0.0002 / 1.867 | 0 |
| extreme capture β=0.2 | middle | 3 h | 10 | 1.787 | 1.967 | 0.132 / 0.0002 / 1.835 | 0 |
| extreme capture β=0.2 | exit | 1 h | 50 | 1.164 | 1.533 | 0.316 / 0.0001 / 1.217 | 0 |
| extreme capture β=0.2 | exit | 3 h | 10 | 1.134 | 1.357 | 0.107 / 0.0001 / 1.250 | 0 |


## A1 Equilibrium gap and utilisation spread

| run | equilibrium gap after warm-up (% of |Ψ*|) | utilisation spread (CV) |
|---|---|---|
| static σ=0.67 | 0.289 | 0.144 |
| static σ=0 | 0.277 | 0.143 |
| switching (12 h) | 5.952 | 0.402 |
| drop | 1.234 | 0.375 |
| extreme capture β=0.2 | 0.292 | 0.147 |


## A2 (analysis) Implied-loss bias

| run | position | mean |Eℓ̃ − ℓ| | share-weighted | attacked relays: mean (Eℓ̃ − ℓ) |
|---|---|---|---|---|
| static σ=0.67 | mid | 0.254 ± 0.009 | 0.199 ± 0.007 | – |
| static σ=0.67 | exit | 0.213 ± 0.007 | 0.210 ± 0.006 | – |
| drop φ=0.2 | mid | 0.389 ± 0.032 | 0.242 ± 0.016 | 1.751 ± 0.242 |
| drop φ=0.2 | exit | 0.345 ± 0.031 | 0.214 ± 0.013 | 2.533 ± 0.046 |
| drop φ=0.5 | mid | 0.387 ± 0.022 | 0.237 ± 0.018 | 1.886 ± 0.248 |
| drop φ=0.5 | exit | 0.354 ± 0.031 | 0.215 ± 0.009 | 2.616 ± 0.025 |
| selective DoS | mid | 0.280 ± 0.030 | 0.190 ± 0.018 | 0.366 ± 0.212 |
| selective DoS | exit | 0.344 ± 0.035 | 0.208 ± 0.013 | 2.618 ± 0.025 |
| favour-new f=0.5 | mid | 0.349 ± 0.017 | 0.256 ± 0.021 | 1.409 ± 0.208 |
| favour-new f=0.5 | exit | 0.327 ± 0.023 | 0.254 ± 0.009 | 2.064 ± 0.122 |
| favour-new f=0.8 | mid | 0.296 ± 0.019 | 0.232 ± 0.017 | 0.310 ± 0.230 |
| favour-new f=0.8 | exit | 0.284 ± 0.013 | 0.255 ± 0.005 | 1.260 ± 0.196 |
| favour probes a=0.8 | mid | 0.259 ± 0.011 | 0.194 ± 0.006 | -0.228 ± 0.169 |
| favour probes a=0.8 | exit | 0.231 ± 0.012 | 0.218 ± 0.015 | -0.389 ± 0.223 |
| favour probes a=0.95 | mid | 0.275 ± 0.027 | 0.221 ± 0.041 | -0.428 ± 0.297 |
| favour probes a=0.95 | exit | 0.235 ± 0.017 | 0.224 ± 0.018 | -0.491 ± 0.296 |
| favour probes a=0.99 | mid | 0.272 ± 0.025 | 0.225 ± 0.038 | -0.443 ± 0.308 |
| favour probes a=0.99 | exit | 0.239 ± 0.025 | 0.224 ± 0.021 | -0.549 ± 0.355 |
| favour tests | mid | 0.250 ± 0.005 | 0.186 ± 0.016 | -0.253 ± 0.057 |
| favour tests | exit | 0.221 ± 0.014 | 0.210 ± 0.014 | -0.165 ± 0.107 |
| favour tests + favour probes a=0.95 (single relay) | mid | 0.257 ± 0.016 | 0.198 ± 0.016 | -1.666 ± 0.840 |
| favour tests + favour probes a=0.95 (single relay) | exit | 0.207 ± 0.014 | 0.200 ± 0.008 | – |
| favour members a=0.5 | mid | 0.301 ± 0.013 | 0.241 ± 0.028 | 0.665 ± 0.156 |
| favour members a=0.5 | exit | 0.274 ± 0.013 | 0.247 ± 0.008 | 1.124 ± 0.131 |
| favour members a=0.87 | mid | 0.276 ± 0.014 | 0.225 ± 0.030 | -0.394 ± 0.257 |
| favour members a=0.87 | exit | 0.233 ± 0.018 | 0.222 ± 0.016 | -0.453 ± 0.276 |
| geo spoof +50 ms | mid | 0.247 ± 0.005 | 0.191 ± 0.005 | -0.002 ± 0.081 |
| geo spoof +50 ms | exit | 0.219 ± 0.026 | 0.217 ± 0.015 | 0.047 ± 0.077 |
| baseline inflation +150 ms (first 2 h) | mid | 0.254 ± 0.004 | 0.193 ± 0.010 | 0.040 ± 0.055 |
| baseline inflation +150 ms (first 2 h) | exit | 0.203 ± 0.009 | 0.194 ± 0.011 | 0.124 ± 0.047 |
| none, single relay (fair share) | mid | 0.248 ± 0.010 | 0.192 ± 0.007 | 0.184 ± 0.733 |
| none, single relay (fair share) | exit | 0.211 ± 0.014 | 0.207 ± 0.008 | – |
| none (fair share) | mid | 0.248 ± 0.010 | 0.192 ± 0.007 | -0.011 ± 0.058 |
| none (fair share) | exit | 0.211 ± 0.014 | 0.207 ± 0.008 | 0.013 ± 0.102 |
| extreme capture β=0.2 | mid | 0.237 ± 0.007 | 0.179 ± 0.010 | -0.012 ± 0.036 |
| extreme capture β=0.2 | exit | 0.196 ± 0.007 | 0.188 ± 0.008 | 0.012 ± 0.055 |


## A4 (analysis) Real-network costs

| quantity | value |
|---|---|
| probe share of relay-carried traffic (%) | 0.188 |
| speed / spare-capacity test share (%) | 0.0328 |
| agreement share (%) (200 members × 41.2 KB/s) | 0.0104 |
| total overhead (%) | 0.231 |
| probes sent per member (KB/s), middle / exit | 304.0 / 308.0 |
| probe traffic received per probed relay (KB/s), mean / max | 9.52 / 135.2 |
| agreement: KB/s per member / latency per 150-s period | 41.2 / 4.9 s (interactive consistency, 100 members per position; final2 A4) |
| client proof per circuit (Merkle leaf 64 B + path 448 B per hop; guard, middle, exit ×3 for the exit; 64-B signature) | 2.62 KB (6 cells) |
| real network: probe bytes / client bytes per (guard member, middle relay) pair per period, median (members by seats) | 0.024 |
| same, smallest seat-decile members | 2.780 |
| spare-capacity tests (15 circuits × 1.1 MB/s, 30 s, daily): share at ρ = 0.5 (%) | 0.0312 |
| relays whose spare at ρ = 0.5 exceeds 16.5 MB/s (%) / their capacity (%) | 12.0 / 33.7 |


## C7 Cold start from consensus weights (10 seeds)

| σ | metric | first 10 min (%) | measurement level (%) | time to within 1 pp (h) | stuck idle-looking relay-hours (h ≥ 2), total over seeds |
|---|---|---|---|---|---|
| 0 | joint | 3.54 | 1.85 | 2.16 | 0 |
| 0 | old | 3.53 | 1.85 | 2.16 | 0 |
| 0.67 | joint | 54.13 | 1.88 | 3.10 | 0 |
| 0.67 | old | 46.28 | 1.88 | 3.10 | 0 |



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


## CHECKPOINT 3 — FINAL headline on report seeds 3000–3009 (95 % CIs), scored on the pilot targets

FINAL = `{'probe_timing': 'lifetime', 'committee_probe': True, 'cp_budget': 1000, 'committee_size': 100, 'ref_theta_guard': 0.25, 'ref_theta_middle': 0.25, 'aggregate_rule': 'median', 'ref_period': 15, 'loss': 'logutil', 'eta': 1.0, 'mom_k': 8, 'rho_floor': 0.02, 'probe_size': 0.003399604743083004, 'guard_period': 360, 'guard_warm': 2160, 'guard_rule': 'avg_ref', 'cover_r': 15, 'ref_clip': True, 'share_floor': True, 'reading': 'anchored', 'pm_E': 6, 'pm_leg_only': True, 'an_hot_q': 0.0158815, 'an_simple': True, 'an_ot_thr': 0.9, 'an_ot_min': 300.0, 'an_rmax': 5.0, 'an_retest_lo': 150, 'an_retest_hi': 210, 'an_khat': True, 'an_ot_win': 4, 'an_ot_minc': 3, 'an_fp_from': 2160, 'an_ot_check': False}`

| scheme | condition | excess, joint (%) | RTT > 25 s (%) | p90 RTT (s) | mean RTT (s) | excess, delay (%) | excess, old (%) | recovery, 5 %-absolute old (min) [seeds] (headline) | recovery joint / old (min) [seeds] | FINAL − scheme, joint |
|---|---|---|---|---|---|---|---|---|---|---|
| Ours (FINAL) | σ=0.67 | 1.88 ± 0.02 | 0.002 ± 0.004 | 0.283 ± 0.000 | 0.183 ± 0.001 | 7.04 ± 0.17 | 1.88 ± 0.02 |  |  |  |
| Ours (FINAL) | switch | 11.96 ± 1.13 | 7.769 ± 1.746 | 6.410 ± 9.076 | 2.862 ± 0.569 | 85.70 ± 22.39 | 9.90 ± 0.80 |  |  |  |
| Ours (FINAL) | drop | 11.95 ± 0.18 | 27.807 ± 0.394 | 30.481 ± 0.000 | 9.863 ± 0.139 | 255.02 ± 3.60 | 2.04 ± 0.04 | 18.80 ± 0.66 [10/10] | R-rel – [0/10]; R-abs – [0/10] / R-rel 31.30 ± 0.90 [10/10]; R-abs 23.20 ± 0.45 [10/10]; 5 %-abs 18.80 ± 0.66 [10/10] |  |
| Ours (DELAY-ONLY) | σ=0.67 | 9.16 ± 0.15 | 0.001 ± 0.001 | 0.314 ± 0.004 | 0.222 ± 0.004 | 41.92 ± 1.64 | 9.08 ± 0.14 |  |  | -7.28 pp, p = 0.000 |
| Ours (DELAY-ONLY) | switch | 16.23 ± 1.03 | 8.547 ± 1.591 | 11.139 ± 10.253 | 3.148 ± 0.500 | 107.92 ± 21.37 | 13.89 ± 0.96 |  |  | -4.27 pp, p = 0.000 |
| Ours (DELAY-ONLY) | drop | 14.65 ± 0.30 | 33.943 ± 2.238 | 37.071 ± 1.869 | 15.954 ± 1.178 | 307.78 ± 5.69 | 3.61 ± 0.17 | 23.20 ± 1.25 [10/10] | R-rel 36.00 [1/10]; R-abs 36.00 [1/10] / R-rel 8.00 ± 0.00 [10/10]; R-abs 8.00 ± 0.00 [10/10]; 5 %-abs 23.20 ± 1.25 [10/10] | -2.70 pp, p = 0.000 |
| FlashFlow (24 h, all at once) | σ=0.67 | 1.43 ± 0.02 | 0.116 ± 0.108 | 0.293 ± 0.000 | 0.229 ± 0.031 | 12.19 ± 0.35 | 1.43 ± 0.02 |  |  | +0.45 pp, p = 0.000 |
| FlashFlow (24 h, all at once) | switch | 23.80 ± 1.75 | 31.817 ± 1.909 | 30.481 ± 0.000 | 11.366 ± 0.748 | 360.56 ± 27.14 | 21.61 ± 1.74 |  |  | -11.84 pp, p = 0.000 |
| FlashFlow (24 h, all at once) | drop | 62.10 ± 0.89 | 57.689 ± 0.305 | 59.471 ± 0.000 | 22.668 ± 0.165 | 1187.92 ± 15.62 | 47.56 ± 0.48 | never in 10/10 seeds | R-rel – [0/10]; R-abs – [0/10] / R-rel – [0/10]; R-abs – [0/10]; 5 %-abs never in 10/10 seeds | -50.15 pp, p = 0.000 |
| FlashFlow (hourly, staggered) | σ=0.67 | 1.40 ± 0.02 | 0.072 ± 0.066 | 0.293 ± 0.000 | 0.219 ± 0.024 | 11.48 ± 0.47 | 1.40 ± 0.02 |  |  | +0.49 pp, p = 0.000 |
| FlashFlow (hourly, staggered) | switch | 20.68 ± 1.43 | 26.579 ± 1.397 | 30.481 ± 0.000 | 9.343 ± 0.514 | 318.18 ± 27.02 | 18.54 ± 1.33 |  |  | -8.71 pp, p = 0.000 |
| FlashFlow (hourly, staggered) | drop | 48.86 ± 1.36 | 34.154 ± 0.321 | 30.481 ± 0.000 | 17.906 ± 0.501 | 938.31 ± 25.53 | 35.51 ± 1.39 | 137.50 ± 38.61 [10/10] | R-rel – [0/10]; R-abs – [0/10] / R-rel – [0/10]; R-abs – [0/10]; 5 %-abs 137.50 ± 38.61 [10/10] | -36.91 pp, p = 0.000 |
| PeerFlow | σ=0.67 | 4.37 ± 0.30 | 0.189 ± 0.144 | 0.299 ± 0.004 | 0.274 ± 0.052 | 20.96 ± 1.09 | 4.37 ± 0.30 |  |  | -2.48 pp, p = 0.000 |
| PeerFlow | switch | 67.25 ± 5.60 | 69.630 ± 1.387 | 59.471 ± 0.000 | 30.719 ± 0.825 | 1248.98 ± 140.60 | 49.97 ± 2.47 |  |  | -55.29 pp, p = 0.000 |
| PeerFlow | drop | 91.26 ± 8.92 | 75.848 ± 1.683 | 59.471 ± 0.000 | 34.006 ± 1.082 | 1618.09 ± 138.56 | 58.57 ± 1.66 | never in 10/10 seeds | R-rel 46.25 ± 73.99 [4/10]; R-abs 46.25 ± 73.99 [4/10] / R-rel 35.00 ± 27.15 [10/10]; R-abs 35.00 ± 27.15 [10/10]; 5 %-abs never in 10/10 seeds | -79.31 pp, p = 0.000 |
| Tor (sbws, 5-day averaging) | σ=0.67 | 33.19 ± 2.68 | 64.429 ± 2.346 | 59.471 ± 0.000 | 26.772 ± 1.332 | 714.07 ± 67.52 | 29.95 ± 1.90 |  |  | -31.30 pp, p = 0.000 |
| Tor (sbws, 5-day averaging) | switch | 82.51 ± 7.33 | 78.165 ± 1.171 | 59.471 ± 0.000 | 36.538 ± 0.984 | 1550.76 ± 178.12 | 63.49 ± 4.38 |  |  | -70.55 pp, p = 0.000 |
| Tor (sbws, 5-day averaging) | drop | 62.48 ± 7.56 | 84.706 ± 1.231 | 86.967 ± 7.049 | 51.124 ± 1.490 | 1124.69 ± 120.17 | 34.75 ± 2.67 | never in 10/10 seeds | R-rel 53.00 ± 36.48 [10/10]; R-abs 53.00 ± 36.48 [10/10] / R-rel 23.00 ± 0.00 [10/10]; R-abs 23.00 ± 0.00 [10/10]; 5 %-abs never in 10/10 seeds | -50.54 pp, p = 0.000 |
| Tor (fixed weights) | σ=0.67 | 58.38 ± 5.37 | 80.991 ± 1.749 | 60.330 ± 1.079 | 38.964 ± 1.524 | 1327.34 ± 128.88 | 50.32 ± 4.30 |  |  | -56.50 pp, p = 0.000 |
| Tor (fixed weights) | switch | 88.74 ± 10.18 | 80.078 ± 1.835 | 59.897 ± 0.642 | 38.333 ± 1.561 | 1721.80 ± 251.76 | 68.03 ± 5.05 |  |  | -76.78 pp, p = 0.000 |
| Tor (fixed weights) | drop | 76.70 ± 6.82 | 91.444 ± 0.464 | 90.707 ± 0.000 | 50.897 ± 0.996 | 1400.93 ± 110.51 | 46.11 ± 4.48 | never in 10/10 seeds | R-rel 23.00 ± 0.00 [7/10]; R-abs 23.00 ± 0.00 [7/10] / R-rel 23.00 ± 0.00 [10/10]; R-abs 23.00 ± 0.00 [10/10]; 5 %-abs never in 10/10 seeds | -64.76 pp, p = 0.000 |


Targets (attack targets are scored in the campaign report from F7/F8):

- static joint vs FlashFlow 24 h: 1.88 ± 0.02 vs 1.43 ± 0.02 (+0.45 pp; paired p = 0.000): amber
- RTT > 25 s static vs FlashFlow 24 h: 0.002 vs 0.116 %: green
- switching joint vs FlashFlow hourly: 11.96 ± 1.13 vs 20.68 ± 1.43 (-8.71 pp): green
- recovery, 5 %-absolute old (headline): mean 18.8 min, worst seed 20.0 min [10/10]: green (alongside: R-rel 31.30 ± 0.90 [10/10]; R-abs 23.20 ± 0.45 [10/10]) — rescored 2026-11-29 with the registered 5 %-absolute rule (amendment 4); CK first printed the pre-amendment R-rel line "recovery old, max over seeds: 33.0 min [10/10]: amber", see log_CK.txt
- overhead: 0.231 % (probes 0.188, tests 0.033, agreement 0.0104): green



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



# SELECTION (final round, part 2)

Rule: Selection (amendment 5, replaces Step 2): candidates A6s−own, A6s, A6+a, A5u. Exclude any candidate whose common absolute recovery exceeds 20 min or never happens in any seed. Exclude A6s if its own-traffic false-positive rate exceeds 1 %. Among the rest: most green targets (6 targets: static, tail, switching, recovery (common absolute), overhead, worst attack); ties by static joint excess, then recovery time. If A6s and A6s−own have the same greens and are within 0.2 pp static and 3 min recovery, choose A6s−own. If none recovers within 20 min in every seed: the one with the shortest worst-seed recovery among those within 1 pp of FlashFlow (24 h) statically; if none, DELAY-ONLY.

Quick-check greens: {'A6s−own': 2, 'A6s': 3, 'A6+a': 3, 'A5u': 3, 'A4+A5 (synchronised; INFEASIBLE)': 2, 'DELAY-ONLY': 3}

**FINAL = A6s−own** — no candidate recovers within 20 min in every seed (excluded: {'A6s−own': 'recovery > 20 min', 'A6s': 'recovery > 20 min; own-traffic FP > 1 %', 'A6+a': 'recovery > 20 min', 'A5u': 'recovery > 20 min'}); shortest worst-seed recovery within 1 pp of FlashFlow: A6s−own

`{'probe_timing': 'lifetime', 'committee_probe': True, 'cp_budget': 1000, 'committee_size': 100, 'ref_theta_guard': 0.25, 'ref_theta_middle': 0.25, 'aggregate_rule': 'median', 'ref_period': 15, 'loss': 'logutil', 'eta': 1.0, 'mom_k': 8, 'rho_floor': 0.02, 'probe_size': 0.003399604743083004, 'guard_period': 360, 'guard_warm': 2160, 'guard_rule': 'avg_ref', 'cover_r': 15, 'ref_clip': True, 'share_floor': True, 'reading': 'anchored', 'pm_E': 6, 'pm_leg_only': True, 'an_hot_q': 0.0158815, 'an_simple': True, 'an_ot_thr': 0.9, 'an_ot_min': 300.0, 'an_rmax': 5.0, 'an_retest_lo': 150, 'an_retest_hi': 210, 'an_khat': True, 'an_ot_win': 4, 'an_ot_minc': 3, 'an_fp_from': 2160, 'an_ot_check': False}`

DELAY-ONLY = `{'probe_timing': 'lifetime', 'committee_probe': True, 'cp_budget': 1000, 'committee_size': 100, 'ref_theta_guard': 0.25, 'ref_theta_middle': 0.25, 'aggregate_rule': 'median', 'ref_period': 15, 'loss': 'logutil', 'eta': 0.5, 'mom_k': 8, 'rho_floor': 0.02, 'probe_size': 0.003399604743083004, 'guard_period': 360, 'guard_warm': 2160, 'guard_rule': 'avg_ref', 'cover_r': 15, 'ref_clip': True, 'share_floor': True, 'reading': 'pathmin', 'pm_E': 6, 'pm_leg_only': True, 'logdelay': True}`


Earlier selection (A4 + synchronised A5 cap; infeasible) is superseded; its Phase-B runs are kept as the fallback.



## Deviations and post-hoc decisions (final round, part 2)

1. C1 stopped at 20/40 runs when the disk filled (ENOSPC, 2026-11-29 18:21); snapshots deleted by the user; restarted from the cache (finished runs reused). The restart chain dropped the QC _V1 copy step (it would have overwritten the V1 files).
2. The first quick check (QC, V1) crashed in its report on a zero fair share and wrote no tables; QUICK_CHECK.md's pointer to QUICK_CHECK_V1.md has no file behind it.
3. CK scored recovery with the pre-amendment R-rel rule (33.0 min, amber); rescored with the registered 5 %-absolute rule (mean 18.8, worst 20.0 min, green) at the user's instruction; PILOT_REPORT.md corrected with a note, log_CK.txt left as the record.
4. The first Breport crashed in fig_capture (5 hard-coded labels, 4 strategies); labels now follow CAPS.
5. F8 'MirageFlow + favour probes' baseline rows (FlashFlow, sbws) had no scanner inflation (measured.py applied it only to the plain MirageFlow kind): FlashFlow showed 4.86 % instead of ~50 %. Fixed behind the opt-in key scanner_infl and rerun; FlashFlow hourly added.
6. MirageFlow placement (one /24 vs distinct /24s) is recorded but read by nothing in FINAL: the runs are bit-identical and reported once.
7. Added after the campaign had started (user): the three-way attack (C4), the Douceur-style options group24 / synctest (D), synctest-r (DR), synctest-rf (DF), synctest-cc and the CHOICE rule, and the simplification rule (S); each registered in choices.json before its runs.
8. Retest cap (hot-relay retests cannot raise ĉ above the last synchronised value) added by Claude to the synchronised options so retests do not reopen the attack; written into D_options before the runs.
9. Metric correction for the synchronised options (window round left out; literal figures alongside) approved by the user AFTER seeing the synctest result (DR_metric).
10. synctest-r missed its pre-registered adopt rule only on recovery (21.0 vs 19.0 min worst seed, limit +1 min). The later CHOICE rule (set by the user after seeing that result) allows +2 min; under CHOICE no synchronised candidate qualified anyway (synctest-r was not a CHOICE candidate; synctest-rf failed static by +1.03 pp and recovery by 17 min; synctest-cc failed by +73 pp).
11. Tester assignment for the feasible window changed before registration: a weight-proportional draw left about half the testers over-subscribed (honest median ĉ/c = 0.71 in a smoke run); registered with assignment in proportion to remaining capacity.
12. The DF/S chain was stopped mid-way to insert synctest-cc and the CHOICE rule; its S ablations had already run (23:20–23:28) on FINAL-v1, which is the configuration the CHOICE rule then selected, so they were reused (identical cache keys; S rule registered at a563739).
13. synctest-cc's capped credit (ĉ ≤ s/(1 − r)) underestimates every honest relay above utilisation r: static excess 74.8 % (r = 0.5). This is the specified formula, not a bug; reported as evaluated and rejected.
14. DESIGN.md Part 4 describes FINAL-v1 (daily staggered committee tests) because no synchronised candidate qualified; the synchronised window is described as the evaluated defence.
15. fig_gaming redrawn as each attack's ratio to its own fair share (the old bars compared single-relay and framing attacks with the 5-relay passive line).
16. Shadow-derived numbers in main.tex (Spearman, AUC, T3, S3) were not rerun tonight.
17. The partial combination 'probes + tests' is now measured on the attacker's relays (1.91×) beside the earlier single-relay proxy (1.46×).


# D: Douceur-style test options and baselines against the three-way attack

Rule: Douceur-style options (user, 2026-11-29 ~21:30 CT; Douceur 2002: resource tests must be simultaneous to resist Sybil identities), alternatives to FINAL's daily staggered tests; co-resident relays tested in the same slot share their machine (each reads its capacity-proportional share, also when prioritising tests). (a) group24 (key an_group24): relays sharing a /24 (IPv6 /48) are tested in the same slot (scheduled tests and retests take the whole /24); otherwise unchanged. Only the MirageFlow clusters share a /24 in the model (placement (i)); honest relays' /24s are not in the data and, as separate machines, would read the same. (b) synctest (key an_sync): once per 24 h at a random round revealed as it starts, all relays are tested in the same 10-s round by k = 3 peer testers drawn ∝ consensus weight from the public seed (idealised to saturate the relay); each reads the relay's spare capacity under its user load (its whole share if it prioritises tests) with error LN(0.056); ĉ = median of the 3 reports + ŷ; the window adds every relay's capacity as test load for that round (the users' 10-s capacity loss); hot-relay retests unchanged but cannot raise ĉ above the last synchronised value (added so retests do not reopen the attack); the round-0 test is synchronised without window load. Dishonest testers (synctest test): the attacker relays, 20 % of relays by weight (adversary frac 0.2), report 3× for accomplices and 0.3× for honest relays. Probes, committee, learner, own-traffic setting and step limit unchanged (= FINAL, A6s−own).

Rule: Tests per option (report seeds 3000–3004): MirageFlow n = 20 alone, + favour probes a = 0.95, + favour probes a = 0.95 + favour tests, each with the clusters (i) in one /24 and (ii) across /24s, and passive (frac 0.05) for the option's own fair share; synctest also: dishonest testers and its passive frac-0.2 reference (paired seeds). Honest check (3000–3002): static σ = 0.67, switching and drop for each option and FINAL (same configs). Window cost (synctest, 3000–3002, static σ = 0.67, first window forced at 7 h): joint and old excess in the window round and the 10 min after it, minus the 10 min before. Test traffic: analytic, as for FINAL's overhead. Attack ratio: max over middle/exit of the attacker's share (hours 6–8) ÷ the option's passive share. Dishonest testers: accomplices = their share ÷ their passive-reference share (max over middle/exit); honest loss = capacity-weighted mean over honest relays of max(0, 1 − s_u / s_u^passive), s_u = the relay's mean middle + exit list share after the warm-up, per seed, then the mean over seeds; also the fraction of honest relays losing > 10 %.

Rule: Adopt rule (one, or neither): synctest if the three-way attack ≤ 2× fair share under BOTH (i) and (ii); dishonest testers ≤ 1.5× for accomplices and honest loss ≤ 10 %; static and switching joint excess ≤ FINAL + 0.1 pp and worst-seed recovery (5 %-absolute) ≤ FINAL + 1 min on the same 3 seeds. Otherwise group24 if the three-way attack ≤ 2× under (i) and the same honest conditions ((ii) reported as the stated limitation). Otherwise neither (FINAL unchanged; the three-way attack is the stated limitation, beside the baselines' numbers). If an option is adopted: FINAL's F1/F2/F4/F7 numbers kept if the 3-seed honest check confirms them (the conditions above), the F8 rows for Ours replaced by the option's, DESIGN.md updated.

Rule: Baselines against the three-way attack (report seeds 3000–3004): FlashFlow (24 h), FlashFlow (hourly, staggered) and sbws (5-day), own guards, against MirageFlow n = 20 that also recognises probes (a = 0.95) and prioritises measurement traffic (their natural analogue of favour tests; in the model a MirageFlow cluster already gives the measured relay the whole link, so it is the same inflation ×20). Fix found while setting this up: the existing F8 'MirageFlow + favour probes' baseline rows had no scanner inflation (measured.py applied it only to the plain MirageFlow kind); rerun with the fix (key scanner_infl) for all three baselines, and MirageFlow n = 20 alone added for FlashFlow hourly.


## Attacks (5 seeds; ratio = max over middle/exit of share ÷ the scheme's passive share; middle / exit share %)

| attack | placement | FINAL (A6s−own) | group24 | synctest |
|---|---|---|---|---|
| MirageFlow n=20 | (i) one /24 | 1.13× (5.54 ± 0.93 / 5.36 ± 0.37) | 1.12× (5.52 ± 1.04 / 5.49 ± 0.52) | 1.08× (5.25 ± 0.74 / 5.43 ± 0.61) |
| MirageFlow n=20 | (ii) distinct /24s | 1.13× (5.54 ± 0.93 / 5.36 ± 0.37) [= (i): nothing groups by subnet] | 1.13× (5.54 ± 0.93 / 5.36 ± 0.37) | 1.08× (5.25 ± 0.74 / 5.43 ± 0.61) |
| MirageFlow n=20 + favour probes a=0.95 | (i) one /24 | 3.09× (15.20 ± 3.52 / 14.48 ± 4.20) | 2.38× (11.68 ± 2.91 / 10.79 ± 1.98) | 3.02× (14.70 ± 5.73 / 15.05 ± 5.98) |
| MirageFlow n=20 + favour probes a=0.95 | (ii) distinct /24s | 3.09× (15.20 ± 3.52 / 14.48 ± 4.20) [= (i): nothing groups by subnet] | 3.09× (15.20 ± 3.52 / 14.48 ± 4.20) | 3.02× (14.70 ± 5.73 / 15.05 ± 5.98) |
| MirageFlow n=20 + favour probes a=0.95 + favour tests | (i) one /24 | 12.56× (61.74 ± 2.79 / 56.86 ± 4.53) | 3.73× (18.36 ± 2.83 / 17.65 ± 1.66) | 4.56× (22.20 ± 3.56 / 22.01 ± 5.55) |
| MirageFlow n=20 + favour probes a=0.95 + favour tests | (ii) distinct /24s | 12.56× (61.74 ± 2.79 / 56.86 ± 4.53) [= (i): nothing groups by subnet] | 12.56× (61.74 ± 2.79 / 56.86 ± 4.53) | 4.56× (22.20 ± 3.56 / 22.01 ± 5.55) |


## synctest: dishonest testers (5 seeds, paired with the passive frac-0.2 reference)

| accomplices (20 % by weight): share ÷ passive share | honest loss, capacity-weighted (%) | honest relays losing > 10 % (%) | honest relays with a dishonest median per test (%) | accomplices with a dishonest median per test (%) |
|---|---|---|---|---|
| 1.01× (20.14 ± 0.96 / 20.32 ± 0.48) | 3.84 | 14.2 | 10.0 | 9.1 |


## Honest check (report seeds 3000–3002, same configs for FINAL)

| version | static σ=0.67 joint (%) | switching joint (%) | drop: 5 %-abs recovery, worst / mean (min) | RTT > 25 s static (%) | within 0.1 pp / 1 min of FINAL | windows in hours 6–8 [seeds] | static joint, window rounds left out (%) (not the rule; the window's test load counts as load in that round) |
|---|---|---|---|---|---|---|---|
| FINAL | 1.87 ± 0.09 (+0.00 pp) | 12.41 ± 6.02 (+0.00 pp) | 19.0 / 18.3 (FINAL 19.0) | 0.000 ± 0.000 | yes | 0 | 1.87 |
| group24 | 1.87 ± 0.09 (+0.00 pp) | 12.41 ± 6.02 (+0.00 pp) | 19.0 / 18.3 (FINAL 19.0) | 0.000 ± 0.000 | yes | 0 | 1.87 |
| synctest | 2.38 ± 1.33 (+0.50 pp) | 11.54 ± 4.03 (-0.87 pp) | 41.0 / 27.3 (FINAL 19.0) | 0.002 ± 0.003 | no | 2 | 1.92 |


## synctest: the daily window's cost to users (static σ = 0.67, 3 seeds, window forced at 7 h)

| seed | window round (h) | joint excess in the window round (%) | joint excess, 10 min after − 10 min before (pp) | old excess, 10 min after − 10 min before (pp) |
|---|---|---|---|---|
| 3000 | 7.00 | 492.4 | +1.141 | +1.140 |
| 3001 | 7.00 | 492.1 | +1.163 | +1.163 |
| 3002 | 7.00 | 492.3 | +1.171 | +1.171 |


Capacity users lose: 10 s per 24 h = 0.0116 % of capacity-time. Test traffic: every relay saturated for 10 s/day, carried by the tested relay and its testers: 2 × Σc × 10 s ÷ relay-carried bytes (0.5 × Σc × 86400 s) = 0.0463 % of relay-carried bytes, replacing FINAL's committee tests (0.033 %); group24's test traffic equals FINAL's (same tests, rescheduled). Hot-relay retests add the same as in FINAL.


## Baselines against the three-way attack (5 seeds; scanner inflation fixed for combined attacks)

| scheme | attack | attacker share (%) | middle / exit (%) | ratio to fair share (FINAL's passive) |
|---|---|---|---|---|
| FlashFlow (24 h) | three-way | 50.52 ± 1.56 | 50.21 ± 2.32 / 50.83 ± 2.00 | 10.22 |
| FlashFlow (24 h) | MirageFlow + favour probes | 50.52 ± 1.56 | 50.21 ± 2.32 / 50.83 ± 2.00 | 10.22 |
| FlashFlow (24 h) | MirageFlow n=20 | 50.52 ± 1.56 | 50.21 ± 2.32 / 50.83 ± 2.00 | 10.22 |
| FlashFlow (hourly) | three-way | 50.82 ± 0.97 | 50.41 ± 1.71 / 51.23 ± 0.70 | 10.26 |
| FlashFlow (hourly) | MirageFlow + favour probes | 50.82 ± 0.97 | 50.41 ± 1.71 / 51.23 ± 0.70 | 10.26 |
| FlashFlow (hourly) | MirageFlow n=20 | 50.82 ± 0.97 | 50.41 ± 1.71 / 51.23 ± 0.70 | 10.26 |
| Tor (sbws, 5-day) | three-way | 46.16 ± 7.20 | 44.50 ± 6.66 / 47.81 ± 8.50 | 9.53 |
| Tor (sbws, 5-day) | MirageFlow + favour probes | 46.16 ± 7.20 | 44.50 ± 6.66 / 47.81 ± 8.50 | 9.53 |
| Tor (sbws, 5-day) | MirageFlow n=20 | 46.16 ± 7.20 | 44.50 ± 6.66 / 47.81 ± 8.50 | 9.53 |


## Decision

synctest: three-way 4.56× (i) / 4.56× (ii), dishonest testers 1.01× / honest loss 3.84 %, honest check fails; group24: three-way 3.73× (i) / 12.56× (ii), honest check ok.

**ADOPT: neither**



# DR: synctest-r (FlashFlow's reservation rule in the synchronised window)

Rule: synctest-r (user, 2026-11-29 ~22:20 CT, after the D result; FINAL unchanged unless it passes) = synctest plus FlashFlow's reservation rule (key an_sync_r = 0.25): in the daily synchronised 10-s window every relay limits user traffic to r = 0.25 of its capacity (honest relays comply: the test gets c − min(y, r·c); a relay that prioritises tests drops its users: the test gets its whole share, co-resident relays sharing their machine); ĉ_u = median over the k = 3 testers of (test rate ÷ (1 − r)), no ŷ term; window load (1 − r)·c per honest relay, c per test-favouring relay; hot-relay retests cannot raise ĉ above the last synchronised value; probes, committee, learner and step limit unchanged. An idle relay (y < r·c) reads up to c/(1 − r) by the same rule.

Rule: Metric correction (user-approved 2026-11-29 ~22:20 CT, made after seeing the synctest result), for synctest and synctest-r: the window round is left out of the efficiency metrics (each per-round series takes the preceding round's value there, equivalent to leaving the round out) so test traffic does not count as user load; the rounds after it stay in. The literal-rule figures are reported alongside; the window's user-visible cost is reported separately.

Rule: Tests (report seeds 3000–3004): three-way attack (MirageFlow n = 20 + favour probes a = 0.95 + favour tests) under (i) one /24 and (ii) distinct /24s; favour probes a = 0.95 + favour tests by the attacker's relays (frac 0.05) without co-residence, also run for FINAL to replace the single-relay proxy; dishonest testers (paired with passive frac 0.2); MirageFlow n = 20 alone; passive (fair share). Honest check (3000–3002): static σ = 0.67, switching, drop, window excluded. Window cost: static σ = 0.67, first window forced at 7 h, 3 seeds.

Rule: Adopt synctest-r into FINAL if the three-way attack ≤ 2× fair share under both (i) and (ii); dishonest testers ≤ 1.5× for accomplices and honest loss ≤ 10 %; static and switching joint excess ≤ FINAL + 0.1 pp and worst-seed 5 %-absolute recovery ≤ FINAL + 1 min (window excluded). If adopted: FINAL's F1/F2/F4/F7 kept if the honest check confirms them, F8 rows replaced, DESIGN.md and paper_numbers.md updated with the bound (inflation ≤ 1/(1 − r) = 1.33×, following FlashFlow; simultaneity following Douceur 2002). If not: the three options side by side in paper_numbers.md with the baselines, FINAL unchanged.


## Attacks (5 seeds; ratio = max over middle/exit of share ÷ the scheme's passive share)

| attack | placement | FINAL | group24 | synctest | synctest-r |
|---|---|---|---|---|---|
| three-way | (i) one /24 | 12.56× | 3.73× (18.36 ± 2.83 / 17.65 ± 1.66) | 4.56× (22.20 ± 3.56 / 22.01 ± 5.55) | 1.44× (6.92 ± 1.05 / 6.95 ± 0.48) |
| three-way | (ii) distinct /24s | 12.56× | 12.56× (61.74 ± 2.79 / 56.86 ± 4.53) | 4.56× (22.20 ± 3.56 / 22.01 ± 5.55) | 1.44× (6.92 ± 1.05 / 6.95 ± 0.48) |
| MirageFlow n=20 alone | (i) one /24 | 1.13× | 1.12× (5.52 ± 1.04 / 5.49 ± 0.52) | 1.08× (5.25 ± 0.74 / 5.43 ± 0.61) | 1.05× (5.05 ± 0.46 / 5.09 ± 0.25) |
| probes + tests, no co-residence (attacker's relays) | – | 1.91× | – | – | 1.42× (6.83 ± 0.75 / 6.97 ± 0.58) |


## synctest-r: dishonest testers (5 seeds, paired with passive frac 0.2)

| accomplices: share ÷ passive share | honest loss, capacity-weighted (%) | honest relays losing > 10 % (%) |
|---|---|---|
| 1.07× (21.16 ± 0.65 / 20.99 ± 0.67) | 7.67 | 17.4 |


## Honest check (3000–3002; same configs for FINAL)

| version | metric | static σ=0.67 joint (%) | switching joint (%) | drop: 5 %-abs recovery, worst / mean (min) | RTT > 25 s static (%) | within 0.1 pp / 1 min |
|---|---|---|---|---|---|---|
| FINAL | – | 1.87 ± 0.09 (+0.00 pp) | 12.41 ± 6.02 (+0.00 pp) | 19.0 / 18.3 (FINAL 19.0) | 0.000 ± 0.000 | yes |
| synctest | window excluded (rule) | 1.92 ± 0.45 (+0.05 pp) | 11.25 ± 3.91 (-1.17 pp) | 21.0 / 19.7 (FINAL 19.0) | 0.002 ± 0.003 | no |
| synctest | literal | 2.38 ± 1.33 (+0.50 pp) | 11.54 ± 4.03 (-0.87 pp) | 41.0 / 27.3 (FINAL 19.0) | 0.002 ± 0.003 | no |
| synctest-r | window excluded (rule) | 1.86 ± 0.23 (-0.01 pp) | 11.60 ± 5.63 (-0.81 pp) | 21.0 / 19.7 (FINAL 19.0) | 0.000 ± 0.000 | no |
| synctest-r | literal | 2.16 ± 0.78 (+0.29 pp) | 11.80 ± 5.44 (-0.61 pp) | 41.0 / 27.3 (FINAL 19.0) | 0.000 ± 0.000 | no |


## synctest-r: the window's user-visible cost (static σ = 0.67, window forced at 7 h, 3 seeds)

| seed | joint excess in the window round, literal (%) | joint excess, 10 min after − 10 min before (pp) | old excess, 10 min after − 10 min before (pp) |
|---|---|---|---|
| 3000 | 331.5 | +0.234 | +0.234 |
| 3001 | 331.2 | +0.274 | +0.274 |
| 3002 | 331.4 | +0.139 | +0.139 |


Users keep r = 25 % of capacity for 10 s per 24 h: 0.75 × 10 s / 86400 s = 0.0087 % of capacity-time lost. Test traffic ≈ 2 × 0.75 × Σc × 10 s ÷ relay-carried bytes = 0.0347 %.


## Decision

three-way 1.44× (i) / 1.44× (ii); dishonest testers 1.07×, honest loss 7.67 %; honest check (window excluded) fails.

**SYNCTEST-R: NOT ADOPTED (FINAL unchanged)**



# DF: synctest-rf

Rule: synctest-r (user, 2026-11-29 ~22:20 CT, after the D result; FINAL unchanged unless it passes) = synctest plus FlashFlow's reservation rule (key an_sync_r = 0.25): in the daily synchronised 10-s window every relay limits user traffic to r = 0.25 of its capacity (honest relays comply: the test gets c − min(y, r·c); a relay that prioritises tests drops its users: the test gets its whole share, co-resident relays sharing their machine); ĉ_u = median over the k = 3 testers of (test rate ÷ (1 − r)), no ŷ term; window load (1 − r)·c per honest relay, c per test-favouring relay; hot-relay retests cannot raise ĉ above the last synchronised value; probes, committee, learner and step limit unchanged. An idle relay (y < r·c) reads up to c/(1 − r) by the same rule.

Rule: Metric correction (user-approved 2026-11-29 ~22:20 CT, made after seeing the synctest result), for synctest and synctest-r: the window round is left out of the efficiency metrics (each per-round series takes the preceding round's value there, equivalent to leaving the round out) so test traffic does not count as user load; the rounds after it stay in. The literal-rule figures are reported alongside; the window's user-visible cost is reported separately.

Rule: Tests (report seeds 3000–3004): three-way attack (MirageFlow n = 20 + favour probes a = 0.95 + favour tests) under (i) one /24 and (ii) distinct /24s; favour probes a = 0.95 + favour tests by the attacker's relays (frac 0.05) without co-residence, also run for FINAL to replace the single-relay proxy; dishonest testers (paired with passive frac 0.2); MirageFlow n = 20 alone; passive (fair share). Honest check (3000–3002): static σ = 0.67, switching, drop, window excluded. Window cost: static σ = 0.67, first window forced at 7 h, 3 seeds.

Rule: Adopt synctest-r into FINAL if the three-way attack ≤ 2× fair share under both (i) and (ii); dishonest testers ≤ 1.5× for accomplices and honest loss ≤ 10 %; static and switching joint excess ≤ FINAL + 0.1 pp and worst-seed 5 %-absolute recovery ≤ FINAL + 1 min (window excluded). If adopted: FINAL's F1/F2/F4/F7 kept if the honest check confirms them, F8 rows replaced, DESIGN.md and paper_numbers.md updated with the bound (inflation ≤ 1/(1 − r) = 1.33×, following FlashFlow; simultaneity following Douceur 2002). If not: the three options side by side in paper_numbers.md with the baselines, FINAL unchanged.

Rule: synctest-rf (user amendments, 2026-11-29 ~22:50 CT, pre-registered before running; replaces the idealised testers): synctest-r with a feasible testing model (key an_sync_feas) and k = 7 testers. The daily window has two half-rounds: a random half of relays (public seed, redrawn each window) is tested by the other half, then roles swap. Each testee splits its test traffic over its 7 testers (same total bytes), assigned from the public seed in proportion to their remaining test capacity (balanced assignment; a weight-proportional draw left half the testers over-subscribed and honest relays at median ĉ/c = 0.71 in a pre-registration smoke run); a tester's test traffic counts against its own capacity: it delivers at most c − min(y, r·c) in total, so a testee is limited by what its testers deliver; each tester reports 7 × its stream rate (error LN(0.056)); ĉ = median of the 7 ÷ (1 − r), r = 0.25. Co-resident relays share their machine within each half-round (the cluster's testees in that half split the machine's test capacity; siblings in the other half are free), so a cluster split across halves claims the machine once per half (≈ 2× for an even split; a member alone in its half claims the whole machine, n×, probability n / 2^(n−1) per window). Reported: the co-residence factor (cluster capacity ÷ capacity of its members tested in the half) per cluster and half, attackers' ĉ/c, testers short of capacity. Everything else as synctest-r (window load, retest cap, metric correction).

Rule: The whole synctest-r campaign (DR_tests, DR_metric) rerun for synctest-rf, with the DR_adopt rule (adopt into FINAL if three-way ≤ 2× under (i) and (ii), dishonest testers ≤ 1.5× and honest loss ≤ 10 %, honest check within 0.1 pp / 1 min with the window excluded). Dishonest testers rerun with k = 7: honest loss reported as the capacity-weighted mean and the share of honest relays losing > 10 %. If the three-way attack exceeds 3× fair share it is stated prominently; the paper reports the feasible number, not the idealised one.


## Attacks (5 seeds; ratio = max over middle/exit of share ÷ the scheme's passive share)

| attack | placement | FINAL | group24 | synctest | synctest-r | synctest-rf |
|---|---|---|---|---|---|---|
| three-way | (i) one /24 | 12.56× | 3.73× (18.36 ± 2.83 / 17.65 ± 1.66) | 4.56× (22.20 ± 3.56 / 22.01 ± 5.55) | 1.44× (6.92 ± 1.05 / 6.95 ± 0.48) | 2.26× (11.12 ± 2.67 / 11.28 ± 2.37) |
| three-way | (ii) distinct /24s | 12.56× | 12.56× (61.74 ± 2.79 / 56.86 ± 4.53) | 4.56× (22.20 ± 3.56 / 22.01 ± 5.55) | 1.44× (6.92 ± 1.05 / 6.95 ± 0.48) | 2.26× (11.12 ± 2.67 / 11.28 ± 2.37) |
| MirageFlow n=20 alone | (i) one /24 | 1.13× | 1.12× (5.52 ± 1.04 / 5.49 ± 0.52) | 1.08× (5.25 ± 0.74 / 5.43 ± 0.61) | 1.05× (5.05 ± 0.46 / 5.09 ± 0.25) | 1.07× (5.27 ± 0.36 / 5.10 ± 0.23) |
| probes + tests, no co-residence (attacker's relays) | – | 1.91× | – | – | 1.42× (6.83 ± 0.75 / 6.97 ± 0.58) | 1.38× (5.81 ± 0.74 / 6.92 ± 0.43) |


## synctest-rf: dishonest testers (5 seeds, paired with passive frac 0.2)

| accomplices: share ÷ passive share | honest loss, capacity-weighted (%) | honest relays losing > 10 % (%) |
|---|---|---|
| 1.05× (20.96 ± 0.95 / 20.95 ± 0.32) | 7.02 | 15.7 |


## Honest check (3000–3002; same configs for FINAL)

| version | metric | static σ=0.67 joint (%) | switching joint (%) | drop: 5 %-abs recovery, worst / mean (min) | RTT > 25 s static (%) | within 0.1 pp / 1 min |
|---|---|---|---|---|---|---|
| FINAL | – | 1.87 ± 0.09 (+0.00 pp) | 12.41 ± 6.02 (+0.00 pp) | 19.0 / 18.3 (FINAL 19.0) | 0.000 ± 0.000 | yes |
| synctest | window excluded (rule) | 1.92 ± 0.45 (+0.05 pp) | 11.25 ± 3.91 (-1.17 pp) | 21.0 / 19.7 (FINAL 19.0) | 0.002 ± 0.003 | no |
| synctest | literal | 2.38 ± 1.33 (+0.50 pp) | 11.54 ± 4.03 (-0.87 pp) | 41.0 / 27.3 (FINAL 19.0) | 0.002 ± 0.003 | no |
| synctest-r | window excluded (rule) | 1.86 ± 0.23 (-0.01 pp) | 11.60 ± 5.63 (-0.81 pp) | 21.0 / 19.7 (FINAL 19.0) | 0.000 ± 0.000 | no |
| synctest-r | literal | 2.16 ± 0.78 (+0.29 pp) | 11.80 ± 5.44 (-0.61 pp) | 41.0 / 27.3 (FINAL 19.0) | 0.000 ± 0.000 | no |
| synctest-rf | window excluded (rule) | 2.91 ± 1.36 (+1.03 pp) | 12.71 ± 4.15 (+0.30 pp) | 36.0 / 30.7 (FINAL 19.0) | 0.000 ± 0.000 | no |
| synctest-rf | literal | 3.21 ± 0.81 (+1.34 pp) | 12.91 ± 3.86 (+0.49 pp) | 41.0 / 35.0 (FINAL 19.0) | 0.000 ± 0.000 | no |


## synctest-rf: the window's user-visible cost (static σ = 0.67, window forced at 7 h, 3 seeds)

| seed | joint excess in the window round, literal (%) | joint excess, 10 min after − 10 min before (pp) | old excess, 10 min after − 10 min before (pp) |
|---|---|---|---|
| 3000 | 332.5 | -0.045 | -0.045 |
| 3001 | 332.2 | -0.014 | -0.014 |
| 3002 | 333.2 | -0.116 | -0.116 |


Users keep r = 25 % of capacity for 10 s per 24 h: 0.75 × 10 s / 86400 s = 0.0087 % of capacity-time lost. Test traffic ≈ 2 × 0.75 × Σc × 10 s ÷ relay-carried bytes = 0.0347 %.


## Feasible model: what co-residence can claim (all tests in these runs, 5 seeds)

| attack | placement | co-residence factor: mean / max (cluster-halves) | attackers' ĉ/c after a test: median / max | testers short of capacity (%) |
|---|---|---|---|---|
| MirageFlow n=20 + favour probes a=0.95 + favour tests | (i) one /24 | 2.37 / 8.70 (28) | 2.36 / 11.62 | 70.8 |
| MirageFlow n=20 + favour probes a=0.95 + favour tests | (ii) distinct /24s | 2.37 / 8.70 (28) | 2.36 / 11.62 | 70.8 |
| MirageFlow n=20 | (i) one /24 | 2.44 / 8.70 (28) | 1.81 / 8.71 | 64.2 |


Worst case the model allows: a cluster member alone in its half-round claims the whole machine (n = 20×, before the 1/(1 − r) = 1.33× of dropping users); with halves drawn from the public seed this happens with probability n / 2^(n−1) ≈ 4 × 10⁻⁵ per cluster and window. An even split gives ≈ 2×, so test recognition plus co-residence gives ≈ 2 × 1.33 = 2.67× per test.


## Decision

three-way 2.26× (i) / 2.26× (ii); dishonest testers 1.05×, honest loss 7.02 % (15.7 % of honest relays lose > 10 %); honest check (window excluded) fails.

**SYNCTEST-RF: NOT ADOPTED (FINAL unchanged)**



# CHOICE of FINAL

Rule: Choice of FINAL (user, 2026-11-29 ~23:10 CT, pre-registered before the synctest-cc runs; replaces DR_adopt for this choice): candidates synctest-cc (chosen r), the reservation version synctest-rf (DF), FINAL-v1 (A6s−own). A synchronised candidate qualifies if, on report seeds: three-way attack ≤ 3× fair share under both cluster models ((i) one /24, (ii) distinct /24s); dishonest testers: accomplices ≤ 1.5× and honest relays' capacity-weighted mean loss ≤ 10 %; static and switching joint excess ≤ FINAL-v1 + 0.1 pp and worst-seed 5 %-absolute recovery ≤ FINAL-v1 + 2 min (3 seeds, window excluded); synctest-cc only: user throughput in the window within 5 % of outside it. Choose synctest-cc if it qualifies; else synctest-rf if it qualifies (its user-visible window cost reported prominently); else FINAL-v1, with the best synchronised candidate reported as an evaluated defence. Then the registered simplification rule (S_simplify) on the chosen FINAL, and F1/F2 (10 seeds) rerun if anything is dropped or FINAL changed; then the campaign for the chosen FINAL (cached runs reused where identical).

Rule: synctest-cc (user, 2026-11-29 ~23:10 CT, pre-registered before its runs): the feasible two-half-round window with k = 7 testers assigned in proportion to remaining capacity (as DF), but no user throttling: honest relays carry test traffic at the lowest priority (users first), so the test reads spare capacity s = c − y and users see no test load (the model's strict priority is idealised); an attacker may prioritise tests, dropping its users (s up to its whole share; window load c at its relays). ĉ_u = median over the 7 testers of [s + min(ŷ_u, r/(1 − r)·s)], ŷ_u from the public lists (K̂ scale); retest cap kept; probes, committee, learner unchanged. r ∈ {0.5, 0.6}: take 0.5 unless its static or switching joint excess (window excluded, 3 seeds) is more than 0.1 pp worse than 0.6's. Run on the DF tests for both r. User throughput in the window: users' carried traffic in the window round ÷ its mean over the previous 60 rounds (static σ = 0.67, window forced at 7 h).


r for synctest-cc: **synctest-cc r=0.5** (0.5 static 74.79 / switching 110.29; 0.6 75.41 / 111.72).

| candidate | three-way (i) / (ii) (× fair) | probes + tests, no co-res. (×) | MirageFlow alone (×) | dishonest testers: accomplices (×) / honest loss (%) / losing > 10 % (%) | static joint (%) vs FINAL-v1 | switching joint (%) | recovery worst (min), window excl. / literal | user throughput in window ÷ outside | qualifies |
|---|---|---|---|---|---|---|---|---|---|
| synctest-rf | 2.26 / 2.26 | 1.38 | 1.07 | 1.05 / 7.02 / 15.7 | 2.91 (+1.03) | 12.71 (+0.30) | 36.0 / 41.0 (FINAL-v1 19.0) | 0.355 | no |
| synctest-cc r=0.5 (chosen r) | 3.50 / 3.50 | 3.22 | 0.73 | 1.02 / 5.98 / 14.1 | 74.79 (+72.92) | 110.29 (+97.88) | never (some seed) / never (some seed) (FINAL-v1 19.0) | 1.001 | no |
| synctest-cc r=0.6 | 3.48 / 3.48 | 3.33 | 0.56 | 1.02 / 7.85 / 16.7 | 75.41 (+73.54) | 111.72 (+99.31) | never (some seed) / never (some seed) (FINAL-v1 19.0) | 0.999 | no |


> **synctest-rf's window throttles users to r = 25 % of capacity for 10 s a day (DF_REPORT.md: window cost).**


**FINAL = FINAL-v1** (best synchronised candidate, reported as an evaluated defence: synctest-rf)


`{'probe_timing': 'lifetime', 'committee_probe': True, 'cp_budget': 1000, 'committee_size': 100, 'ref_theta_guard': 0.25, 'ref_theta_middle': 0.25, 'aggregate_rule': 'median', 'ref_period': 15, 'loss': 'logutil', 'eta': 1.0, 'mom_k': 8, 'rho_floor': 0.02, 'probe_size': 0.003399604743083004, 'guard_period': 360, 'guard_warm': 2160, 'guard_rule': 'avg_ref', 'cover_r': 15, 'ref_clip': True, 'share_floor': True, 'reading': 'anchored', 'pm_E': 6, 'pm_leg_only': True, 'an_hot_q': 0.0158815, 'an_simple': True, 'an_ot_thr': 0.9, 'an_ot_min': 300.0, 'an_rmax': 5.0, 'an_retest_lo': 150, 'an_retest_hi': 210, 'an_khat': True, 'an_ot_win': 4, 'an_ot_minc': 3, 'an_fp_from': 2160, 'an_ot_check': False}`



# S: simplification rule on FINAL

Rule: Simplification rule (user, 2026-11-29 ~22:50 CT, pre-registered before running), applied to FINAL (A6s−own, or A6s−own + synctest-rf if DF adopted it): ablate one at a time (3 report seeds 3000–3002; static σ = 0.67, aligned switching, drop, the three-way attack MirageFlow n = 20 + favour probes a = 0.95 + favour tests, favour probes a = 0.99, passive for the fair share) (a) the coordinate cap on the probe baseline (pm_cap: b = min(6-h running minimum, coordinate-predicted RTT × e^0.6) → running minimum only), (b) median-of-means (mom_k 8 → 1), (c) the separate floor (share_floor off; the readers-only median already keeps the share of relays read by fewer than ⌈r/2⌉ members, which is the merged rule), (d) coverage (cover_r off; also removes the floor and the keep-share rule). Drop from FINAL every piece whose removal changes static and switching joint excess by ≤ 0.1 pp (absolute, vs FINAL on the same seeds), worst-seed 5 %-absolute recovery by ≤ 1 min, and no attack ratio (max over middle/exit of share ÷ the variant's passive share) by more than 0.1×. If anything is dropped: F1/F2 (10 report seeds) rerun for the simplified FINAL, both versions reported; the other campaign tables stay on the version they were run with.

FINAL here = `{'probe_timing': 'lifetime', 'committee_probe': True, 'cp_budget': 1000, 'committee_size': 100, 'ref_theta_guard': 0.25, 'ref_theta_middle': 0.25, 'aggregate_rule': 'median', 'ref_period': 15, 'loss': 'logutil', 'eta': 1.0, 'mom_k': 8, 'rho_floor': 0.02, 'probe_size': 0.003399604743083004, 'guard_period': 360, 'guard_warm': 2160, 'guard_rule': 'avg_ref', 'cover_r': 15, 'ref_clip': True, 'share_floor': True, 'reading': 'anchored', 'pm_E': 6, 'pm_leg_only': True, 'an_hot_q': 0.0158815, 'an_simple': True, 'an_ot_thr': 0.9, 'an_ot_min': 300.0, 'an_rmax': 5.0, 'an_retest_lo': 150, 'an_retest_hi': 210, 'an_khat': True, 'an_ot_win': 4, 'an_ot_minc': 3, 'an_fp_from': 2160, 'an_ot_check': False}`


## Ablations (3 seeds; change vs FINAL in brackets)

| version | static σ=0.67 joint (%) | switching joint (%) | recovery worst seed (min) [per seed] | three-way (× fair) | favour probes a=0.99 (× fair) | drop? |
|---|---|---|---|---|---|---|
| FINAL | 1.87 (+0.00) | 12.41 (+0.00) | 19.0 (+0.0) [18.0, 18.0, 19.0] | 12.54 (+0.00) | 1.07 (+0.00) | – |
| − coordinate cap on the probe baseline | 5.63 (+3.76) | 17.63 (+5.22) | inf (+inf) [nan, nan, nan] | 12.72 (+0.18) | 1.06 (-0.01) | keep |
| − median-of-means (k = 1) | 1.48 (-0.39) | 11.26 (-1.15) | 23.0 (+4.0) [22.0, 23.0, 21.0] | 12.58 (+0.04) | 1.09 (+0.02) | keep |
| − separate floor (merged into keep-share) | 1.88 (+0.01) | 12.58 (+0.17) | 18.0 (-1.0) [18.0, 18.0, 18.0] | 12.55 (+0.01) | 1.07 (+0.00) | keep |
| − coverage | 3.70 (+1.83) | 14.02 (+1.61) | 34.0 (+15.0) [31.0, 34.0, 31.0] | 12.24 (-0.30) | 1.09 (+0.02) | keep |



**Dropped: nothing**

