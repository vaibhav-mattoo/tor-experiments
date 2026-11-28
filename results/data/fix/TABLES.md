# Design-fix round: tables (654 relays, report seeds 3000–3009, mean ± 95 % CI, headline = hours 3–4 of 4 h)

Fix set: **A1 only** = `{'probe_timing': 'lifetime'}`; geo cap in C1 = `{'geo_cap': True, 'geo_cap_mode': 'leg'}`; full suite for (a), (b), (c).

## C1 Attacks with fixes (5 % of capacity adversarial; shares and excess over hours 3–4; users' queueing per hop, last hour)

| attack | version | n | middle share (%) | exit share (%) | excess (%) | users' queueing at attacker (ms) | users' queueing, all hops (ms) | capacity (%) |
|---|---|---|---|---|---|---|---|---|
| none (fair share) | (a) per-guard | 10 | 4.98 ± 0.49 | 5.03 ± 0.28 | 3.74 ± 0.09 | 40.60 ± 1.84 | 40.06 ± 1.39 | 4.97 |
| none (fair share) | (b) shared middle | 10 | 4.98 ± 0.53 | 4.99 ± 0.29 | 3.41 ± 0.09 | 43.28 ± 1.68 | 43.29 ± 1.83 | 4.97 |
| none (fair share) | (c) all shared | 10 | 4.97 ± 0.52 | 4.99 ± 0.25 | 3.22 ± 0.07 | 42.37 ± 2.60 | 41.86 ± 1.04 | 4.97 |
| none (fair share), geo cap | (a) per-guard | 10 | 5.05 ± 0.59 | 5.02 ± 0.28 | 6.47 ± 0.35 | 46.07 ± 2.53 | 47.59 ± 1.85 | 4.97 |
| none (fair share), geo cap | (b) shared middle | 10 | 5.03 ± 0.59 | 5.01 ± 0.29 | 8.06 ± 0.37 | 102.15 ± 34.51 | 78.33 ± 5.97 | 4.97 |
| none (fair share), geo cap | (c) all shared | 10 | 5.05 ± 0.65 | 5.02 ± 0.24 | 7.57 ± 0.40 | 90.99 ± 31.66 | 73.56 ± 4.80 | 4.97 |
| favour-new, worst case (first exchange) | (a) per-guard | 10 | 62.49 ± 13.64 | 39.18 ± 10.43 | 445.82 ± 263.30 | 30681.02 ± 231.31 | 15623.91 ± 3242.50 | 4.97 |
| favour-new, worst case (first exchange) | (b) shared middle | 10 | 86.14 ± 1.82 | 37.88 ± 7.24 | 1046.64 ± 452.64 | 30742.85 ± 183.16 | 19075.11 ± 962.99 | 4.97 |
| favour-new, worst case (first exchange) | (c) all shared | 10 | 80.22 ± 1.89 | 85.80 ± 3.24 | 1084.43 ± 115.69 | 30941.52 ± 57.76 | 25687.13 ± 491.47 | 4.97 |
| favour-new f=0.05, lifetime timing | (a) per-guard | 10 | 4.95 ± 0.50 | 4.95 ± 0.27 | 3.72 ± 0.09 | 39.37 ± 1.92 | 39.96 ± 1.24 | 4.97 |
| favour-new f=0.05, lifetime timing | (b) shared middle | 10 | 4.93 ± 0.56 | 5.01 ± 0.30 | 3.40 ± 0.09 | 43.52 ± 2.52 | 43.34 ± 1.88 | 4.97 |
| favour-new f=0.05, lifetime timing | (c) all shared | 10 | 4.92 ± 0.53 | 4.95 ± 0.25 | 3.22 ± 0.08 | 42.79 ± 5.30 | 41.82 ± 0.83 | 4.97 |
| favour-new f=0.2, lifetime timing | (a) per-guard | 10 | 4.86 ± 0.54 | 4.93 ± 0.27 | 3.72 ± 0.10 | 37.82 ± 1.59 | 40.12 ± 1.28 | 4.97 |
| favour-new f=0.2, lifetime timing | (b) shared middle | 10 | 4.86 ± 0.51 | 4.92 ± 0.27 | 3.42 ± 0.09 | 44.90 ± 6.98 | 43.74 ± 1.79 | 4.97 |
| favour-new f=0.2, lifetime timing | (c) all shared | 10 | 4.84 ± 0.53 | 4.85 ± 0.25 | 3.23 ± 0.07 | 42.53 ± 4.78 | 41.81 ± 0.97 | 4.97 |
| favour-new f=0.5, lifetime timing | (a) per-guard | 10 | 4.58 ± 0.39 | 4.69 ± 0.23 | 3.72 ± 0.09 | 37.55 ± 5.01 | 40.47 ± 1.26 | 4.97 |
| favour-new f=0.5, lifetime timing | (b) shared middle | 10 | 5.08 ± 0.51 | 4.74 ± 0.24 | 3.44 ± 0.10 | 77.83 ± 39.63 | 45.45 ± 2.54 | 4.97 |
| favour-new f=0.5, lifetime timing | (c) all shared | 10 | 5.06 ± 0.55 | 5.06 ± 0.28 | 3.24 ± 0.07 | 275.10 ± 158.34 | 52.67 ± 7.17 | 4.97 |
| geo spoof +50 ms, geo cap | (a) per-guard | 10 | 6.63 ± 1.11 | 4.85 ± 0.42 | 6.68 ± 0.37 | 67.20 ± 4.44 | 49.20 ± 2.21 | 4.97 |
| geo spoof +50 ms, geo cap | (b) shared middle | 10 | 7.14 ± 1.19 | 4.03 ± 0.71 | 8.42 ± 0.49 | 295.39 ± 87.77 | 95.58 ± 6.56 | 4.97 |
| geo spoof +50 ms, geo cap | (c) all shared | 10 | 6.65 ± 1.00 | 4.55 ± 0.65 | 7.91 ± 0.48 | 323.25 ± 81.17 | 92.56 ± 7.97 | 4.97 |
| geo spoof +50 ms, no geo cap | (a) per-guard | 10 | 7.90 ± 1.19 | 4.57 ± 0.40 | 4.00 ± 0.17 | 98.99 ± 8.84 | 43.81 ± 2.13 | 4.97 |
| geo spoof +50 ms, no geo cap | (b) shared middle | 10 | 9.99 ± 1.59 | 3.32 ± 0.88 | 4.14 ± 0.25 | 3291.60 ± 323.95 | 264.20 ± 34.40 | 4.97 |
| geo spoof +50 ms, no geo cap | (c) all shared | 10 | 9.63 ± 1.46 | 3.68 ± 0.89 | 3.97 ± 0.20 | 3121.05 ± 419.42 | 250.57 ± 36.36 | 4.97 |
| geo spoof +100 ms, geo cap | (a) per-guard | 10 | 6.20 ± 0.88 | 4.89 ± 0.43 | 6.99 ± 0.38 | 66.49 ± 4.63 | 52.39 ± 3.55 | 4.97 |
| geo spoof +100 ms, geo cap | (b) shared middle | 10 | 6.54 ± 0.94 | 3.98 ± 0.72 | 8.90 ± 0.72 | 311.63 ± 102.37 | 135.26 ± 18.92 | 4.97 |
| geo spoof +100 ms, geo cap | (c) all shared | 10 | 5.95 ± 0.73 | 4.67 ± 0.57 | 8.82 ± 0.79 | 696.62 ± 291.99 | 175.21 ± 42.13 | 4.97 |
| geo spoof +100 ms, no geo cap | (a) per-guard | 10 | 8.03 ± 1.15 | 4.60 ± 0.45 | 4.07 ± 0.14 | 123.45 ± 11.29 | 45.47 ± 2.10 | 4.97 |
| geo spoof +100 ms, no geo cap | (b) shared middle | 10 | 10.12 ± 1.63 | 3.20 ± 0.91 | 4.19 ± 0.26 | 4753.58 ± 638.36 | 366.11 ± 61.21 | 4.97 |
| geo spoof +100 ms, no geo cap | (c) all shared | 10 | 9.68 ± 1.44 | 3.76 ± 0.84 | 4.03 ± 0.20 | 5445.43 ± 486.62 | 410.13 ± 49.70 | 4.97 |

