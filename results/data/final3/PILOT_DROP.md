# Pilot drop excess in absolute terms (intervention item 1; pilot runs, tuning seeds 1000–1002, no new runs)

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
