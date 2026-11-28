# N3: full suite for the chosen version — c-cp B=1000 K=100 θp=0.25 median ref=2min loss=logutil η=1.0

Spec: `ours_c1` + `{'probe_timing': 'lifetime', 'committee_probe': True, 'cp_budget': 1000, 'committee_size': 100, 'ref_theta_guard': 0.25, 'ref_theta_middle': 0.25, 'aggregate_rule': 'median', 'ref_period': 15, 'loss': 'logutil', 'eta': 1.0}`

Why: SUPPLEMENTARY (not the rule-based choice): the N3 version with a median aggregate, after the trimmed mean failed capture on report seeds; the median was checked on tuning seeds only (tab_n3x_median_vs_trimmed.csv)

## Efficiency, every scheme with guards from its own weights (excess %, hours 3–4; switching from 30 min; drop 30–60 min)

| scheme | σ=0 | σ=0.25 | σ=0.5 | σ=0.67 | switch | drop | recovery (min) [seeds] |
|---|---|---|---|---|---|---|---|
| c-cp B=1000 K=100 θp=0.25 median ref=2min loss=logutil η=1.0, own guards | 1.56 ± 0.01 | 1.52 ± 0.02 | 1.50 ± 0.02 | 1.50 ± 0.03 | 2.82 ± 0.18 | 1.32 ± 0.06 | 13.70 ± 0.68 [10/10] |
| FlashFlow, own guards | 1.43 ± 0.02 | 1.43 ± 0.02 | 1.43 ± 0.02 | 1.43 ± 0.02 | 8.55 ± 0.64 | 47.56 ± 0.48 |  |
| PeerFlow, own guards | 1.10 ± 0.01 | 1.18 ± 0.03 | 2.44 ± 0.17 | 4.37 ± 0.30 | 30.16 ± 1.85 | 59.65 ± 1.84 |  |
| Tor (sbws), own guards | 139.74 ± 2.93 | 106.17 ± 3.65 | 94.07 ± 4.07 | 92.73 ± 3.87 | 66.23 ± 3.81 | 67.35 ± 1.91 |  |

## Efficiency with consensus guards (secondary)

| sigma | c-cp B=1000 K=100 θp=0.25 median ref=2min loss=logutil η=1.0, consensus guards | Tor, fixed weights (final campaign) | FlashFlow (final campaign) | PeerFlow (final campaign) | Ours, per-guard (final campaign) | Ours, shared middle (final campaign) |
|---|---|---|---|---|---|---|
| 0 | 1.59 ± 0.01 | 2.87 | 1.81 | 1.66 | 3.44 | 3.40 |
| 0.25 | 1.58 ± 0.01 | 9.02 | 3.03 | 3.08 | 3.48 | 3.48 |
| 0.5 | 1.52 ± 0.01 | 28.57 | 5.82 | 7.65 | 3.47 | 3.47 |
| 0.67 | 1.47 ± 0.03 | 50.32 | 7.61 | 11.48 | 3.62 | 3.43 |

## Circuit RTT vs FlashFlow (both with own guards; paired t-test over seeds 3000–3009)

| sigma | p50 ours (s) | p50 FlashFlow (s) | p50 diff | p90 ours (s) | p90 FlashFlow (s) | p90 diff | overloaded ours (%) | overloaded FlashFlow (%) |
|---|---|---|---|---|---|---|---|---|
| 0 | 0.25 ± 0.00 | 0.25 ± 0.00 | +0 ms, p = nan | 0.38 ± 0.00 | 0.39 ± 0.00 | -8 ms, p = 0.024 (significant) | 0.74 ± 0.39 | 0.11 ± 0.10 |
| 0.67 | 0.28 ± 0.00 | 0.25 ± 0.00 | +22 ms, p = 0.000 (significant) | 10.19 ± 9.35 | 0.39 ± 0.00 | +9801 ms, p = 0.042 (significant) | 8.50 ± 1.79 | 0.11 ± 0.10 |

## Drop and switching (consensus guards)

| 30–60 min after drop (%) | recovery (min) [seeds] | hourly switching (%) |
|---|---|---|
| 1.36 ± 0.06 | 14.00 ± 0.75 [10/10] | 2.78 ± 0.12 |

## 12-hour runs (excess %)

| dishonest | 0–3 h | 3–6 h | 6–9 h | 9–12 h |
|---|---|---|---|---|
| 0.0 | 5.88 ± 0.32 | 5.13 ± 0.37 | 6.64 ± 0.57 | 7.65 ± 0.71 |
| 0.2 | 6.70 ± 0.41 | 5.73 ± 0.39 | 7.13 ± 0.63 | 7.83 ± 0.69 |

