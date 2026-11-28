# D4: 24-h drift diagnosis (c-cp median, σ = 0.67, seeds 3000–3004; no fix)

Excess by 3-h block (%), against the joint optimum (guard, middle, exit all optimised) and the current metric (optimum given guard load):

| run | metric | 0–3 h | 3–6 h | 6–9 h | 9–12 h | 12–15 h | 15–18 h | 18–21 h | 21–24 h |
|---|---|---|---|---|---|---|---|---|---|
| c-cp median, SWITCH, guards never expire | joint optimum | 16.21 ± 2.24 | 23.13 ± 3.01 | 28.78 ± 6.30 | 33.52 ± 6.82 | 38.96 ± 6.76 | 41.66 ± 13.12 | 42.65 ± 14.36 | 38.65 ± 6.63 |
| c-cp median, SWITCH, guards never expire | current metric | 5.98 ± 0.69 | 5.36 ± 0.70 | 6.51 ± 0.96 | 7.64 ± 1.03 | 8.39 ± 0.99 | 8.67 ± 1.02 | 9.52 ± 1.92 | 10.48 ± 1.04 |
| c-cp median, SWITCH, guards rotate every 4 h | joint optimum | 15.88 ± 2.27 | 18.91 ± 2.04 | 30.94 ± 17.93 | 39.88 ± 21.66 | 34.75 ± 7.27 | 40.49 ± 20.35 | 39.02 ± 14.59 | 33.80 ± 7.28 |
| c-cp median, SWITCH, guards rotate every 4 h | current metric | 5.98 ± 0.68 | 5.63 ± 0.67 | 6.49 ± 0.85 | 7.78 ± 1.00 | 8.96 ± 0.95 | 9.31 ± 2.07 | 11.02 ± 2.99 | 12.13 ± 1.91 |
| c-cp median, SWITCH, guards rotate every 1 h | joint optimum | 15.68 ± 2.82 | 18.93 ± 2.19 | 27.01 ± 14.94 | 26.73 ± 7.39 | 29.98 ± 5.30 | 34.33 ± 18.86 | 32.46 ± 8.70 | 29.36 ± 3.58 |
| c-cp median, SWITCH, guards rotate every 1 h | current metric | 6.09 ± 0.64 | 6.03 ± 0.79 | 6.52 ± 0.57 | 8.05 ± 0.15 | 8.74 ± 1.14 | 9.39 ± 1.44 | 10.76 ± 2.04 | 12.50 ± 2.18 |
| c-cp median, static capacity, guards never expire | joint optimum | 10.96 ± 2.51 | 7.56 ± 2.07 | 7.56 ± 2.07 | 7.56 ± 2.07 | 7.56 ± 2.06 | 7.56 ± 2.06 | 7.56 ± 2.06 | 7.56 ± 2.06 |
| c-cp median, static capacity, guards never expire | current metric | 4.67 ± 0.52 | 1.47 ± 0.05 | 1.47 ± 0.05 | 1.47 ± 0.05 | 1.47 ± 0.06 | 1.47 ± 0.06 | 1.47 ± 0.06 | 1.47 ± 0.06 |
| FlashFlow (own guards), SWITCH, guards never expire | joint optimum | 13.59 ± 2.06 | 43.43 ± 4.57 | 55.59 ± 5.02 | 57.52 ± 4.34 | 60.06 ± 3.67 | 61.72 ± 4.03 | 61.50 ± 4.76 | 62.04 ± 2.67 |
| FlashFlow (own guards), SWITCH, guards never expire | current metric | 12.41 ± 1.79 | 37.35 ± 3.97 | 46.49 ± 3.51 | 48.27 ± 2.94 | 49.62 ± 2.26 | 50.28 ± 2.33 | 51.52 ± 3.25 | 51.71 ± 1.60 |
| FlashFlow (own guards), SWITCH, guards rotate every 4 h | joint optimum | 13.61 ± 2.02 | 43.30 ± 4.62 | 54.99 ± 5.27 | 57.17 ± 5.09 | 60.11 ± 3.77 | 61.50 ± 3.27 | 61.82 ± 3.92 | 62.16 ± 2.61 |
| FlashFlow (own guards), SWITCH, guards rotate every 4 h | current metric | 12.43 ± 1.77 | 37.38 ± 3.95 | 46.39 ± 3.57 | 48.16 ± 2.99 | 49.62 ± 2.34 | 50.20 ± 2.20 | 51.54 ± 3.27 | 51.71 ± 1.62 |