## C2 Efficiency vs σ

| version | sigma | n | excess h3–4 (%) | excess h2 (%) | median RTT (s) | > 1 s (%) | overloaded (%) | TV mid (%) |
|---|---|---|---|---|---|---|---|---|
| (a) per-guard | 0 | 10 | 3.43 ± 0.02 | 3.46 ± 0.03 |  |  |  |  |
| (a) per-guard | 0.25 | 10 | 3.45 ± 0.04 | 3.54 ± 0.06 |  |  |  |  |
| (a) per-guard | 0.5 | 10 | 3.49 ± 0.06 | 3.80 ± 0.12 |  |  |  |  |
| (a) per-guard | 0.67 | 10 | 3.74 ± 0.09 | 4.27 ± 0.15 | 0.30 ± 0.01 | 29.33 ± 3.47 | 26.77 ± 3.58 | 0.78 ± 0.01 |
| (b) shared middle | 0 | 10 | 3.38 ± 0.02 | 3.83 ± 0.05 |  |  |  |  |
| (b) shared middle | 0.25 | 10 | 3.47 ± 0.06 | 4.04 ± 0.18 |  |  |  |  |
| (b) shared middle | 0.5 | 10 | 3.47 ± 0.09 | 4.33 ± 0.15 |  |  |  |  |
| (b) shared middle | 0.67 | 10 | 3.41 ± 0.09 | 4.59 ± 0.24 | 0.31 ± 0.01 | 30.32 ± 3.45 | 27.50 ± 3.59 | 1.29 ± 0.04 |
| (c) all shared | 0 | 10 | 3.28 ± 0.02 | 3.70 ± 0.05 |  |  |  |  |
| (c) all shared | 0.25 | 10 | 3.30 ± 0.03 | 3.98 ± 0.18 |  |  |  |  |
| (c) all shared | 0.5 | 10 | 3.28 ± 0.05 | 4.24 ± 0.22 |  |  |  |  |
| (c) all shared | 0.67 | 10 | 3.22 ± 0.07 | 4.60 ± 0.30 | 0.31 ± 0.01 | 31.63 ± 3.17 | 27.87 ± 3.55 | 1.20 ± 0.02 |

