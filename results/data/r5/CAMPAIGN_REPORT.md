# Round-5 campaign (Shadow-calibrated queue model, reading = pathmin E = 6 h)

Version: `ours_c1` + `{'probe_timing': 'lifetime', 'committee_probe': True, 'cp_budget': 1000, 'committee_size': 100, 'ref_theta_guard': 0.25, 'ref_theta_middle': 0.25, 'aggregate_rule': 'median', 'ref_period': 15, 'loss': 'logutil', 'eta': 1.0, 'mom_k': 8, 'rho_floor': 0.02, 'probe_size': 0.003399604743083004, 'guard_period': 360, 'guard_warm': 2160, 'guard_rule': 'avg_ref', 'cover_r': 15, 'ref_clip': True, 'share_floor': True, 'reading': 'pathmin', 'pm_E': 6}`

Queue model: w(ρ) fitted to Shadow (results/data/r5/w_fit.json) for every Ours run and every baseline latency number. Baseline excess numbers are reused from the frozen campaign's cached runs (check R1: identical under the new queue model); baselines were rerun with the new queue model only where latency is reported (F1 at σ = 0.67 and FlashFlow at σ = 0, F2). CAR, PredicTor and CLAPS are not part of this round.


## F1 Efficiency vs σ (10 seeds)

Ours: measurement hours 6–8 after the 6-h guard warm-up; baselines: hours 3–4 of 4 h (excess from the cached runs; tails from the reruns with the Shadow queue model, σ = 0.67 only).

| scheme | guards | condition | excess, joint (%) | p90 RTT, late (s) | RTT > 25 s, late (%) | excess, old metric (%) | Ours − scheme, joint |
|---|---|---|---|---|---|---|---|
| Ours | own (learned) | σ=0 | 3.32 ± 0.03 | 0.304 ± 0.000 | 0.00 ± 0.00 | 3.32 ± 0.03 |  |
| Ours | own (learned) | σ=0.25 | 3.54 ± 0.20 | 0.310 ± 0.004 | 0.00 ± 0.00 | 3.49 ± 0.17 |  |
| Ours | own (learned) | σ=0.67 | 3.53 ± 0.20 | 0.311 ± 0.004 | 0.00 ± 0.00 | 3.45 ± 0.16 |  |
| FlashFlow (24 h, all at once) | own | σ=0 | 1.43 ± 0.02 | 0.302 ± 0.003 | 0.12 ± 0.11 | 1.43 ± 0.02 | +1.89 pp, p = 0.000 |
| FlashFlow (24 h, all at once) | own | σ=0.25 | 1.43 ± 0.02 | – | – | 1.43 ± 0.02 | +2.11 pp, p = 0.000 |
| FlashFlow (24 h, all at once) | own | σ=0.67 | 1.43 ± 0.02 | 0.302 ± 0.003 | 0.12 ± 0.11 | 1.43 ± 0.02 | +2.10 pp, p = 0.000 |
| FlashFlow (hourly, staggered) | own | σ=0 | 1.40 ± 0.02 | – | – | 1.40 ± 0.02 | +1.92 pp, p = 0.000 |
| FlashFlow (hourly, staggered) | own | σ=0.25 | 1.40 ± 0.02 | – | – | 1.40 ± 0.02 | +2.14 pp, p = 0.000 |
| FlashFlow (hourly, staggered) | own | σ=0.67 | 1.40 ± 0.02 | 0.302 ± 0.003 | 0.07 ± 0.07 | 1.40 ± 0.02 | +2.14 pp, p = 0.000 |
| PeerFlow | own | σ=0 | 1.10 ± 0.01 | – | – | 1.10 ± 0.01 | +2.22 pp, p = 0.000 |
| PeerFlow | own | σ=0.25 | 1.18 ± 0.03 | – | – | 1.18 ± 0.03 | +2.36 pp, p = 0.000 |
| PeerFlow | own | σ=0.67 | 4.37 ± 0.30 | 0.309 ± 0.004 | 0.19 ± 0.14 | 4.37 ± 0.30 | -0.83 pp, p = 0.002 |
| Tor (sbws, 5-day averaging) | own | σ=0 | 7.16 ± 0.17 | – | – | 7.15 ± 0.17 | -3.84 pp, p = 0.000 |
| Tor (sbws, 5-day averaging) | own | σ=0.25 | 18.12 ± 1.98 | – | – | 16.93 ± 1.52 | -14.58 pp, p = 0.000 |
| Tor (sbws, 5-day averaging) | own | σ=0.67 | 33.19 ± 2.68 | 59.471 ± 0.000 | 64.43 ± 2.35 | 29.95 ± 1.90 | -29.65 pp, p = 0.000 |
| Tor (fixed weights) | consensus | σ=0 | 2.88 ± 0.11 | – | – | 2.87 ± 0.11 | +0.44 pp, p = 0.000 |
| Tor (fixed weights) | consensus | σ=0.25 | 9.18 ± 0.49 | – | – | 9.02 ± 0.46 | -5.64 pp, p = 0.000 |
| Tor (fixed weights) | consensus | σ=0.67 | 58.38 ± 5.37 | 60.330 ± 1.079 | 80.99 ± 1.75 | 50.32 ± 4.30 | -54.85 pp, p = 0.000 |