## Excess split by position and distance to the optimum (window averages)

'middle' = cost removed by water-filling the middle load given the actual guard, exit and probe loads (over F*); 'exit' likewise for exits; the two are counterfactuals and need not add up to the total.

| run | hours | excess (window avg, %) | middle: water-fill middles (%) | exit: water-fill exits (%) | probe load (%) | TV(middle ref, optimum) | TV(exit ref, optimum) | TV(pool load, optimum) |
|---|---|---|---|---|---|---|---|---|
| SWITCH, guards never expire | 0–3 | 5.50 ± 0.73 | 3.55 ± 0.45 | 1.72 ± 0.41 | 0.46 ± 0.03 | 0.089 ± 0.007 | 0.043 ± 0.006 | 0.062 ± 0.004 |
| SWITCH, guards never expire | 3–6 | 5.23 ± 0.78 | 3.61 ± 0.70 | 1.51 ± 0.47 | 0.35 ± 0.03 | 0.120 ± 0.006 | 0.044 ± 0.008 | 0.079 ± 0.004 |
| SWITCH, guards never expire | 9–12 | 7.58 ± 1.01 | 5.77 ± 1.24 | 1.71 ± 0.38 | 0.29 ± 0.03 | 0.211 ± 0.036 | 0.055 ± 0.014 | 0.127 ± 0.019 |
| SWITCH, guards never expire | 21–24 | 10.40 ± 1.13 | 8.53 ± 0.65 | 1.81 ± 0.67 | 0.27 ± 0.02 | 0.310 ± 0.008 | 0.055 ± 0.012 | 0.177 ± 0.006 |
| SWITCH, guards rotate every 4 h | 0–3 | 5.50 ± 0.71 | 3.55 ± 0.43 | 1.71 ± 0.41 | 0.46 ± 0.03 | 0.089 ± 0.007 | 0.043 ± 0.006 | 0.062 ± 0.004 |
| SWITCH, guards rotate every 4 h | 3–6 | 5.49 ± 0.78 | 3.79 ± 0.78 | 1.58 ± 0.52 | 0.37 ± 0.03 | 0.116 ± 0.003 | 0.044 ± 0.008 | 0.078 ± 0.002 |
| SWITCH, guards rotate every 4 h | 9–12 | 7.71 ± 1.04 | 5.93 ± 0.98 | 1.76 ± 0.67 | 0.29 ± 0.05 | 0.215 ± 0.017 | 0.056 ± 0.017 | 0.131 ± 0.010 |
| SWITCH, guards rotate every 4 h | 21–24 | 12.05 ± 1.89 | 10.02 ± 1.59 | 2.07 ± 0.74 | 0.29 ± 0.02 | 0.328 ± 0.038 | 0.057 ± 0.020 | 0.188 ± 0.020 |
| SWITCH, guards rotate every 1 h | 0–3 | 5.61 ± 0.68 | 3.65 ± 0.41 | 1.73 ± 0.39 | 0.46 ± 0.03 | 0.093 ± 0.006 | 0.043 ± 0.006 | 0.064 ± 0.003 |
| SWITCH, guards rotate every 1 h | 3–6 | 5.89 ± 0.90 | 4.14 ± 0.90 | 1.62 ± 0.54 | 0.37 ± 0.03 | 0.128 ± 0.004 | 0.044 ± 0.009 | 0.083 ± 0.003 |
| SWITCH, guards rotate every 1 h | 9–12 | 7.98 ± 0.17 | 6.03 ± 0.52 | 1.96 ± 0.75 | 0.32 ± 0.03 | 0.195 ± 0.020 | 0.057 ± 0.021 | 0.121 ± 0.010 |
| SWITCH, guards rotate every 1 h | 21–24 | 12.45 ± 2.30 | 10.34 ± 1.89 | 2.24 ± 0.76 | 0.30 ± 0.02 | 0.316 ± 0.027 | 0.060 ± 0.022 | 0.183 ± 0.015 |
| static capacity, guards never expire | 0–3 | 3.98 ± 0.53 | 2.53 ± 0.38 | 1.09 ± 0.32 | 0.49 ± 0.03 | 0.061 ± 0.004 | 0.033 ± 0.002 | 0.043 ± 0.002 |
| static capacity, guards never expire | 3–6 | 0.81 ± 0.04 | 0.24 ± 0.03 | 0.11 ± 0.01 | 0.45 ± 0.03 | 0.031 ± 0.002 | 0.019 ± 0.001 | 0.024 ± 0.002 |
| static capacity, guards never expire | 9–12 | 0.80 ± 0.04 | 0.24 ± 0.04 | 0.10 ± 0.01 | 0.45 ± 0.03 | 0.031 ± 0.002 | 0.018 ± 0.001 | 0.024 ± 0.002 |
| static capacity, guards never expire | 21–24 | 0.80 ± 0.05 | 0.24 ± 0.04 | 0.11 ± 0.01 | 0.46 ± 0.03 | 0.031 ± 0.003 | 0.019 ± 0.002 | 0.024 ± 0.002 |