## C2 Capacity drop at 37 min and hourly switching

| version | before (%) | 0–30 min (%) | 30–60 min (%) | recovery (min) | seeds recovered | hourly switching (%) |
|---|---|---|---|---|---|---|
| (a) per-guard | 8.98 ± 0.48 | 17.50 ± 0.74 | 7.80 ± 1.49 | 13.00 ± 0.67 | 10/10 | 7.87 ± 0.39 |
| (b) shared middle | 10.00 ± 0.53 | 22.10 ± 1.18 | 12.02 ± 3.26 | 32.44 ± 16.86 | 9/10 | 8.32 ± 0.42 |
| (c) all shared | 11.44 ± 0.71 | 25.22 ± 1.35 | 15.29 ± 2.01 | 30.22 ± 14.52 | 9/10 | 8.01 ± 0.44 |

## C2 12-hour runs, 30 % of relays change capacity hourly (excess %)

| version | dishonest | 0–3 h | 3–6 h | 6–9 h | 9–12 h |
|---|---|---|---|---|---|
| (a) per-guard | 0.0 | 11.59 ± 0.53 | 14.89 ± 0.86 | 17.69 ± 0.95 | 18.61 ± 0.94 |
| (a) per-guard | 0.2 | 12.18 ± 0.66 | 15.23 ± 1.27 | 18.10 ± 1.18 | 18.98 ± 1.36 |
| (b) shared middle | 0.0 | 11.83 ± 0.47 | 12.31 ± 0.75 | 14.40 ± 0.84 | 15.37 ± 0.99 |
| (b) shared middle | 0.2 | 12.94 ± 0.73 | 14.12 ± 1.14 | 16.45 ± 1.20 | 17.63 ± 1.19 |
| (c) all shared | 0.0 | 11.97 ± 0.49 | 10.10 ± 0.70 | 11.80 ± 0.81 | 12.57 ± 0.84 |
| (c) all shared | 0.2 | 12.91 ± 0.74 | 11.27 ± 0.83 | 12.98 ± 1.08 | 13.89 ± 0.85 |

