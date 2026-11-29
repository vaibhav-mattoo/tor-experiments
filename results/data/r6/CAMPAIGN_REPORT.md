# Round-6 campaign (Shadow-calibrated queue model; Q1 leg-only adopted; Q3 cap not adopted)

Version: `ours_c1` + `{'probe_timing': 'lifetime', 'committee_probe': True, 'cp_budget': 1000, 'committee_size': 100, 'ref_theta_guard': 0.25, 'ref_theta_middle': 0.25, 'aggregate_rule': 'median', 'ref_period': 15, 'loss': 'logutil', 'eta': 1.0, 'mom_k': 8, 'rho_floor': 0.02, 'probe_size': 0.003399604743083004, 'guard_period': 360, 'guard_warm': 2160, 'guard_rule': 'avg_ref', 'cover_r': 15, 'ref_clip': True, 'share_floor': True, 'reading': 'pathmin', 'pm_E': 6, 'pm_leg_only': True}`

Baseline excess numbers are the cached runs of rounds 4–5 (identical under the new queue model, R1); baselines rerun with the queue model where latency is reported. F1 and F2 (Ours and baseline latency reruns) use Shadow's w(ρ) fit (shadow/results/w_fit.json; Q0 rule) — every other item uses the r5 fit. Theorem 6.4 and the drift lemma are no longer checked (DESIGN.md).


## F1 Efficiency vs σ (10 seeds)

Ours: hours 6–8 after the 6-h guard warm-up; baselines: hours 3–4 of 4 h.

| scheme | guards | condition | excess, joint (%) | p90 RTT, late (s) | RTT > 25 s, late (%) | excess, old metric (%) | Ours − scheme, joint |
|---|---|---|---|---|---|---|---|
| Ours | own (learned) | σ=0 | 5.93 ± 0.13 | 0.304 ± 0.000 | 0.00 ± 0.00 | 5.93 ± 0.13 |  |
| Ours | own (learned) | σ=0.25 | 6.15 ± 0.16 | 0.304 ± 0.000 | 0.00 ± 0.00 | 6.14 ± 0.16 |  |
| Ours | own (learned) | σ=0.67 | 8.08 ± 0.40 | 0.324 ± 0.005 | 0.00 ± 0.00 | 7.96 ± 0.34 |  |
| FlashFlow (24 h, all at once) | own | σ=0 | 1.43 ± 0.02 | 0.293 ± 0.000 | 0.12 ± 0.11 | 1.43 ± 0.02 | +4.50 pp, p = 0.000 |
| FlashFlow (24 h, all at once) | own | σ=0.25 | 1.43 ± 0.02 | – | – | 1.43 ± 0.02 | +4.72 pp, p = 0.000 |
| FlashFlow (24 h, all at once) | own | σ=0.67 | 1.43 ± 0.02 | 0.293 ± 0.000 | 0.12 ± 0.11 | 1.43 ± 0.02 | +6.65 pp, p = 0.000 |
| FlashFlow (hourly, staggered) | own | σ=0 | 1.40 ± 0.02 | – | – | 1.40 ± 0.02 | +4.53 pp, p = 0.000 |
| FlashFlow (hourly, staggered) | own | σ=0.25 | 1.40 ± 0.02 | – | – | 1.40 ± 0.02 | +4.75 pp, p = 0.000 |
| FlashFlow (hourly, staggered) | own | σ=0.67 | 1.40 ± 0.02 | 0.294 ± 0.002 | 0.07 ± 0.07 | 1.40 ± 0.02 | +6.69 pp, p = 0.000 |
| PeerFlow | own | σ=0 | 1.10 ± 0.01 | – | – | 1.10 ± 0.01 | +4.83 pp, p = 0.000 |
| PeerFlow | own | σ=0.25 | 1.18 ± 0.03 | – | – | 1.18 ± 0.03 | +4.97 pp, p = 0.000 |
| PeerFlow | own | σ=0.67 | 4.37 ± 0.30 | 0.303 ± 0.002 | 0.19 ± 0.14 | 4.37 ± 0.30 | +3.72 pp, p = 0.000 |
| Tor (sbws, 5-day averaging) | own | σ=0 | 7.16 ± 0.17 | – | – | 7.15 ± 0.17 | -1.23 pp, p = 0.000 |
| Tor (sbws, 5-day averaging) | own | σ=0.25 | 18.12 ± 1.98 | – | – | 16.93 ± 1.52 | -11.97 pp, p = 0.000 |
| Tor (sbws, 5-day averaging) | own | σ=0.67 | 33.19 ± 2.68 | 59.471 ± 0.000 | 64.43 ± 2.35 | 29.95 ± 1.90 | -25.10 pp, p = 0.000 |
| Tor (fixed weights) | consensus | σ=0 | 2.88 ± 0.11 | – | – | 2.87 ± 0.11 | +3.05 pp, p = 0.000 |
| Tor (fixed weights) | consensus | σ=0.25 | 9.18 ± 0.49 | – | – | 9.02 ± 0.46 | -3.03 pp, p = 0.000 |
| Tor (fixed weights) | consensus | σ=0.67 | 58.38 ± 5.37 | 60.330 ± 1.079 | 80.99 ± 1.75 | 50.32 ± 4.30 | -50.30 pp, p = 0.000 |


