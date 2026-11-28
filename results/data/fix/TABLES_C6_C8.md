# C6 / C8: efficiency with each scheme choosing guards from its own weights

Ours: guards drawn from its middle reference averaged over a 4-h warm-up run on the same seed (the design's 30-day average in steady state), fixed for the run. FlashFlow / PeerFlow / sbws: guards from their own weights, re-drawn at every weight update (generous to them under change). Report seeds 3000–3009, mean ± 95 % CI.

## Main efficiency comparison: every scheme picks guards from its own weights (excess cost, %)

| scheme | σ=0 (h3–4) | σ=0.25 (h3–4) | σ=0.5 (h3–4) | σ=0.67 (h3–4) | hourly switching | 30–60 min after drop | recovery (min) [seeds] |
|---|---|---|---|---|---|---|---|
| (a) per-guard, A1 | 3.41 ± 0.03 | 3.44 ± 0.06 | 3.48 ± 0.11 | 3.52 ± 0.07 | 7.65 ± 0.53 | 8.41 ± 1.80 | 28.67 ± 15.48 [9/10] |
| (b) shared middle, A1 | 3.36 ± 0.02 | 3.51 ± 0.15 | 3.51 ± 0.12 | 3.50 ± 0.11 | 8.13 ± 0.57 | 15.68 ± 4.67 | 32.00 ± 2.48 [3/10] |
| (c) all shared, A1 | 3.24 ± 0.02 | 3.35 ± 0.09 | 3.43 ± 0.15 | 3.48 ± 0.17 | 10.20 ± 2.05 | 17.14 ± 3.03 | 63.75 ± 31.27 [4/10] |
| FlashFlow | 1.43 ± 0.02 | 1.43 ± 0.02 | 1.43 ± 0.02 | 1.43 ± 0.02 | 8.55 ± 0.64 | 47.56 ± 0.48 |  |
| PeerFlow | 1.10 ± 0.01 | 1.18 ± 0.03 | 2.44 ± 0.17 | 4.37 ± 0.30 | 30.16 ± 1.85 | 59.65 ± 1.84 |  |
| Tor (sbws), hourly | 139.74 ± 2.93 | 106.17 ± 3.65 | 94.07 ± 4.07 | 92.73 ± 3.87 | 66.23 ± 3.81 | 67.35 ± 1.91 |  |
| Tor (sbws), 5-day average | 7.15 ± 0.17 | 16.93 ± 1.52 | 26.00 ± 1.78 | 29.95 ± 1.90 | 66.23 ± 3.81 | 67.35 ± 1.91 |  |

## C8 tuning (seeds 1000–1002): score = mean excess over static σ=0, σ=0.67, hourly switching, 30–60 min after drop

| version | half-life (windows) | own guards | probe load 0.44 % | score | σ=0 | σ=0.67 | switch | drop |
|---|---|---|---|---|---|---|---|---|
| (a) per-guard | 10 | False | False | 9.45 | 5.61 ± 0.57 | 10.45 ± 1.52 | 12.73 ± 2.55 | 8.99 ± 3.87 |
| (a) per-guard | 2 | False | False | 6.20 | 4.15 ± 0.03 | 5.13 ± 0.17 | 9.61 ± 1.78 | 5.91 ± 0.22 |
| (a) per-guard | 5 | False | False | 7.91 | 5.16 ± 0.43 | 8.00 ± 0.69 | 11.84 ± 2.00 | 6.63 ± 0.45 |
| (a) per-guard | last reading | False | False | 5.48 | 3.39 ± 0.03 | 3.72 ± 0.16 | 8.17 ± 1.78 | 6.64 ± 3.13 |
| (a) per-guard | last reading | False | True | 4.42 | 2.21 ± 0.10 | 2.61 ± 0.17 | 6.98 ± 1.72 | 5.90 ± 4.31 |
| (a) per-guard | last reading | True | False | 5.41 | 3.42 ± 0.09 | 3.53 ± 0.71 | 7.64 ± 2.69 | 7.04 ± 8.19 |
| (a) per-guard | last reading | True | True | 4.21 | 2.26 ± 0.00 | 2.39 ± 0.29 | 6.36 ± 2.49 | 5.84 ± 6.96 |
| (b) shared middle | 10 | False | False | 11.32 | 5.91 ± 0.56 | 14.36 ± 0.85 | 13.85 ± 1.96 | 11.17 ± 3.47 |
| (b) shared middle | 2 | False | False | 6.57 | 4.13 ± 0.09 | 4.61 ± 0.02 | 10.26 ± 1.91 | 7.27 ± 1.09 |
| (b) shared middle | 5 | False | False | 8.93 | 5.30 ± 0.17 | 9.36 ± 0.51 | 12.58 ± 1.50 | 8.47 ± 0.99 |
| (b) shared middle | last reading | False | False | 6.14 | 3.37 ± 0.06 | 3.30 ± 0.28 | 8.33 ± 1.57 | 9.56 ± 12.11 |
| (b) shared middle | last reading | False | True | 5.02 | 2.16 ± 0.08 | 2.19 ± 0.35 | 7.32 ± 1.50 | 8.40 ± 11.46 |
| (b) shared middle | last reading | True | False | 6.38 | 3.35 ± 0.03 | 3.38 ± 0.45 | 7.79 ± 1.90 | 11.01 ± 19.29 |
| (b) shared middle | last reading | True | True | 5.30 | 2.19 ± 0.02 | 2.27 ± 0.23 | 6.61 ± 2.02 | 10.12 ± 18.85 |
| (c) all shared | 10 | False | False | 13.57 | 6.13 ± 0.70 | 15.60 ± 2.70 | 17.21 ± 10.66 | 15.35 ± 2.02 |
| (c) all shared | 2 | False | False | 10.33 | 4.12 ± 0.53 | 10.66 ± 10.04 | 14.74 ± 9.25 | 11.82 ± 4.46 |
| (c) all shared | 5 | False | False | 12.20 | 5.55 ± 0.50 | 13.80 ± 0.27 | 17.12 ± 8.29 | 12.32 ± 2.67 |
| (c) all shared | last reading | False | False | 6.96 | 3.26 ± 0.06 | 3.12 ± 0.27 | 8.07 ± 1.88 | 13.40 ± 5.16 |
| (c) all shared | last reading | False | True | 5.84 | 2.03 ± 0.04 | 2.03 ± 0.23 | 6.91 ± 1.61 | 12.38 ± 4.39 |
| (c) all shared | last reading | True | False | 7.52 | 3.29 ± 0.05 | 3.29 ± 0.63 | 8.43 ± 5.77 | 15.08 ± 12.01 |
| (c) all shared | last reading | True | True | 6.13 | 2.07 ± 0.07 | 2.16 ± 0.61 | 6.81 ± 3.43 | 13.48 ± 10.30 |

Best half-life per version: {'(a) per-guard': None, '(b) shared middle': None, '(c) all shared': None}; levers that helped on tuning seeds: [('(a) per-guard', None, False, True), ('(a) per-guard', None, True, False), ('(a) per-guard', None, True, True), ('(b) shared middle', None, False, True), ('(b) shared middle', None, True, True), ('(c) all shared', None, False, True), ('(c) all shared', None, True, True)]


## C8 on report seeds, next to FlashFlow with own guards (paired t-test over seeds; * = significant at 95 %)

| scheme | half-life | own guards | probes 0.44 % | excess σ=0 | excess σ=0.67 | excess switch | excess drop | p50 σ=0 (s) | p90 σ=0 (s) | overloaded σ=0 (%) | p50 σ=0 vs FlashFlow | p90 σ=0 vs FlashFlow | p50 σ=0.67 (s) | p90 σ=0.67 (s) | overloaded σ=0.67 (%) | p50 σ=0.67 vs FlashFlow | p90 σ=0.67 vs FlashFlow |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| (a) per-guard | last | False | False | 3.43 ± 0.02 | 3.74 ± 0.09 | 7.87 ± 0.39 | 7.80 ± 1.49 | 0.25 ± 0.00 | 0.38 ± 0.00 | 0.54 ± 0.13 | +0 ms, p=nan | -11 ms, p=0.000 * | 0.30 ± 0.01 | 31.57 ± 0.00 | 26.77 ± 3.58 | +48 ms, p=0.000 * | +31186 ms, p=0.000 * |
| (a) per-guard | last | False | True | 2.25 ± 0.02 | 2.65 ± 0.09 | 6.71 ± 0.36 | 6.56 ± 1.25 | 0.25 ± 0.00 | 0.37 ± 0.00 | 0.53 ± 0.13 | +0 ms, p=nan | -12 ms, p=0.001 * | 0.30 ± 0.01 | 31.57 ± 0.00 | 26.73 ± 3.58 | +47 ms, p=0.000 * | +31186 ms, p=0.000 * |
| (a) per-guard | last | True | False | 3.41 ± 0.03 | 3.52 ± 0.07 | 7.65 ± 0.53 | 8.41 ± 1.80 | 0.25 ± 0.00 | 0.38 ± 0.00 | 0.87 ± 0.25 | +0 ms, p=nan | -9 ms, p=0.010 * | 0.27 ± 0.00 | 0.43 ± 0.02 | 2.84 ± 0.26 | +15 ms, p=0.000 * | +45 ms, p=0.000 * |
| (a) per-guard | last | True | True | 2.25 ± 0.02 | 2.39 ± 0.07 | 6.36 ± 0.46 | 6.96 ± 1.60 | 0.25 ± 0.00 | 0.38 ± 0.00 | 0.79 ± 0.22 | +0 ms, p=nan | -11 ms, p=0.000 * | 0.27 ± 0.00 | 0.42 ± 0.01 | 2.75 ± 0.35 | +12 ms, p=0.000 * | +36 ms, p=0.000 * |
| (b) shared middle | last | False | False | 3.38 ± 0.02 | 3.41 ± 0.09 | 8.32 ± 0.42 | 12.02 ± 3.26 | 0.25 ± 0.00 | 0.38 ± 0.00 | 0.59 ± 0.13 | +0 ms, p=nan | -7 ms, p=0.015 * | 0.31 ± 0.01 | 31.57 ± 0.00 | 27.50 ± 3.59 | +54 ms, p=0.000 * | +31186 ms, p=0.000 * |
| (b) shared middle | last | False | True | 2.18 ± 0.02 | 2.33 ± 0.09 | 7.22 ± 0.41 | 10.97 ± 3.17 | 0.25 ± 0.00 | 0.38 ± 0.00 | 0.59 ± 0.13 | +0 ms, p=nan | -11 ms, p=0.000 * | 0.31 ± 0.01 | 31.57 ± 0.00 | 27.48 ± 3.60 | +51 ms, p=0.000 * | +31186 ms, p=0.000 * |
| (b) shared middle | last | True | True | 2.19 ± 0.03 | 2.33 ± 0.09 | 6.81 ± 0.49 | 13.64 ± 4.03 | 0.25 ± 0.00 | 0.39 ± 0.00 | 1.20 ± 0.31 | +0 ms, p=nan | +3 ms, p=0.168 | 0.27 ± 0.00 | 0.49 ± 0.04 | 4.05 ± 0.61 | +16 ms, p=0.000 * | +107 ms, p=0.001 * |
| (c) all shared | last | False | False | 3.28 ± 0.02 | 3.22 ± 0.07 | 8.01 ± 0.44 | 15.29 ± 2.01 | 0.25 ± 0.00 | 0.38 ± 0.00 | 0.59 ± 0.14 | +0 ms, p=nan | -1 ms, p=0.591 | 0.31 ± 0.01 | 31.57 ± 0.00 | 27.87 ± 3.55 | +58 ms, p=0.000 * | +31186 ms, p=0.000 * |
| (c) all shared | last | False | True | 2.06 ± 0.01 | 2.10 ± 0.06 | 6.77 ± 0.35 | 13.31 ± 1.61 | 0.25 ± 0.00 | 0.38 ± 0.00 | 0.57 ± 0.13 | +0 ms, p=nan | -11 ms, p=0.000 * | 0.31 ± 0.01 | 31.57 ± 0.00 | 27.80 ± 3.56 | +52 ms, p=0.000 * | +31186 ms, p=0.000 * |
| (c) all shared | last | True | True | 2.04 ± 0.01 | 2.24 ± 0.12 | 7.27 ± 0.91 | 15.38 ± 2.70 | 0.25 ± 0.00 | 0.39 ± 0.00 | 1.01 ± 0.12 | +0 ms, p=nan | +3 ms, p=0.168 | 0.27 ± 0.01 | 1.03 ± 0.44 | 4.57 ± 0.43 | +19 ms, p=0.000 * | +647 ms, p=0.009 * |
| FlashFlow, own guards |  | True |  | 1.43 ± 0.02 | 1.43 ± 0.02 | 8.55 ± 0.64 | 47.56 ± 0.48 | 0.25 ± 0.00 | 0.39 ± 0.00 | 0.11 ± 0.10 |  |  | 0.25 ± 0.00 | 0.39 ± 0.00 | 0.11 ± 0.10 |  |  |

**Notes.** (1) RTT quantiles come from log-binned latency histograms (`metrics.hist_quantile`): "+0 ms, p = nan" means both
schemes fall in the same bin, and differences of ~10 ms are about one bin, so the significance tests are only as fine as
the histogram. (2) Rows with consensus guards ("own guards = False") show p90 = 31.6 s, the overload sentinel, because the
consensus overloads guards (≈27 % of circuits cross an overloaded relay); compare RTTs only between own-guard rows.
(3) The EWMA control-variate baseline hurt at every half-life for every version, so no C8 lever carries into later work.
