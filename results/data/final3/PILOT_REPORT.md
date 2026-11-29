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