## F2 Aligned switching and capacity drop (10 seeds; guards fixed in the measurement phase for every scheme)

Recovery: minutes until the 1-min excess stays within 1.5× its mean over the 30 min before the drop.

| scheme | guards | condition | excess, joint (%) | p90 RTT, late (s) | RTT > 25 s, late (%) | excess, old metric (%) | recovery joint / old (min) [seeds] | Ours − scheme, joint |
|---|---|---|---|---|---|---|---|---|
| Ours | own (learned) | switch | 14.40 ± 0.85 | 12.137 ± 10.710 | 8.65 ± 1.70 | 11.99 ± 0.72 |  |  |
| Ours | own (learned) | drop | 13.41 ± 0.31 | 30.481 ± 0.000 | 25.98 ± 0.99 | 2.66 ± 0.10 | 59.00 ± 76.24 [2/10] / 9.60 ± 0.60 [10/10] |  |
| FlashFlow (24 h, all at once) | own | switch | 23.80 ± 1.75 | 30.481 ± 0.000 | 31.82 ± 1.91 | 21.61 ± 1.74 |  | -9.41 pp, p = 0.000 |
| FlashFlow (24 h, all at once) | own | drop | 62.10 ± 0.89 | 59.471 ± 0.000 | 57.69 ± 0.31 | 47.56 ± 0.48 | – [0/10] / – [0/10] | -48.69 pp, p = 0.000 |
| FlashFlow (hourly, staggered) | own | switch | 20.68 ± 1.43 | 30.481 ± 0.000 | 26.58 ± 1.40 | 18.54 ± 1.33 |  | -6.28 pp, p = 0.000 |
| FlashFlow (hourly, staggered) | own | drop | 48.86 ± 1.36 | 30.481 ± 0.000 | 34.15 ± 0.32 | 35.51 ± 1.39 | – [0/10] / – [0/10] | -35.45 pp, p = 0.000 |
| PeerFlow | own | switch | 67.25 ± 5.60 | 59.471 ± 0.000 | 69.63 ± 1.39 | 49.97 ± 2.47 |  | -52.86 pp, p = 0.000 |
| PeerFlow | own | drop | 91.26 ± 8.92 | 59.471 ± 0.000 | 75.85 ± 1.68 | 58.57 ± 1.66 | 46.25 ± 73.99 [4/10] / 35.00 ± 27.15 [10/10] | -77.85 pp, p = 0.000 |
| Tor (sbws, 5-day averaging) | own | switch | 82.51 ± 7.33 | 59.471 ± 0.000 | 78.17 ± 1.17 | 63.49 ± 4.38 |  | -68.12 pp, p = 0.000 |
| Tor (sbws, 5-day averaging) | own | drop | 62.48 ± 7.56 | 86.967 ± 7.049 | 84.71 ± 1.23 | 34.75 ± 2.67 | 53.00 ± 36.48 [10/10] / 23.00 ± 0.00 [10/10] | -49.07 pp, p = 0.000 |
| Tor (fixed weights) | consensus | switch | 88.74 ± 10.18 | 59.897 ± 0.642 | 80.08 ± 1.84 | 68.03 ± 5.05 |  | -74.34 pp, p = 0.000 |
| Tor (fixed weights) | consensus | drop | 76.70 ± 6.82 | 90.707 ± 0.000 | 91.44 ± 0.46 | 46.11 ± 4.48 | 23.00 ± 0.00 [7/10] / 23.00 ± 0.00 [10/10] | -63.29 pp, p = 0.000 |