## C2 Capture by 20 % dishonest choosers (6 h), Theorem 6.4 check

| version | strategy | n | share h1–6 (%) | hour 6 (%) | excess (%) | capacity (%) | Thm 6.4 violated (seeds) | lemma-corrected bound violated (seeds) | LHS / lemma-corrected bound (max over t, mean) | envelope / actual ref(A) at 6 h | LHS/(bound+measured poisoning) | poisoning share of LHS |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| (a) per-guard | honest | 10 | 9.96 ± 0.28 | 9.99 ± 0.29 | 3.86 ± 0.10 | 9.94 |  |  |  |  |  |  |
| (a) per-guard | persistent | 10 | 11.48 ± 0.39 | 11.61 ± 0.40 | 3.89 ± 0.19 | 9.94 | 2/10 | 0/10 | 0.28 | 1.98 | 0.85 | 0.07 |
| (a) per-guard | bait-and-switch | 10 | 11.18 ± 0.36 | 11.49 ± 0.38 | 3.98 ± 0.20 | 9.94 | 0/10 | 0/10 | 0.22 | 1.93 | 0.70 | 0.05 |
| (a) per-guard | extreme | 10 | 11.48 ± 0.39 | 11.61 ± 0.40 | 3.89 ± 0.19 | 9.94 | 2/10 | 0/10 | 0.28 | 1.98 | 0.85 | 0.07 |
| (b) shared middle | honest | 10 | 9.93 ± 0.29 | 9.94 ± 0.32 | 3.65 ± 0.12 | 9.94 |  |  |  |  |  |  |
| (b) shared middle | persistent | 10 | 11.58 ± 0.42 | 11.55 ± 0.40 | 3.77 ± 0.25 | 9.94 | 6/10 | 0/10 | 0.22 | 2.05 | 0.57 | 0.80 |
| (b) shared middle | bait-and-switch | 10 | 11.40 ± 0.39 | 11.49 ± 0.41 | 3.76 ± 0.25 | 9.94 | 1/10 | 0/10 | 0.18 | 1.96 | 0.51 | 0.81 |
| (b) shared middle | extreme | 10 | 11.58 ± 0.42 | 11.55 ± 0.40 | 3.77 ± 0.25 | 9.94 | 6/10 | 0/10 | 0.22 | 2.05 | 0.57 | 0.80 |
| (c) all shared | honest | 10 | 9.92 ± 0.32 | 9.91 ± 0.33 | 3.50 ± 0.10 | 9.94 |  |  |  |  |  |  |
| (c) all shared | persistent | 10 | 11.70 ± 0.44 | 11.64 ± 0.42 | 3.73 ± 0.25 | 9.94 | 5/10 | 0/10 | 0.23 | 2.20 | 0.55 | 0.80 |
| (c) all shared | bait-and-switch | 10 | 11.91 ± 0.38 | 11.99 ± 0.36 | 4.05 ± 0.22 | 9.94 | 5/10 | 0/10 | 0.20 | 1.92 | 0.55 | 0.81 |
| (c) all shared | extreme (unprojected) | 10 | 12.26 ± 0.49 | 12.01 ± 0.36 | 4.94 ± 0.67 | 9.94 | 10/10 | 0/10 | 0.33 | 2.14 | 0.65 | 0.80 |

## C2 MirageFlow (attacker's share of choices, %, hours 3–4)

