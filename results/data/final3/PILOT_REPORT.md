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