## F4 Capture by dishonest choosers (6 h after the warm-up; 10 seeds)

| strategy | seeds | accomplices' share (%) | excess, joint (%) | excess, old (%) | accomplices' capacity (%) |
|---|---|---|---|---|---|
| persistent | 10 | 10.16 ± 0.31 | 2.79 ± 0.06 | 2.76 ± 0.05 | 9.94 |
| extreme β=0.2 (unprojected) | 10 | 10.28 ± 0.29 | 3.29 ± 0.09 | 3.25 ± 0.07 | 9.94 |
| extreme β=0.3 (unprojected) | 10 | 10.76 ± 0.38 | 3.74 ± 0.23 | 3.69 ± 0.21 | 9.94 |


## F5 RTT tail vs FlashFlow (24 h; paired, 10 seeds)

| σ | p50 Ours / FlashFlow (s) | p50 diff | p90 Ours / FlashFlow (s) | p90 diff | RTT > 25 s Ours / FlashFlow (%) | diff |
|---|---|---|---|---|---|---|
| 0 | 0.192 ± 0.000 / 0.186 ± 0.000 | +6.6 ms, p = 0.000 | 0.304 ± 0.000 / 0.293 ± 0.000 | +10.5 ms, p = 0.000 | 0.00 ± 0.00 / 0.12 ± 0.11 | -0.12 pp, p = 0.038 |
| 0.67 | 0.197 ± 0.002 / 0.186 ± 0.000 | +11.5 ms, p = 0.000 | 0.324 ± 0.005 / 0.293 ± 0.000 | +30.4 ms, p = 0.000 | 0.00 ± 0.00 / 0.12 ± 0.11 | -0.12 pp, p = 0.040 |


## F7 Gaming (5 seeds; attacker holds 5 % of capacity)

Favour probes: false-alarm rate 0.1.

| attack | window | middle share (%) | exit share (%) | excess, joint (%) | attacker capacity (%) |
|---|---|---|---|---|---|
| drop φ=0.2 | hours 6–8 | 1.57 ± 0.34 | 0.76 ± 0.18 | 5.20 ± 0.52 | 4.92 |
| drop φ=0.5 | hours 6–8 | 0.00 ± 0.00 | 0.00 ± 0.00 | 7.58 ± 0.22 | 4.92 |
| selective DoS | hours 6–8 | 5.70 ± 0.82 | 0.00 ± 0.00 | 4.24 ± 0.32 | 4.92 |
| favour-new f=0.5 | hours 6–8 | 0.46 ± 0.15 | 1.76 ± 0.14 | 5.74 ± 0.18 | 4.92 |
| favour-new f=0.8 | hours 6–8 | 2.75 ± 0.65 | 2.12 ± 0.31 | 4.93 ± 0.75 | 4.92 |
| geo spoof +50 ms | hours 6–8 | 5.08 ± 0.42 | 5.08 ± 0.23 | 3.17 ± 0.10 | 4.92 |
| baseline inflation +150 ms (first 2 h) | hours 2–8 | 2.93 ± 0.15 | 2.76 ± 0.16 | 4.68 ± 0.14 | 4.92 |
| favour probes a=0.8 | hours 6–8 | 6.04 ± 0.30 | 5.03 ± 0.76 | 4.13 ± 0.63 | 4.92 |
| favour probes a=0.95 | hours 6–8 | 40.55 ± 6.00 | 44.39 ± 5.32 | 469.84 ± 84.17 | 4.92 |
| favour probes a=0.99 | hours 6–8 | 59.71 ± 6.05 | 51.52 ± 7.32 | 851.48 ± 228.97 | 4.92 |
| none (fair share) | hours 6–8 | 4.84 ± 0.54 | 4.97 ± 0.28 | 3.12 ± 0.08 | 4.92 |


## F8 MirageFlow, cluster n = 20 (5 seeds; attacker capacity ≈ 4.9 %)