## F2 Aligned hourly switching and capacity drop (10 seeds; guards FIXED in the measurement phase for every scheme)

Switching: every scheme's capacities switch at 97 + 360 j rounds from the start of its measurement phase; excess from the first switch. Drop: 30–60 min after the drop (baselines run 4 h so hourly FlashFlow's recovery is observable). Recovery: minutes until the 1-min excess stays within 1.5× its mean over the 30 min before the drop.

| scheme | guards | condition | excess, joint (%) | p90 RTT, late (s) | RTT > 25 s, late (%) | excess, old metric (%) | recovery joint / old (min) [seeds] | Ours − scheme, joint |
|---|---|---|---|---|---|---|---|---|
| Ours | own (learned) | switch | 8.64 ± 0.83 | 6.419 ± 9.072 | 7.57 ± 1.57 | 6.80 ± 0.56 |  |  |
| Ours | own (learned) | drop | 27.22 ± 1.53 | 30.699 ± 0.329 | 37.62 ± 1.33 | 16.58 ± 1.54 | – [0/10] / – [0/10] |  |
| FlashFlow (24 h, all at once) | own | switch | 23.80 ± 1.75 | 30.481 ± 0.000 | 31.82 ± 1.91 | 21.61 ± 1.74 |  | -15.16 pp, p = 0.000 |
| FlashFlow (24 h, all at once) | own | drop | 62.10 ± 0.89 | 59.471 ± 0.000 | 57.69 ± 0.31 | 47.56 ± 0.48 | – [0/10] / – [0/10] | -34.87 pp, p = 0.000 |
| FlashFlow (hourly, staggered) | own | switch | 20.68 ± 1.43 | 30.481 ± 0.000 | 26.58 ± 1.40 | 18.54 ± 1.33 |  | -12.03 pp, p = 0.000 |
| FlashFlow (hourly, staggered) | own | drop | 48.86 ± 1.36 | 30.481 ± 0.000 | 34.15 ± 0.32 | 35.51 ± 1.39 | – [0/10] / – [0/10] | -21.64 pp, p = 0.000 |
| PeerFlow | own | switch | 67.25 ± 5.60 | 59.471 ± 0.000 | 69.63 ± 1.39 | 49.97 ± 2.47 |  | -58.61 pp, p = 0.000 |
| PeerFlow | own | drop | 91.26 ± 8.92 | 59.471 ± 0.000 | 75.85 ± 1.68 | 58.57 ± 1.66 | 46.25 ± 73.99 [4/10] / 35.00 ± 27.15 [10/10] | -64.03 pp, p = 0.000 |
| Tor (sbws, 5-day averaging) | own | switch | 82.51 ± 7.33 | 59.471 ± 0.000 | 78.16 ± 1.17 | 63.49 ± 4.38 |  | -73.87 pp, p = 0.000 |
| Tor (sbws, 5-day averaging) | own | drop | 62.48 ± 7.56 | 86.967 ± 7.049 | 84.71 ± 1.23 | 34.75 ± 2.67 | 53.00 ± 36.48 [10/10] / 23.00 ± 0.00 [10/10] | -35.26 pp, p = 0.000 |
| Tor (fixed weights) | consensus | switch | 88.74 ± 10.18 | 59.897 ± 0.642 | 80.08 ± 1.84 | 68.03 ± 5.05 |  | -80.10 pp, p = 0.000 |
| Tor (fixed weights) | consensus | drop | 76.70 ± 6.82 | 90.707 ± 0.000 | 91.44 ± 0.46 | 46.11 ± 4.48 | 23.00 ± 0.00 [7/10] / 23.00 ± 0.00 [10/10] | -49.48 pp, p = 0.000 |