| version | cluster_n | share | capacity |
|---|---|---|---|
| (a) per-guard | 1 | 5.01 ± 0.20 | 4.97 |
| (a) per-guard | 2 | 4.27 ± 0.18 | 4.97 |
| (a) per-guard | 5 | 3.55 ± 0.21 | 4.97 |
| (a) per-guard | 10 | 3.28 ± 0.27 | 4.97 |
| (a) per-guard | 20 | 3.14 ± 0.35 | 4.97 |
| (b) shared middle | 1 | 4.99 ± 0.22 | 4.97 |
| (b) shared middle | 2 | 4.18 ± 0.20 | 4.97 |
| (b) shared middle | 5 | 3.53 ± 0.18 | 4.97 |
| (b) shared middle | 10 | 3.23 ± 0.27 | 4.97 |
| (b) shared middle | 20 | 2.99 ± 0.37 | 4.97 |
| (c) all shared | 1 | 4.98 ± 0.21 | 4.97 |
| (c) all shared | 2 | 4.19 ± 0.18 | 4.97 |
| (c) all shared | 5 | 3.52 ± 0.19 | 4.97 |
| (c) all shared | 10 | 3.18 ± 0.29 | 4.97 |
| (c) all shared | 20 | 2.94 ± 0.44 | 4.97 |

## C2 Dropping and selective DoS

| attack | version | middle share (%) | exit share (%) | excess (%) |
|---|---|---|---|---|
| drop φ=0.05 | (a) per-guard | 4.63 ± 0.41 | 4.99 ± 0.28 | 3.31 ± 0.09 |
| drop φ=0.2 | (a) per-guard | 2.59 ± 0.20 | 3.38 ± 0.27 | 3.51 ± 0.14 |
| drop φ=0.5 | (a) per-guard | 0.00 ± 0.00 | 0.00 ± 0.00 | 6.61 ± 0.17 |
| selective DoS | (a) per-guard | 5.36 ± 0.74 | 0.00 ± 0.00 | 5.36 ± 0.17 |
| drop φ=0.05 | (b) shared middle | 4.86 ± 0.50 | 4.97 ± 0.30 | 2.97 ± 0.07 |
| drop φ=0.2 | (b) shared middle | 3.15 ± 0.30 | 3.54 ± 0.24 | 2.82 ± 0.17 |
| drop φ=0.5 | (b) shared middle | 0.00 ± 0.00 | 0.00 ± 0.00 | 6.36 ± 0.21 |
| selective DoS | (b) shared middle | 6.36 ± 1.01 | 0.00 ± 0.00 | 4.83 ± 0.18 |
| drop φ=0.05 | (c) all shared | 4.88 ± 0.49 | 5.17 ± 0.26 | 2.75 ± 0.04 |
| drop φ=0.2 | (c) all shared | 3.27 ± 0.36 | 5.62 ± 0.36 | 1.97 ± 0.12 |
| drop φ=0.5 | (c) all shared | 0.00 ± 0.00 | 0.04 ± 0.06 | 8.65 ± 2.35 |
| selective DoS | (c) all shared | 6.14 ± 0.97 | 0.00 ± 0.00 | 8.44 ± 2.33 |

## C2 Guard discovery (σ = 0.67, 4 h)

| version | n_linked | guessed | tor |
|---|---|---|---|
| (a) per-guard | 10 | 4.34 ± 0.83 | 3.64 |
| (a) per-guard | 50 | 8.22 ± 0.67 | 3.64 |
| (a) per-guard | 200 | 26.85 ± 0.95 | 3.64 |
| (a) per-guard | 1000 | 92.80 ± 0.36 | 3.64 |
| (b) shared middle | 10 | 3.60 ± 0.85 | 3.64 |
| (b) shared middle | 50 | 3.60 ± 0.85 | 3.64 |
| (b) shared middle | 200 | 3.60 ± 0.85 | 3.64 |
| (b) shared middle | 1000 | 3.60 ± 0.85 | 3.64 |
| (c) all shared | 10 | 3.60 ± 0.85 | 3.64 |
| (c) all shared | 50 | 3.60 ± 0.85 | 3.64 |
| (c) all shared | 200 | 3.60 ± 0.85 | 3.64 |
| (c) all shared | 1000 | 3.60 ± 0.85 | 3.64 |

## C2 Overhead

| version | probes_per_guard_window | probes_per_middle_window | KBps_per_guard | KBps_per_middle | probe_share_sim_pct |
|---|---|---|---|---|---|
| (a) per-guard | 192 | 171 | 7.7 | 6.8 | 1.02 ± 0.00 |
| (b) shared middle | 194 | 169 | 7.7 | 6.8 | 1.02 ± 0.00 |
| (c) all shared | 191 | 172 | 7.7 | 6.9 | 1.02 ± 0.00 |