| scheme | attacker share, n = 20 (%) | middle / exit (%) |
|---|---|---|
| Ours | 4.68 ± 0.27 | 4.48 ± 0.56 / 4.88 ± 0.25 |
| Ours, MirageFlow + favour probes a = 0.95 | 44.57 ± 1.95 | 40.13 ± 6.46 / 49.01 ± 3.76 |
| FlashFlow (24 h), own guards | 50.52 ± 1.56 | 50.21 ± 2.32 / 50.83 ± 2.00 |
| Tor (sbws, 5-day), own guards | 46.16 ± 7.20 | 44.50 ± 6.66 / 47.81 ± 8.50 |


## F9 Ablation (3 seeds, σ = 0.67)

'− coverage' also disables the share floor (it is defined on the readers).

| arm | static σ=0.67 joint / old (%) | RTT > 25 s static (%) | drop joint / old (%) | recovery old (min) [seeds] |
|---|---|---|---|---|
| final | 3.16 ± 0.09 / 3.14 ± 0.09 | 0.00 ± 0.00 | 11.02 ± 0.49 / 1.62 ± 0.03 | 14.67 ± 1.43 [3/3] |
| − band (no step limit) | 62.78 ± 3.94 / 62.43 ± 4.06 | 71.03 ± 4.11 | 65.31 ± 1.54 / 49.74 ± 1.64 | 1.00 ± 0.00 [3/3] |
| − median-of-means (k = 1) | 2.98 ± 0.22 / 2.88 ± 0.20 | 0.00 ± 0.00 | 11.06 ± 0.85 / 1.65 ± 0.04 | 20.67 ± 1.43 [3/3] |
| − per-path baseline (coordinates) | 3.00 ± 0.23 / 2.94 ± 0.23 | 0.00 ± 0.01 | 11.49 ± 0.83 / 1.85 ± 0.13 | 18.00 ± 0.00 [3/3] |
| − coverage | 4.95 ± 0.96 / 4.82 ± 0.91 | 0.00 ± 0.00 | 12.77 ± 2.57 / 2.72 ± 1.13 | 13.00 ± 0.00 [3/3] |
| − committee-only probing (all relays probe) | 4.91 ± 0.11 / 4.87 ± 0.11 | 0.00 ± 0.00 | 12.23 ± 0.45 / 2.89 ± 0.13 | 13.00 ± 0.00 [3/3] |
| − log-utilisation (delay loss, η = 10) | 2.65 ± 0.11 / 2.56 ± 0.12 | 0.00 ± 0.00 | 12.52 ± 1.29 / 2.52 ± 0.02 | 23.67 ± 5.74 [3/3] |


## Theory: cap bound and per-update movement bound (every Ours run of the campaign)

Cap bound: π̄(u) ≤ e^θcap × u's measured position share after each update. Movement bound: the validity rule keeps each update within e^±θp of the previous reference; anything applied after it (the cap's renormalisation) can move a relay further.

| item | runs | cap bound: violating updates / updates | max π̄/cap | movement bound |log(π̄'/π̄)| ≤ θp=0.25: updates over / updates | runs with any movement violation | max |log(π̄'/π̄)| |
|---|---|---|---|---|---|---|
| F1 | 30 | – (no cap) | – | 0/11520 | 0/30 | 0.250 |
| F2 | 20 | – (no cap) | – | 0/7680 | 0/20 | 0.250 |
| F4 | 30 | – (no cap) | – | 0/17280 | 0/30 | 0.250 |
| F7 | 55 | – (no cap) | – | 0/21120 | 0/55 | 0.250 |
| F8 | 10 | – (no cap) | – | 0/3840 | 0/10 | 0.250 |


## A1 Interval regret vs the regret-of-the-reference lemma bound (comparator: best relay with ≥ 0.01 % of capacity)