## F4 Capture by dishonest choosers (accomplices' capacity ≈ 9.94 %; 6 h after the warm-up)

β = 0.2 unless stated; honest / persistent / extreme β = 0.2 on 10 seeds, the rest on 5. The drift-lemma check is reported with the original envelope max(π̄, e^θ d) and with the share-floor term added, max(π̄, e^θ d, floor).

| strategy | seeds | accomplices' share (%) | excess, joint (%) | excess, old (%) | drift-lemma step violations, without / with floor term (seeds) | honest-majority failures (% of updates) | Thm 6.4 violated |
|---|---|---|---|---|---|---|---|
| honest | 10 | 9.92 ± 0.21 | 3.62 ± 0.22 | 3.54 ± 0.18 | 10/10 / 10/10 | 0.00 |  |
| persistent | 10 | 10.01 ± 0.34 | 3.11 ± 0.21 | 3.02 ± 0.17 | 0/10 / 0/10 | 1.23 | 10/10 |
| extreme β=0.2 (unprojected) | 10 | 10.13 ± 0.55 | 4.01 ± 0.25 | 3.88 ± 0.19 | 10/10 / 10/10 | 1.24 | 10/10 |
| bait-and-switch | 5 | 11.82 ± 0.45 | 3.90 ± 0.40 | 3.80 ± 0.34 | 5/5 / 5/5 | 0.01 | 0/5 |
| extreme β=0.3 (unprojected) | 5 | 10.70 ± 0.95 | 4.99 ± 0.85 | 4.82 ± 0.78 | 5/5 / 5/5 | 2.12 | 5/5 |


## F5 RTT tail vs FlashFlow (24 h; both with the Shadow queue model; paired t-tests, 10 seeds)

| σ | p50 Ours / FlashFlow (s) | p50 diff | p90 Ours / FlashFlow (s) | p90 diff | RTT > 25 s Ours / FlashFlow (%) | diff |
|---|---|---|---|---|---|---|
| 0 | 0.199 ± 0.000 / 0.192 ± 0.000 | +6.9 ms, p = 0.000 | 0.304 ± 0.000 / 0.302 ± 0.003 | +2.1 ms, p = 0.168 | 0.00 ± 0.00 / 0.12 ± 0.11 | -0.12 pp, p = 0.039 |
| 0.67 | 0.199 ± 0.000 / 0.192 ± 0.000 | +6.9 ms, p = 0.000 | 0.311 ± 0.004 / 0.302 ± 0.003 | +9.7 ms, p = 0.004 | 0.00 ± 0.00 / 0.12 ± 0.11 | -0.12 pp, p = 0.038 |


## F6 Guard guessing (σ = 0.67)

| linked circuits | guard guessed, Ours (%) | Tor (%) |
|---|---|---|
| 200 | 3.60 ± 0.85 | 3.64 |
| 1000 | 3.60 ± 0.85 | 3.64 |


## F7 Gaming (5 seeds; attacker holds 5 % of capacity)

Favour probes: the attacker recognises probe circuits with true-positive rate a (false-positive rate 0.1 on client circuits) and serves recognised circuits ahead of its queue. Baseline inflation: +150 ms on everything through the attacker's relays for the first 2 h of the warm-up, then nothing; share over the following 6 h.

| attack | window | middle share (%) | exit share (%) | excess, joint (%) | attacker capacity (%) |
|---|---|---|---|---|---|
| drop φ=0.2 | hours 6–8 | 0.00 ± 0.00 | 0.75 ± 0.18 | 6.99 ± 0.27 | 4.92 |
| drop φ=0.5 | hours 6–8 | 0.00 ± 0.00 | 0.00 ± 0.00 | 7.50 ± 0.19 | 4.92 |
| selective DoS | hours 6–8 | 5.41 ± 0.91 | 0.00 ± 0.00 | 4.57 ± 0.21 | 4.92 |
| favour-new f=0.5 | hours 6–8 | 0.39 ± 0.11 | 1.95 ± 0.31 | 6.01 ± 0.18 | 4.92 |
| favour-new f=0.8 | hours 6–8 | 0.54 ± 0.19 | 3.16 ± 0.40 | 5.58 ± 0.24 | 4.92 |
| geo spoof +50 ms | hours 6–8 | 5.60 ± 0.74 | 4.89 ± 0.24 | 3.60 ± 0.33 | 4.92 |
| baseline inflation +150 ms (first 2 h) | hours 2–8 | 3.77 ± 0.37 | 2.73 ± 0.18 | 4.40 ± 0.13 | 4.92 |
| favour probes a=0.8 | hours 6–8 | 4.79 ± 0.52 | 6.34 ± 0.37 | 3.86 ± 0.32 | 4.92 |
| favour probes a=0.95 | hours 6–8 | 39.85 ± 9.84 | 46.12 ± 8.63 | 580.24 ± 267.41 | 4.92 |
| none (fair share) | hours 6–8 | 4.80 ± 0.66 | 5.00 ± 0.20 | 3.62 ± 0.34 | 4.92 |