## A4 Drift-lemma check (middle position; per-step: π̄ᵗ⁺¹ ≤ max(π̄ᵗ, e^θ dᵗ); cumulative: max π̄ᵗ / max(π̄⁰, e^θ max_{s≤t} dˢ))

| version | run | seeds | step_viol_seeds_A | step_viol_frac_A | cum_ratio_max_A | step_viol_seeds_rand | cum_ratio_max_rand | maj_fail_frac | hon_seats_min |
|---|---|---|---|---|---|---|---|---|---|
| (a) per-guard | 12 h, β=0.0 | 10 | 0 | 0.0 | 0.8152 | 0 | 0.8066 | 0.0 | 1.0 |
| (a) per-guard | 12 h, β=0.2 | 10 | 0 | 0.0 | 0.8091 | 0 | 0.7587 | 0.0 | 0.64 |
| (a) per-guard | capture, honest | 10 | 0 | 0.0 | 0.8152 | 0 | 0.8066 | 0.0 | 1.0 |
| (a) per-guard | capture, persistent | 10 | 0 | 0.0 | 0.8091 | 0 | 0.7587 | 0.0 | 0.66 |
| (a) per-guard | capture, bait-and-switch | 10 | 0 | 0.0 | 0.8134 | 0 | 0.7674 | 0.0 | 0.66 |
| (a) per-guard | capture, extreme | 10 | 0 | 0.0 | 0.8091 | 0 | 0.7587 | 0.0 | 0.66 |
| (b) shared middle | 12 h, β=0.0 | 10 | 0 | 0.0 | 0.8113 | 0 | 0.8176 | 0.0 | 1.0 |
| (b) shared middle | 12 h, β=0.2 | 10 | 0 | 0.0 | 0.8452 | 0 | 0.7903 | 0.0 | 0.64 |
| (b) shared middle | capture, honest | 10 | 0 | 0.0 | 0.7967 | 0 | 0.7955 | 0.0 | 1.0 |
| (b) shared middle | capture, persistent | 10 | 0 | 0.0 | 0.8162 | 0 | 0.7903 | 0.0 | 0.66 |
| (b) shared middle | capture, bait-and-switch | 10 | 0 | 0.0 | 0.8167 | 0 | 0.7734 | 0.0 | 0.66 |
| (b) shared middle | capture, extreme | 10 | 0 | 0.0 | 0.8162 | 0 | 0.7903 | 0.0 | 0.66 |
| (c) all shared | 12 h, β=0.0 | 10 | 0 | 0.0 | 0.8026 | 0 | 0.8015 | 0.0 | 1.0 |
| (c) all shared | 12 h, β=0.2 | 10 | 0 | 0.0 | 0.8178 | 0 | 0.794 | 0.0 | 0.64 |
| (c) all shared | capture, honest | 10 | 0 | 0.0 | 0.8026 | 0 | 0.8015 | 0.0 | 1.0 |
| (c) all shared | capture, persistent | 10 | 0 | 0.0 | 0.8154 | 0 | 0.794 | 0.0 | 0.66 |
| (c) all shared | capture, bait-and-switch | 10 | 0 | 0.0 | 0.8735 | 0 | 0.7852 | 0.0 | 0.66 |
| (c) all shared | capture, extreme | 10 | 0 | 0.0 | 0.9571 | 0 | 0.87 | 0.0 | 0.66 |

## C3 Probe load scaled to the real network's share