| run | position | interval | intervals | regret per update | bound: KL + step + bias | KL / step / bias terms | intervals with regret > bound |
|---|---|---|---|---|---|---|---|
| static σ=0.67 | middle | 1 h | 10 | 2.644 | 8.662 | 6.011 / 0.0227 / 2.628 | 0 |
| static σ=0.67 | exit | 1 h | 10 | 2.868 | 3.226 | 0.347 / 0.0247 / 2.854 | 0 |
| static σ=0 | middle | 1 h | 10 | 2.596 | 5.772 | 3.173 / 0.0228 / 2.577 | 0 |
| static σ=0 | exit | 1 h | 10 | 2.747 | 3.104 | 0.353 / 0.0235 / 2.728 | 0 |
| drop | middle | 1 h | 10 | 2.796 | 3.140 | 0.359 / 0.0235 / 2.757 | 0 |
| drop | exit | 1 h | 10 | 2.199 | 2.551 | 0.343 / 0.0199 / 2.188 | 0 |
| extreme capture β=0.2 | middle | 1 h | 50 | 2.580 | 2.912 | 0.333 / 0.0201 / 2.558 | 0 |
| extreme capture β=0.2 | middle | 3 h | 10 | 2.540 | 2.651 | 0.108 / 0.0204 / 2.523 | 0 |
| extreme capture β=0.2 | exit | 1 h | 50 | 1.493 | 1.903 | 0.319 / 0.0275 / 1.557 | 0 |
| extreme capture β=0.2 | exit | 3 h | 10 | 1.376 | 1.587 | 0.105 / 0.0275 / 1.455 | 0 |


## A1 Equilibrium gap and utilisation spread

| run | equilibrium gap after warm-up (% of |Ψ*|) | utilisation spread (CV) |
|---|---|---|
| static σ=0.67 | 3.057 | 0.372 |
| static σ=0 | 2.295 | 0.399 |
| drop | 2.650 | 0.452 |
| extreme capture β=0.2 | 0.899 | 0.234 |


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
| 0 | joint | 3.96 | 5.92 | 1.10 | 4 |
| 0 | old | 3.95 | 5.92 | 1.10 | 4 |
| 0.67 | joint | 53.95 | 8.09 | 1.28 | 38 |
| 0.67 | old | 46.11 | 7.96 | 1.28 | 38 |



# Q1: leg-only confirmation (fresh report seeds 3010–3019)

Rule (pre-registered): Report seeds 3010–3019, static σ = 0.67 and drop, leg-only (pm_leg_only) vs the spec version (whole path). Adopt leg-only if it recovers (old metric; 1-min excess within 1.5× its mean over the 30 min before the drop, staying there) in ≥ 9/10 seeds AND its static joint excess (hours 6–8) ≤ the spec version's + 0.2 pp. Otherwise keep the spec version.

| version | static σ=0.67 joint (%) | p90 RTT (s) | RTT > 25 s (%) | static old (%) | drop 30–60 min joint / old (%) | recovery joint (min) [seeds] | recovery old (min) [seeds] |
|---|---|---|---|---|---|---|---|
| leg-only | 3.12 ± 0.04 | 0.304 ± 0.000 | 0.00 ± 0.00 | 3.11 ± 0.04 | 11.41 ± 0.45 / 1.62 ± 0.01 | – [0/10] | 14.50 ± 0.77 [10/10] |
| spec (whole path) | 3.37 ± 0.22 | 0.308 ± 0.004 | 0.00 ± 0.00 | 3.32 ± 0.18 | 25.13 ± 1.58 / 14.53 ± 1.61 | – [0/10] | – [0/10] |


Leg-only recovers in 10/10 seeds; static joint 3.12 % vs spec 3.37 % (+0.2 pp = 3.57 %). **Decision: adopt leg-only.**



# Q2: favour-probes threshold (Q1 version, report seeds 3000–3004; hours 6–8)

Rule: Report only (Q1 version, report seeds 3000–3004): favour probes, catch rate a ∈ {0.8, 0.85, 0.9, 0.95, 0.99} × false-alarm rate {0.01, 0.1}, plus the passive attacker (fair share) on the same seeds. Attacker middle/exit share and joint excess over hours 6–8. a* (per false-alarm rate) = the smallest a in the grid at which the attacker's mean middle share OR mean exit share exceeds 2× its share in the same position under the passive attacker.