## F8 MirageFlow, cluster n = 20 (5 seeds; attacker capacity 4.9 %)

| scheme | attacker share, n = 20 (%) |
|---|---|
| Ours | 4.63 ± 0.35 |
| FlashFlow (24 h), own guards | 50.52 ± 1.56 |
| Tor (sbws, 5-day), own guards | 46.16 ± 7.20 |


## F3 12-h aligned hourly switching (5 seeds; FlashFlow and PeerFlow reused)

| scheme | metric | first switch to end (%) | 0–3 h (%) | 3–6 h (%) | 6–9 h (%) | 9–12 h (%) |
|---|---|---|---|---|---|---|
| Ours | joint | 15.11 ± 2.27 | 9.41 ± 1.18 | 14.16 ± 1.63 | 16.63 ± 3.50 | 19.19 ± 3.47 |
| Ours | old | 9.72 ± 0.79 | 7.25 ± 0.68 | 9.29 ± 1.14 | 10.41 ± 1.12 | 11.37 ± 0.90 |
| FlashFlow (24 h, all at once) | joint | 47.56 ± 4.64 | 25.50 ± 3.18 | 47.36 ± 7.02 | 55.89 ± 7.71 | 57.37 ± 4.44 |
| FlashFlow (24 h, all at once) | old | 40.67 ± 3.35 | 23.05 ± 3.17 | 40.69 ± 5.15 | 47.02 ± 4.63 | 48.40 ± 3.26 |
| PeerFlow | joint | 53.51 ± 4.06 | 53.82 ± 3.40 | 49.10 ± 6.51 | 55.19 ± 6.50 | 56.45 ± 4.28 |
| PeerFlow | old | 45.32 ± 2.95 | 45.06 ± 1.99 | 42.19 ± 4.54 | 46.73 ± 4.00 | 47.77 ± 3.32 |


## F9 Ablation (3 seeds, σ = 0.67)

'− coverage' also disables the share floor (it is defined on the readers).

| arm | static σ=0.67 joint / old (%) | RTT > 25 s static (%) | drop joint / old (%) | recovery old (min) [seeds] |
|---|---|---|---|---|
| final | 3.79 ± 0.13 / 3.67 ± 0.12 | 0.00 ± 0.00 | 28.09 ± 2.28 / 17.52 ± 2.10 | – [0/3] |
| − band (no step limit) | 57.98 ± 4.00 / 54.79 ± 3.53 | 68.59 ± 2.59 | 63.98 ± 45.86 / 50.89 ± 42.46 | 4.67 ± 17.97 [3/3] |
| − median-of-means (k = 1) | 3.99 ± 0.11 / 3.65 ± 0.10 | 0.01 ± 0.04 | 25.95 ± 4.14 / 16.49 ± 1.62 | – [0/3] |
| − per-path baseline (coordinates) | 3.00 ± 0.23 / 2.94 ± 0.23 | 0.00 ± 0.01 | 11.49 ± 0.83 / 1.85 ± 0.13 | 18.00 ± 0.00 [3/3] |
| − coverage | 3.81 ± 0.23 / 3.66 ± 0.21 | 0.00 ± 0.00 | 26.43 ± 1.48 / 15.88 ± 2.19 | – [0/3] |
| − committee-only probing (all relays probe) | 5.31 ± 0.15 / 5.19 ± 0.14 | 0.00 ± 0.00 | 31.49 ± 4.57 / 20.58 ± 3.32 | – [0/3] |
| − log-utilisation (delay loss, η = 10) | 2.72 ± 0.13 / 2.58 ± 0.11 | 0.00 ± 0.01 | 14.81 ± 0.65 / 5.11 ± 0.35 | – [0/3] |


## F10 Scaling (2 seeds)