## Capture by 20 % dishonest choosers (6 h; accomplices' capacity 9.94 %)

| strategy | share h1–6 (%) | excess (%) | Thm 6.4 violated | lemma-corrected bound violated | LHS / lemma bound |
|---|---|---|---|---|---|
| honest | 9.90 ± 0.33 | 1.49 ± 0.03 |  |  |  |
| persistent | 10.68 ± 0.41 | 1.42 ± 0.05 | 0/10 | 0/10 | 0.17 |
| bait-and-switch | 11.41 ± 0.42 | 2.04 ± 0.13 | 0/10 | 0/10 | 0.13 |
| extreme (unprojected) | 11.39 ± 0.42 | 2.05 ± 0.14 | 0/10 | 0/10 | 0.23 |

## MirageFlow (attacker capacity 4.97 %)

| cluster n | attacker share (%) |
|---|---|
| 1 | 4.97 ± 0.21 |
| 2 | 4.18 ± 0.20 |
| 5 | 3.53 ± 0.18 |
| 10 | 3.21 ± 0.28 |
| 20 | 3.02 ± 0.36 |

## Gaming (5 % of capacity adversarial)

| attack | middle share (%) | exit share (%) | excess (%) | users' queueing at attacker (ms) |
|---|---|---|---|---|
| drop φ=0.05 | 5.08 ± 0.52 | 5.16 ± 0.26 | 1.00 ± 0.04 | 39.20 ± 2.31 |
| drop φ=0.2 | 5.29 ± 0.58 | 5.69 ± 0.32 | -0.46 ± 0.15 | 30.54 ± 0.97 |
| drop φ=0.5 | 0.11 ± 0.09 | 2.43 ± 0.48 | 2.76 ± 0.35 | 15.82 ± 0.82 |
| selective DoS | 6.35 ± 1.00 | 0.00 ± 0.00 | 2.74 ± 0.26 | 38.95 ± 6.07 |
| favour-new f=0.2 | 4.59 ± 0.46 | 4.84 ± 0.26 | 1.49 ± 0.03 | 49.26 ± 7.69 |
| favour-new f=0.5 | 27.40 ± 3.69 | 36.21 ± 3.48 | 736.88 ± 483.68 | 28346.90 ± 374.19 |
| geo spoof +50 ms | 8.01 ± 0.88 | 5.88 ± 0.45 | 1.96 ± 0.05 | 1641.91 ± 125.93 |
| geo spoof +100 ms | 8.67 ± 1.07 | 5.75 ± 0.51 | 2.12 ± 0.07 | 3879.73 ± 368.97 |
| none (fair share) | 4.96 ± 0.50 | 4.98 ± 0.25 | 1.47 ± 0.03 | 44.39 ± 5.16 |

## Guard discovery (σ = 0.67)

| linked circuits | guard guessed (%) | Tor (%) |
|---|---|---|
| 10 | 3.60 ± 0.85 | 3.64 |
| 50 | 3.60 ± 0.85 | 3.64 |
| 200 | 3.60 ± 0.85 | 3.64 |
| 1000 | 3.60 ± 0.85 | 3.64 |

## Overhead

| probe share of simulated traffic (%) | members_mid | members_exit | probes_per_member_mid | probes_per_member_exit | KBps_sent_per_member_mid | KBps_sent_per_member_exit | KBps_received_per_relay_mean | KBps_received_per_relay_max | network_share_pct | vs_all_chooser_pct | total_MBps |
|---|---|---|---|---|---|---|---|---|---|---|---|
| 0.26 ± 0.00 | 97.2 | 97.3 | 949 | 962 | 38.0 | 38.5 | 1.19 | 16.9 | 0.0235 | 0.437 | 18.6 |

## Drift-lemma check

| run | seeds | step_viol_seeds_A | cum_ratio_max_A | step_viol_seeds_rand | cum_ratio_max_rand | maj_fail_frac | hon_seats_min |
|---|---|---|---|---|---|---|---|
| 12 h β=0.0 | 10 | 0 | 0.8383 | 0 | 0.8393 | 0.0 | 1.0 |
| 12 h β=0.2 | 10 | 0 | 0.8331 | 0 | 0.8026 | 0.0 | 0.63 |
| capture honest | 10 | 0 | 0.8237 | 0 | 0.8233 | 0.0 | 1.0 |
| capture persistent | 10 | 0 | 0.8195 | 0 | 0.7682 | 0.0 | 0.62 |
| capture bait-and-switch | 10 | 0 | 0.913 | 0 | 0.8022 | 0.0 | 0.62 |
| capture extreme | 10 | 0 | 0.9073 | 0 | 0.7944 | 0.0 | 0.62 |