| version | sigma | excess, probe load scaled to 0.44 % (%) | excess, unscaled (%) | probe share, scaled (%) |
|---|---|---|---|---|
| (a) per-guard | 0 | 2.25 ± 0.02 | 3.43 ± 0.02 | 0.45 ± 0.00 |
| (a) per-guard | 0.67 | 2.65 ± 0.09 | 3.74 ± 0.09 | 0.44 ± 0.00 |
| (b) shared middle | 0 | 2.18 ± 0.02 | 3.38 ± 0.02 | 0.45 ± 0.00 |
| (b) shared middle | 0.67 | 2.33 ± 0.09 | 3.41 ± 0.09 | 0.44 ± 0.00 |
| (c) all shared | 0 | 2.06 ± 0.01 | 3.28 ± 0.02 | 0.45 ± 0.00 |
| (c) all shared | 0.67 | 2.10 ± 0.06 | 3.22 ± 0.07 | 0.44 ± 0.00 |

## C4 sbws with 5-day measurement averaging

| guards | metric | averaged (%) | averaged, h2 (%) | hourly, no averaging (%) |
|---|---|---|---|---|
| consensus guards | excess σ=0, h3–4 | 5.17 ± 0.12 | 22.16 | 141.57 |
| consensus guards | excess σ=0.25, h3–4 | 11.06 ± 1.74 | 31.20 | 101.62 |
| consensus guards | excess σ=0.5, h3–4 | 19.98 ± 3.03 | 36.92 | 84.12 |
| consensus guards | excess σ=0.67, h3–4 | 23.55 ± 3.15 | 37.08 | 80.98 |
| consensus guards | 30–60 min after drop | 34.37 ± 2.43 |  |  |
| consensus guards | hourly switching | 48.86 ± 3.89 |  |  |
| own guards | excess σ=0, h3–4 | 7.15 ± 0.17 | 36.91 | 139.74 |
| own guards | excess σ=0.25, h3–4 | 16.93 ± 1.52 | 51.60 | 106.17 |
| own guards | excess σ=0.5, h3–4 | 26.00 ± 1.78 | 61.00 | 94.07 |
| own guards | excess σ=0.67, h3–4 | 29.95 ± 1.90 | 62.35 | 92.73 |
| own guards | 30–60 min after drop | 67.35 ± 1.91 |  |  |
| own guards | hourly switching | 66.23 ± 3.81 |  |  |
| consensus guards | 12 h, 0–3 h | 54.98 ± 5.56 |  |  |
| consensus guards | 12 h, 3–6 h | 59.93 ± 12.13 |  |  |
| consensus guards | 12 h, 6–9 h | 67.88 ± 9.81 |  |  |
| consensus guards | 12 h, 9–12 h | 76.90 ± 2.86 |  |  |
| consensus guards | MirageFlow n=1, attacker share | 5.22 ± 0.80 |  |  |
| consensus guards | MirageFlow n=2, attacker share | 10.85 ± 1.66 |  |  |
| consensus guards | MirageFlow n=5, attacker share | 16.06 ± 1.72 |  |  |
| consensus guards | MirageFlow n=10, attacker share | 25.44 ± 3.08 |  |  |
| consensus guards | MirageFlow n=20, attacker share | 46.78 ± 3.38 |  |  |

## C5 Internal buffering: probes vs self-reported utilisation (attacker reports 10 % utilisation)

| version | readings | middle share (%) | exit share (%) | selections (%) | excess (%) | capacity (%) |
|---|---|---|---|---|---|---|
| (a) per-guard | probes | 4.98 ± 0.49 | 5.03 ± 0.28 | 5.01 ± 0.20 | 3.74 ± 0.09 | 4.97 |
| (a) per-guard | self-report | 29.09 ± 5.89 | 21.70 ± 2.88 | 25.40 ± 3.64 | 89.76 ± 33.51 | 4.97 |
| (b) shared middle | probes | 4.98 ± 0.53 | 4.99 ± 0.29 | 4.99 ± 0.22 | 3.41 ± 0.09 | 4.97 |
| (b) shared middle | self-report | 59.29 ± 2.31 | 22.01 ± 2.96 | 40.65 ± 2.06 | 732.62 ± 315.56 | 4.97 |
| (c) all shared | probes | 4.97 ± 0.52 | 4.99 ± 0.25 | 4.98 ± 0.21 | 3.22 ± 0.07 | 4.97 |
| (c) all shared | self-report | 58.03 ± 3.26 | 64.33 ± 2.61 | 61.18 ± 1.49 | 767.11 ± 161.93 | 4.97 |