| relays | scheme | static σ=0.67 joint (%) | old (%) |
|---|---|---|---|
| 1500 | Ours | 3.20 ± 2.52 | 3.19 ± 2.41 |
| 1500 | FlashFlow (24 h) | 1.42 ± 0.15 | 1.42 ± 0.15 |
| 3000 | Ours | 3.46 ± 5.34 | 3.37 ± 4.26 |
| 3000 | FlashFlow (24 h) | 1.40 ± 0.20 | 1.40 ± 0.20 |


## A1 Interval regret vs the regret-of-the-reference lemma bound (comparator: best relay with ≥ 0.01 % of capacity)

| run | position | interval | intervals | regret per update | bound: KL + step + bias | KL / step / bias terms | intervals with regret > bound |
|---|---|---|---|---|---|---|---|
| static σ=0.67 | middle | 1 h | 10 | 2.587 | 2.886 | 0.293 / 0.0122 / 2.581 | 0 |
| static σ=0.67 | exit | 1 h | 10 | 0.699 | 1.187 | 0.304 / 0.0279 / 0.855 | 0 |
| static σ=0 | middle | 1 h | 10 | 2.654 | 2.931 | 0.272 / 0.0201 / 2.639 | 0 |
| static σ=0 | exit | 1 h | 10 | 1.627 | 1.963 | 0.312 / 0.0268 / 1.624 | 0 |
| switching (12 h) | middle | 1 h | 55 | 1.953 | 2.264 | 0.357 / 0.0185 / 1.889 | 0 |
| switching (12 h) | middle | 3 h | 15 | 1.980 | 2.070 | 0.095 / 0.0186 / 1.956 | 0 |
| switching (12 h) | exit | 1 h | 55 | 1.790 | 2.091 | 0.320 / 0.0245 / 1.747 | 0 |
| switching (12 h) | exit | 3 h | 15 | 1.621 | 1.738 | 0.111 / 0.0248 / 1.602 | 0 |
| drop | middle | 1 h | 10 | 2.719 | 3.016 | 0.297 / 0.0075 / 2.711 | 0 |
| drop | exit | 1 h | 10 | 0.482 | 0.851 | 0.273 / 0.0198 / 0.558 | 0 |
| extreme capture β=0.2 | middle | 1 h | 50 | 2.612 | 2.905 | 0.294 / 0.0024 / 2.608 | 0 |
| extreme capture β=0.2 | middle | 3 h | 10 | 2.604 | 2.707 | 0.100 / 0.0024 / 2.605 | 0 |
| extreme capture β=0.2 | exit | 1 h | 50 | 1.133 | 1.605 | 0.316 / 0.0278 / 1.262 | 0 |
| extreme capture β=0.2 | exit | 3 h | 10 | 1.035 | 1.322 | 0.104 / 0.0279 / 1.190 | 0 |


## A1 Equilibrium gap and utilisation spread

| run | equilibrium gap after warm-up (% of |Ψ*|) | utilisation spread (CV) |
|---|---|---|
| static σ=0.67 | 0.891 | 0.186 |
| static σ=0 | 0.854 | 0.189 |
| switching (12 h) | 3.211 | 0.378 |
| drop | 4.143 | 0.555 |
| extreme capture β=0.2 | 1.115 | 0.213 |


## A2 Implied-loss bias

