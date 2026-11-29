# C2: switching alignment

Rule: Aligned switching windows: every scheme switches at offsets 97 + 360 j from the start of its measurement phase; excess is measured from the first switch (offset 97) to the end of the run (2 switches in the 2-h runs, 12 in the 12-h runs).

Before: Ours switched at offset 97 after its warm-up, while the baselines' first switch came at round 457, so their 'from 30 min' window included 46 unswitched minutes. Ours' runs already follow the aligned schedule (only the window changes); every baseline is rerun with the switches at 97 + 360 j.

## Hourly switching (2 h, 10 seeds)

| scheme | guards | old window: joint / old (%) | aligned: joint (%) | aligned: old metric (%) |
|---|---|---|---|---|
| Ours | own (learned) | 5.00 ± 0.68 / 3.16 ± 0.32 | 5.52 ± 0.77 | 3.73 ± 0.35 |
| FlashFlow | own | 9.21 ± 0.66 / 8.55 ± 0.64 | 23.80 ± 1.75 | 21.61 ± 1.74 |
| PeerFlow | own | 33.61 ± 2.31 / 30.16 ± 1.85 | 58.65 ± 3.79 | 49.01 ± 2.37 |
| Tor (sbws, 5-day averaging) | own | 78.08 ± 4.19 / 66.23 ± 3.81 | 98.80 ± 7.01 | 79.92 ± 4.40 |
| CAR | consensus | 42.66 ± 14.22 / 32.59 ± 14.07 | 44.66 ± 17.87 | 29.11 ± 16.86 |
| PredicTor | consensus | 52.42 ± 5.09 / 41.52 ± 3.45 | 73.73 ± 7.00 | 54.89 ± 2.42 |
| CLAPS | consensus | 73.15 ± 7.94 / 52.90 ± 4.93 | 92.02 ± 11.13 | 58.07 ± 5.18 |
| Tor (fixed weights) | consensus | 72.74 ± 9.02 / 60.07 ± 6.52 | 88.74 ± 10.18 | 68.03 ± 5.05 |


## 12-h runs (10 seeds)

| scheme | metric | aligned, first switch to end (%) | 0–3 h aligned (%) | 3–6 h aligned (%) | 6–9 h aligned (%) | 9–12 h aligned (%) | 0–3 h old (%) | 3–6 h old (%) | 6–9 h old (%) | 9–12 h old (%) |
|---|---|---|---|---|---|---|---|---|---|---|
| Ours | joint | 10.46 ± 0.73 | 5.78 ± 0.64 | 9.60 ± 0.62 | 11.93 ± 1.04 | 13.70 ± 1.36 |  |  |  |  |
| Ours | old metric | 5.59 ± 0.15 | 3.76 ± 0.24 | 5.14 ± 0.34 | 6.32 ± 0.48 | 6.75 ± 0.34 |  |  |  |  |
| FlashFlow | joint | 47.69 ± 2.04 | 26.13 ± 1.47 | 47.46 ± 2.84 | 55.33 ± 3.52 | 57.69 ± 3.30 | 13.53 ± 1.11 | 42.16 ± 3.37 | 53.71 ± 2.91 | 56.74 ± 2.72 |
| FlashFlow | old metric | 40.78 ± 1.38 | 23.48 ± 1.48 | 40.74 ± 2.19 | 46.75 ± 2.02 | 48.60 ± 2.37 | 12.30 ± 0.97 | 36.43 ± 2.75 | 45.20 ± 2.12 | 47.38 ± 1.70 |
| PeerFlow | joint | 53.16 ± 1.73 | 52.87 ± 2.07 | 48.71 ± 2.69 | 54.62 ± 3.08 | 56.71 ± 2.94 | 36.64 ± 2.23 | 44.03 ± 3.34 | 53.52 ± 3.12 | 56.02 ± 2.39 |
| PeerFlow | old metric | 45.23 ± 1.19 | 45.03 ± 1.47 | 41.76 ± 1.97 | 46.36 ± 1.80 | 48.04 ± 2.24 | 32.63 ± 1.77 | 38.07 ± 2.69 | 45.17 ± 2.26 | 47.06 ± 1.52 |

