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