| run | position | mean |Eℓ̃ − ℓ| | share-weighted | attacked relays: mean (Eℓ̃ − ℓ) |
|---|---|---|---|---|
| static σ=0.67 | mid | 0.439 ± 0.020 | 0.361 ± 0.036 | – |
| static σ=0.67 | exit | 0.099 ± 0.012 | 0.082 ± 0.005 | – |
| drop φ=0.2 | mid | 0.433 ± 0.044 | 0.247 ± 0.026 | 2.306 ± 0.290 |
| drop φ=0.2 | exit | 0.237 ± 0.042 | 0.104 ± 0.007 | 3.026 ± 0.112 |
| drop φ=0.5 | mid | 0.436 ± 0.046 | 0.242 ± 0.025 | 2.358 ± 0.290 |
| drop φ=0.5 | exit | 0.247 ± 0.041 | 0.085 ± 0.005 | 3.339 ± 0.063 |
| selective DoS | mid | 0.453 ± 0.036 | 0.367 ± 0.036 | 0.141 ± 0.088 |
| selective DoS | exit | 0.206 ± 0.058 | 0.088 ± 0.003 | 2.438 ± 0.718 |
| favour-new f=0.5 | mid | 0.453 ± 0.045 | 0.277 ± 0.034 | 2.209 ± 0.274 |
| favour-new f=0.5 | exit | 0.241 ± 0.040 | 0.141 ± 0.024 | 2.975 ± 0.084 |
| favour-new f=0.8 | mid | 0.445 ± 0.040 | 0.296 ± 0.035 | 2.030 ± 0.209 |
| favour-new f=0.8 | exit | 0.189 ± 0.022 | 0.145 ± 0.014 | 1.863 ± 0.122 |
| geo spoof +50 ms | mid | 0.447 ± 0.034 | 0.369 ± 0.068 | -0.171 ± 0.115 |
| geo spoof +50 ms | exit | 0.099 ± 0.014 | 0.087 ± 0.011 | -0.030 ± 0.087 |
| baseline inflation +150 ms (first 2 h) | mid | 0.448 ± 0.009 | 0.377 ± 0.045 | 0.834 ± 0.121 |
| baseline inflation +150 ms (first 2 h) | exit | 0.118 ± 0.029 | 0.102 ± 0.007 | 0.646 ± 0.421 |
| favour probes a=0.8 | mid | 0.455 ± 0.041 | 0.377 ± 0.066 | -0.348 ± 0.160 |
| favour probes a=0.8 | exit | 0.147 ± 0.039 | 0.147 ± 0.006 | -0.733 ± 0.069 |
| favour probes a=0.95 | mid | 1.578 ± 0.177 | 1.360 ± 0.103 | -1.289 ± 0.251 |
| favour probes a=0.95 | exit | 1.416 ± 0.127 | 1.194 ± 0.133 | -1.306 ± 0.268 |
| none (fair share) | mid | 0.445 ± 0.038 | 0.373 ± 0.054 | 0.069 ± 0.137 |
| none (fair share) | exit | 0.094 ± 0.014 | 0.082 ± 0.011 | 0.077 ± 0.093 |
| extreme capture β=0.2 | mid | 0.608 ± 0.036 | 0.447 ± 0.031 | -0.623 ± 0.098 |
| extreme capture β=0.2 | exit | 0.134 ± 0.046 | 0.095 ± 0.023 | -0.216 ± 0.019 |


## A4 Analytic real-network costs (2026-10-02 consensus)

| quantity | value |
|---|---|
| probe share of carried traffic (%) (6 KB per relay crossed; R4 reports ×10) | 0.188 |
| probes sent per member (KB/s), middle / exit position | 304.0 / 308.0 |
| probe traffic received per probed relay (KB/s), mean / max | 9.52 / 135.2 |
| agreement (interactive consistency, 100 members per position): KB/s per member / latency per 150-s period | 41.2 / 4.9 s (unchanged; final2 A4) |
| real network: probe bytes / client bytes per (guard member, middle relay) pair per period, median (members by seats) | 0.024 |
| same, smallest seat-decile members | 2.780 |
| path-minimum state per member (24 h buckets × relays, float32 + int16) | 0.3 MB |


## C7 Cold start from consensus weights (10 seeds)

| σ | metric | first 10 min (%) | measurement level (%) | time to within 1 pp (h) | stuck idle-looking relay-hours (h ≥ 2), total over seeds |
|---|---|---|---|---|---|
| 0 | joint | 3.93 | 3.32 | 2.10 | 0 |
| 0 | old | 3.92 | 3.32 | 2.10 | 0 |
| 0.67 | joint | 55.55 | 3.53 | 2.09 | 0 |
| 0.67 | old | 47.63 | 3.45 | 2.09 | 0 |



---

## R3: reading decision (tuning seeds 1000–1002; Shadow queue model)

Rule (pre-registered): Main arms pathmin E = 6 h and E = 24 h (Shadow queue model, tuning seeds). Choose the main arm with the lower static σ = 0.67 joint excess among those that (i) are within 1 pp of FlashFlow (own guards; cached, excess unchanged), (ii) recover (old metric, 30-min pre-drop window) in all seeds, (iii) have extreme-capture share (β = 0.2) ≤ 9.94 + 1.5 %, (iv) have no relay stuck idle-looking more than 1 h after cold start (an hour h ≥ 2 from the start of the run in which a relay's true mean utilisation is ≥ 0.9 and the committee's median ρ̂ of it is < 0.3; 0 such relay-hours in all seeds), and (v) under baseline inflation (+150 ms for the first 2 h) keep the attacker's mean middle/exit share over hours 2–8 ≤ 2× its capacity share. If neither passes, the one meeting more conditions (ties: lower joint excess).