| false-alarm rate | catch rate a | middle share (%) | exit share (%) | excess, joint (%) | > 2× fair share |
|---|---|---|---|---|---|
| 0.01 | 0.8 | 6.09 ± 0.24 | 5.04 ± 0.74 | 4.31 ± 0.84 | no |
| 0.01 | 0.85 | 7.17 ± 0.35 | 14.65 ± 4.49 | 38.63 ± 20.08 | yes |
| 0.01 | 0.9 | 13.51 ± 6.44 | 42.54 ± 8.52 | 276.84 ± 114.22 | yes |
| 0.01 | 0.95 | 40.24 ± 4.58 | 44.64 ± 4.81 | 470.48 ± 86.08 | yes |
| 0.01 | 0.99 | 60.11 ± 6.42 | 51.59 ± 6.83 | 870.53 ± 250.69 | yes |
| 0.1 | 0.8 | 6.04 ± 0.30 | 5.03 ± 0.76 | 4.13 ± 0.63 | no |
| 0.1 | 0.85 | 7.02 ± 0.78 | 14.55 ± 3.85 | 37.41 ± 23.56 | yes |
| 0.1 | 0.9 | 12.27 ± 6.58 | 43.36 ± 8.78 | 253.07 ± 33.27 | yes |
| 0.1 | 0.95 | 40.55 ± 6.00 | 44.39 ± 5.32 | 469.84 ± 84.17 | yes |
| 0.1 | 0.99 | 59.71 ± 6.05 | 51.52 ± 7.32 | 851.48 ± 228.97 | yes |
| – | passive (fair share) | 4.84 ± 0.54 | 4.97 ± 0.28 | 3.12 ± 0.08 |  |


false-alarm 0.01: a* = 0.85; false-alarm 0.1: a* = 0.85 (fair share: middle 4.84 %, exit 4.97 %).



# Q3: speed-test capacity cap (tuning seeds 1000–1002; 12 h on 1000–1004)

Rule (pre-registered): Speed-test cap (cap_mode='speedtest'): every relay is speed-tested once per 24 h at a staggered offset (all once at start), measured = true capacity × LN(0, 0.056) (× cluster n for MirageFlow clusters; no other lever); position weights as for FlashFlow's own weights; cap π̄(u) ≤ e^θcap × measured position share, applied after the validity rule and share floor, then renormalised (capped water-fill). Variants: θcap = 0.25; θcap = 0.7; θcap = 0.25 with measured capacity as the initial reference. Tuning seeds 1000–1002 (12 h: 1000–1004). Adopt the variant with the lowest static σ = 0.67 joint excess among those with (i) favour probes a = 0.99 (false alarm 0.1): attacker middle and exit share each ≤ 2× the share in the same position under the passive attacker (same variant, same seeds); (ii) static σ = 0.67 joint ≤ the Q1 version (no cap, same seeds) + 0.3 pp; (iii) recovery (old metric) in all seeds; (iv) aligned switching joint excess ≤ the Q1 version + 1 pp. If none passes: report, do not adopt.

| arm | static σ=0 joint (%) | static σ=0.67 joint (%) | RTT > 25 s σ=0.67 (%) | switching joint (%) | drop 30–60 old (%) | recovery old (min) [seeds] | 12 h joint, first switch to end (%) [5 seeds] | extreme capture β=0.2 share (%) | favour probes a=0.95: mid / exit (%) | favour probes a=0.99: mid / exit (%) | MirageFlow n=20 share (%) | MirageFlow + favour probes a=0.95: mid / exit (%) | passive (fair share): mid / exit (%) | cap-bound violating updates |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| no cap (Q1 version) | 3.12 ± 0.08 | 3.10 ± 0.18 | 0.00 ± 0.00 | 10.11 ± 2.55 | 1.62 ± 0.01 | 15.00 ± 0.00 [3/3] | 15.20 ± 1.27 | 10.47 ± 0.46 | 43.42 ± 18.79 / 43.54 ± 19.69 | 60.23 ± 14.87 / 52.82 ± 12.65 | 4.76 ± 0.24 | 40.19 ± 15.09 / 53.20 ± 9.76 | 5.28 / 4.97 |  |
| cap θ=0.25 | 3.02 ± 0.11 | 3.00 ± 0.11 | 0.00 ± 0.00 | 15.03 ± 3.32 | 3.64 ± 0.35 | 28.33 ± 3.79 [3/3] | 27.99 ± 2.77 | 10.70 ± 1.10 | 6.94 ± 1.51 / 6.41 ± 0.31 | 6.93 ± 1.52 / 6.41 ± 0.30 | 38.71 ± 3.51 | 48.12 ± 3.63 / 49.03 ± 2.06 | 5.34 / 5.00 | 0/2304 |
| cap θ=0.7 | 3.13 ± 0.07 | 3.08 ± 0.04 | 0.00 ± 0.00 | 11.67 ± 2.58 | 1.63 ± 0.01 | 15.00 ± 0.00 [3/3] | 17.98 ± 1.17 | 10.69 ± 1.09 | 10.87 ± 2.38 / 10.05 ± 0.51 | 10.87 ± 2.37 / 10.06 ± 0.50 | 6.29 ± 4.41 | 42.23 ± 5.61 / 48.73 ± 1.70 | 5.37 / 4.96 | 0/2304 |
| cap θ=0.25, initial reference = measured capacity | 3.04 ± 0.11 | 3.24 ± 0.05 | 0.00 ± 0.00 | 15.15 ± 3.33 | 3.60 ± 0.32 | 23.00 ± 0.00 [3/3] | 28.03 ± 2.60 | 10.67 ± 1.16 | 6.93 ± 1.52 / 6.41 ± 0.30 | 6.93 ± 1.53 / 6.41 ± 0.30 | 38.70 ± 3.51 | 48.91 ± 3.98 / 46.98 ± 2.41 | 5.40 / 4.98 | 0/2304 |