## D4x diagnostic (seeds 3000–3002, SWITCH, σ = 0.67; not a fix)

Starved relay: the optimum (water-filling given guard load, hours 21–24 average capacities) gives it ≥ 0.01 % of pool traffic but its actual pool (middle + exit) load share is below a tenth of that. The q_min arm raises every relay's per-window probe probability floor 10×.

| arm | joint excess 21–24 h (%) | current excess 21–24 h (%) | current excess 3–6 h (%) | TV(middle ref, opt) 21–24 h | starved relays (pool load share < 0.1 × optimal) | optimal share on starved relays (%) | probe share sim (%) |
|---|---|---|---|---|---|---|---|
| c-cp median | 37.19 ± 14.70 | 10.98 ± 1.61 | 5.50 ± 1.70 | 0.312 ± 0.018 | 113.3 ± 10.0 | 14.8 ± 1.6 | 0.180 ± 0.012 |
| c-cp median, q_min = 0.02 | 33.79 ± 10.62 | 8.27 ± 4.90 | 5.46 ± 1.74 | 0.233 ± 0.076 | 63.3 ± 9.4 | 8.9 ± 4.2 | 0.190 ± 0.010 |

## Cause (written after D4 and D4x)

**What it is not:**
- **Not the guards.** Rotating guards every 4 h or 1 h does not reduce the drift. Current-metric excess at 21–24 h is 12.1 % and 12.5 %, against 10.5 % with guards that never rotate.
- **Not an instability of the update.** With static capacity, the excess is flat at 1.47 % from hour 3 to hour 24.

**Where it is:**
- Middle position. Its counterfactual cost grows from 3.6 % to 8.5 % over 24 h, while the exit position stays at about 1.7 %.
- The distance between the middle reference and the optimum grows steadily: TV 0.09 → 0.31.

**Mechanism, a starvation trap, partly confirmed:**
1. Each hourly capacity switch pushes some relays' middle share down sharply.
2. A relay with a tiny share is probed with probability ≈ q_min = 0.002 per member per window. With about 100 members, that is about 0.2 readings per window.
3. Members without a reading propose a neutral loss for it, and the median over members stays neutral unless more than half of the seats have read it.
4. So when the relay's capacity comes back, the reference cannot raise it.

**Evidence (D4x, n = 3):**
- At hours 21–24, 113 relays (±10) carry less than a tenth of their optimal pool load. Together they hold 14.8 % of the optimal pool traffic.
- Raising q_min tenfold to 0.02 cuts this to 63 relays and 8.9 %, and lowers the 21–24 h excess from 11.0 % to 8.3 % (±4.9, noisy).

**Why a higher q_min only helps partly:** even at q_min = 0.02 only about 2 members read a starved relay per window, still far from a majority.

**A fix would need starved relays to reach a majority of the committee.** Options:
- a per-period exploration set probed by every member;
- or treating "no reading" as an upward prior rather than neutral, where the share is far below the relay's long-run share.

**FlashFlow drifts more (12 % → 52 %).** Its weights lag the hourly switches.