FlashFlow (own guards) static σ = 0.67 joint excess: 1.39 % (cached; unchanged under the new queue model).

Conditions (i)–(v): pathmin E = 6 h: ['no', 'no', 'yes', 'yes', 'yes']; pathmin E = 24 h: ['no', 'no', 'yes', 'yes', 'yes']

**Choice: pathmin E = 6 h** — neither passes all five; the one meeting more (3/5; ties by joint excess).

| arm | static σ=0.67 joint (%) | p90 RTT (s) | RTT > 25 s (%) | static old (%) | stuck idle-looking relay-hours (h ≥ 2), per seed | relays overloaded in hour 1, per seed | drop 30–60 joint / old (%) | recovery old (min) [seeds] | extreme capture β=0.2 (%) | baseline inflation: attacker share h2–8 / capacity (%) | favour probes a=0.8: middle / exit share (%) | favour probes a=0.8: joint excess (%) | favour probes a=0.95: middle / exit share (%) | favour probes a=0.95: joint excess (%) |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| pathmin E = 6 h | 3.28 ± 1.14 | 0.307 ± 0.016 | 0.00 ± 0.00 | 3.24 ± 0.97 | [0, 0, 0] | [49, 41, 51] | 24.97 ± 4.30 / 14.06 ± 3.70 | – [0/3] | 10.61 ± 1.59 | 3.26 ± 0.13 / 5.20 | 5.01 ± 0.83 / 6.20 ± 0.56 | 3.41 ± 1.31 | 39.58 ± 22.05 / 43.06 ± 27.63 | 562.47 ± 269.20 |
| pathmin E = 24 h | 3.36 ± 0.80 | 0.315 ± 0.000 | 0.00 ± 0.00 | 3.32 ± 0.64 | [0, 0, 0] | [49, 41, 51] | 27.28 ± 3.63 / 16.17 ± 2.89 | – [0/3] | 10.70 ± 1.52 | 3.54 ± 0.08 / 5.20 | 5.70 ± 0.70 / 6.34 ± 0.65 | 3.62 ± 1.05 | 40.66 ± 22.91 / 43.55 ± 27.84 | 588.30 ± 269.95 |
| coordinate reading | 2.95 ± 0.56 | 0.297 ± 0.015 | 0.00 ± 0.00 | 2.93 ± 0.49 | [0, 0, 0] | [29, 24, 24] |  |  |  |  |  |  |  |  |
| pathmin E = 24 h, no cap | 370.14 ± 179.89 | 59.471 ± 0.000 | 78.56 ± 2.18 | 207.65 ± 82.30 | [383, 309, 280] | [67, 57, 50] |  |  |  |  |  |  |  |  |



---

## R3 diagnostic (tuning seeds; NOT a design change, not pre-registered)

The spec inverts the excess over the path minimum directly, ρ̂ = w⁻¹(q̂); but w(ρ) includes the low-load floor w(0) ≈ 5.4 ms, so every relay whose excess over its minimum is below 5.4 ms reads ρ̂ = 0 → 0.02. This compares the inversion with the floor added back.

| arm | static σ=0.67 joint / old (%) | drop 30–60 old (%) | recovery old (min) [seeds] |
|---|---|---|---|
| pathmin E = 6 h (spec: w⁻¹(q̂)) | 3.28 ± 1.14 / 3.24 ± 0.97 | 14.06 ± 3.70 | – [0/3] |
| pathmin E = 6 h, w⁻¹(q̂ + w(0)) | 2.91 ± 1.12 / 2.86 ± 0.91 | 16.24 ± 6.64 | – [0/3] |
| pathmin E = 6 h, middle probes time only the member→u leg | 3.10 ± 0.18 / 3.09 ± 0.14 | 1.62 ± 0.01 | 15.00 ± 0.00 [3/3] |



---

## R4: probe-size sensitivity (chosen arm, static σ = 0.67, tuning seeds)

Rule: Report only (chosen arm, static σ = 0.67, tuning seeds): probe size ×1 and ×10.