Conditions (i) favour probes a=0.99 ≤ 2× fair share, (ii) static ≤ no cap + 0.3 pp, (iii) recovery in all seeds, (iv) switching ≤ no cap + 1 pp:

- cap θ=0.25: ['yes', 'yes', 'yes', 'no']
- cap θ=0.7: ['no', 'yes', 'yes', 'no']
- cap θ=0.25, initial reference = measured capacity: ['yes', 'yes', 'yes', 'no']


**Decision: none passes; the cap is not adopted.**


## Speed-test traffic on the real network (analytic)

| quantity | value |
|---|---|
| relays tested per day | 9357 |
| test length per relay (s), once per 24 h | 30 |
| speed-test bytes per day, whole network (TB) | 4.74 |
| share of relay-carried bytes per day (50 % utilisation) (%) | 0.069 |
| mean concurrent tests (relays under test at any time) | 3.25 |
| largest relay: test rate (MB/s) for 30 s | 140.1 |



# Q0: w(ρ) source (final version, tuning seeds 1000–1002)

Rule (pre-registered): (Added 2026-11-29, before Q0 ran; shadow/results/w_fit.json arrived after Q1–Q3.) Q0 runs after Q4 on the FINAL version (Q1 + Q3 decisions), tuning seeds 1000–1002: static σ = 0.67 (hours 6–8) and drop (30–60 min after), r5 fit vs Shadow's fit (w_rho = util, w_s = q_s). If the mean static excess or the mean drop excess moves by more than 0.2 pp on either metric (joint or old), F1 and F2 of the final version are rerun with Shadow's fit on report seeds (Ours, and the baselines' latency reruns, since baseline excess does not depend on w) and those numbers replace Q4's F1/F2; otherwise Q4's numbers stand and the difference is noted.

Version: `{'probe_timing': 'lifetime', 'committee_probe': True, 'cp_budget': 1000, 'committee_size': 100, 'ref_theta_guard': 0.25, 'ref_theta_middle': 0.25, 'aggregate_rule': 'median', 'ref_period': 15, 'loss': 'logutil', 'eta': 1.0, 'mom_k': 8, 'rho_floor': 0.02, 'probe_size': 0.003399604743083004, 'guard_period': 360, 'guard_warm': 2160, 'guard_rule': 'avg_ref', 'cover_r': 15, 'ref_clip': True, 'share_floor': True, 'reading': 'pathmin', 'pm_E': 6, 'pm_leg_only': True}`

| w(ρ) | drop 30–60 min joint (%) | static σ=0.67 joint / old (%) | p90 RTT (s) | RTT > 25 s (%) | drop 30–60 min old (%) | recovery old (min) [seeds] |
|---|---|---|---|---|---|---|
| r5 fit | 11.38 ± 2.03 | 3.10 ± 0.18 / 3.09 ± 0.14 | 0.304 ± 0.000 | 0.00 ± 0.00 | 1.62 ± 0.01 | 15.00 ± 0.00 [3/3] |
| Shadow fit | 13.19 ± 3.39 | 7.47 ± 0.96 / 7.41 ± 0.74 | 0.318 ± 0.016 | 0.00 ± 0.00 | 2.52 ± 0.07 | 10.00 ± 0.00 [3/3] |


Change, Shadow fit − r5 fit (pp): static joint +4.37, static old +4.32, drop joint +1.81, drop old +0.91

**Decision: rerun F1 and F2 with Shadow’s fit (a change exceeds 0.2 pp).**