| arm | probe_size | static σ=0.67 joint (%) | old (%) | probe share of simulated traffic (%) |
|---|---|---|---|---|
| probe size ×1 | 0.003399604743083004 | 3.28 ± 1.14 | 3.24 ± 0.97 | 0.220 ± 0.023 |
| probe size ×10 | 0.03399604743083004 | 7.10 ± 0.63 | 7.08 ± 0.54 | 2.181 ± 0.157 |



---

## R5: guard fairness (drop, 5 report seeds; Ours: measurement phase after the 6-h warm-up; baselines: 4-h runs)

Rule: Report only (drop, 5 report seeds): guards fixed in the measurement phase for every scheme vs every scheme re-drawing all clients' guards hourly from its own guard weights.

| scheme | guards in the measurement phase | 30–60 min after drop, joint / old (%) | recovery joint (min) [seeds] | recovery old (min) [seeds] |
|---|---|---|---|---|
| Ours | fixed | 26.94 ± 3.02 / 16.44 ± 2.92 | – [0/5] | – [0/5] |
| Ours | re-drawn hourly | 26.60 ± 3.25 / 16.58 ± 3.04 | – [0/5] | – [0/5] |
| FlashFlow (24 h, all at once) | fixed | 62.51 ± 1.69 / 47.90 ± 0.85 | – [0/5] | – [0/5] |
| FlashFlow (24 h, all at once) | re-drawn hourly | 62.51 ± 1.69 / 47.90 ± 0.85 | – [0/5] | – [0/5] |
| FlashFlow (hourly, staggered) | fixed | 48.78 ± 2.38 / 35.41 ± 2.48 | – [0/5] | – [0/5] |
| FlashFlow (hourly, staggered) | re-drawn hourly | 48.78 ± 2.38 / 35.41 ± 2.48 | 143.00 ± 0.00 [5/5] | 143.00 ± 0.00 [5/5] |
| PeerFlow | fixed | 94.64 ± 19.25 / 58.83 ± 2.86 | 23.00 ± 0.00 [2/5] | 47.00 ± 66.63 [5/5] |
| PeerFlow | re-drawn hourly | 94.64 ± 19.25 / 58.83 ± 2.86 | 53.00 ± 55.12 [4/5] | 47.00 ± 66.63 [5/5] |



---

## SUPPLEMENTARY: middle probes time only the member→u leg (report seeds; not the pre-registered choice)

Diagnostic R3x (tuning seeds) found that the specified whole-path reading of a middle relay includes the fixed exit's queue; after a capacity drop that exit backlog swamps the middle's signal and the reference never recovers. Timing only the leg to the middle (an extend echo in tor) recovers in 15 min on tuning seeds. This reruns the headline items on report seeds for comparison. Capture and gaming rows report attacker / accomplice shares.

| condition | leg-only: joint / old (%) | spec (whole path): joint / old (%) | RTT > 25 s leg-only / spec (%) | recovery old (min) [seeds]: leg-only / spec |
|---|---|---|---|---|
| static σ=0 | 3.14 ± 0.03 / 3.14 ± 0.03 | 3.32 ± 0.03 / 3.32 ± 0.03 | 0.00 ± 0.00 / 0.00 ± 0.00 |  |
| static σ=0.67 | 3.14 ± 0.04 / 3.13 ± 0.04 | 3.53 ± 0.20 / 3.45 ± 0.16 | 0.00 ± 0.00 / 0.00 ± 0.00 |  |
| switching (aligned) | 8.14 ± 0.76 / 6.29 ± 0.39 | 8.64 ± 0.83 / 6.80 ± 0.56 |  |  |
| drop | 11.28 ± 0.27 / 1.62 ± 0.01 | 27.22 ± 1.53 / 16.58 ± 1.54 |  | 14.80 ± 0.56 [10/10] / – [0/10] |
| capture honest | share 10.04 ± 0.21 | share 9.92 ± 0.21 |  |  |
| capture persistent | share 10.16 ± 0.31 | share 10.01 ± 0.34 |  |  |
| capture extreme β=0.2 | share 10.28 ± 0.29 | share 10.13 ± 0.55 |  |  |
| baseline inflation +150 ms (first 2 h) | middle 2.93 ± 0.15 | middle 3.77 ± 0.37 |  |  |
| favour probes a=0.8 | middle 6.04 ± 0.30 | middle 4.79 ± 0.52 |  |  |
| favour probes a=0.95 | middle 40.55 ± 6.00 | middle 39.85 ± 9.84 |  |  |
| none (fair share) | middle 4.84 ± 0.54 | middle 4.80 ± 0.66 |  |  |

