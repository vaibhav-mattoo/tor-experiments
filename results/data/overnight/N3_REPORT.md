# N3: full suite for the chosen version — c-cp B=1000 K=100 θp=0.25 trimmed_mean ref=2min loss=logutil η=1.0

Spec: `ours_c1` + `{'probe_timing': 'lifetime', 'committee_probe': True, 'cp_budget': 1000, 'committee_size': 100, 'ref_theta_guard': 0.25, 'ref_theta_middle': 0.25, 'aggregate_rule': 'trimmed_mean', 'ref_period': 15, 'loss': 'logutil', 'eta': 1.0}`

Why: lowest score (mean of static σ=0.67 and 30-60 min after drop) = 1.30 among versions with capture <= (c)'s 12.89 + 0.5 pp; candidates: c-cp B=1000 K=100 θp=0.25 trimmed_mean ref=2min loss=logutil η=1.0: score 1.30, capture 12.28, favour 4.91, geo 8.19, probe share 0.26; (a): score 5.18, capture 11.30, favour 4.98, geo 7.76, probe share 1.01; (b): score 6.43, capture 11.39, favour 4.92, geo 9.41, probe share 1.01; (c): score 8.26, capture 12.89, favour 4.98, geo 9.02, probe share 1.01

## Efficiency, every scheme with guards from its own weights (excess %, hours 3–4; switching from 30 min; drop 30–60 min)

| scheme | σ=0 | σ=0.25 | σ=0.5 | σ=0.67 | switch | drop | recovery (min) [seeds] |
|---|---|---|---|---|---|---|---|
| c-cp B=1000 K=100 θp=0.25 trimmed_mean ref=2min loss=logutil η=1.0, own guards | 1.48 ± 0.01 | 1.44 ± 0.01 | 1.40 ± 0.01 | 1.40 ± 0.02 | 2.78 ± 0.20 | 1.27 ± 0.06 | 15.30 ± 1.26 [10/10] |
| FlashFlow, own guards | 1.43 ± 0.02 | 1.43 ± 0.02 | 1.43 ± 0.02 | 1.43 ± 0.02 | 8.55 ± 0.64 | 47.56 ± 0.48 |  |
| PeerFlow, own guards | 1.10 ± 0.01 | 1.18 ± 0.03 | 2.44 ± 0.17 | 4.37 ± 0.30 | 30.16 ± 1.85 | 59.65 ± 1.84 |  |
| Tor (sbws), own guards | 139.74 ± 2.93 | 106.17 ± 3.65 | 94.07 ± 4.07 | 92.73 ± 3.87 | 66.23 ± 3.81 | 67.35 ± 1.91 |  |

## Efficiency with consensus guards (secondary)

| sigma | c-cp B=1000 K=100 θp=0.25 trimmed_mean ref=2min loss=logutil η=1.0, consensus guards | Tor, fixed weights (final campaign) | FlashFlow (final campaign) | PeerFlow (final campaign) | Ours, per-guard (final campaign) | Ours, shared middle (final campaign) |
|---|---|---|---|---|---|---|
| 0 | 1.52 ± 0.01 | 2.87 | 1.81 | 1.66 | 3.44 | 3.40 |
| 0.25 | 1.51 ± 0.01 | 9.02 | 3.03 | 3.08 | 3.48 | 3.48 |
| 0.5 | 1.45 ± 0.01 | 28.57 | 5.82 | 7.65 | 3.47 | 3.47 |
| 0.67 | 1.39 ± 0.02 | 50.32 | 7.61 | 11.48 | 3.62 | 3.43 |

## Circuit RTT vs FlashFlow (both with own guards; paired t-test over seeds 3000–3009)

| sigma | p50 ours (s) | p50 FlashFlow (s) | p50 diff | p90 ours (s) | p90 FlashFlow (s) | p90 diff | overloaded ours (%) | overloaded FlashFlow (%) |
|---|---|---|---|---|---|---|---|---|
| 0 | 0.25 ± 0.00 | 0.25 ± 0.00 | +0 ms, p = nan | 0.39 ± 0.00 | 0.39 ± 0.00 | +1 ms, p = 0.591 | 0.92 ± 0.37 | 0.11 ± 0.10 |
| 0.67 | 0.28 ± 0.00 | 0.25 ± 0.00 | +22 ms, p = 0.000 (significant) | 9.03 ± 9.47 | 0.39 ± 0.00 | +8642 ms, p = 0.069 | 8.27 ± 1.88 | 0.11 ± 0.10 |

## Drop and switching (consensus guards)

| 30–60 min after drop (%) | recovery (min) [seeds] | hourly switching (%) |
|---|---|---|
| 1.31 ± 0.06 | 15.00 ± 0.58 [10/10] | 2.75 ± 0.14 |

## 12-hour runs (excess %)

| dishonest | 0–3 h | 3–6 h | 6–9 h | 9–12 h |
|---|---|---|---|---|
| 0.0 | 5.86 ± 0.30 | 4.95 ± 0.41 | 6.32 ± 0.70 | 7.09 ± 0.78 |
| 0.2 | 6.61 ± 0.41 | 5.59 ± 0.43 | 6.93 ± 0.63 | 7.64 ± 0.72 |

## Capture by 20 % dishonest choosers (6 h; accomplices' capacity 9.94 %)

| strategy | share h1–6 (%) | excess (%) | Thm 6.4 violated | lemma-corrected bound violated | LHS / lemma bound |
|---|---|---|---|---|---|
| honest | 9.90 ± 0.34 | 1.41 ± 0.02 |  |  |  |
| persistent | 11.15 ± 0.43 | 1.42 ± 0.04 | 0/10 | 0/10 | 0.19 |
| bait-and-switch | 14.22 ± 2.71 | 7.73 ± 7.53 | 8/10 | 0/10 | 0.26 |
| extreme (unprojected) | 14.09 ± 2.80 | 7.62 ± 7.86 | 10/10 | 0/10 | 0.42 |

## MirageFlow (attacker capacity 4.97 %)

| cluster n | attacker share (%) |
|---|---|
| 1 | 4.97 ± 0.21 |
| 2 | 4.19 ± 0.20 |
| 5 | 3.54 ± 0.18 |
| 10 | 3.24 ± 0.30 |
| 20 | 3.01 ± 0.37 |

## Gaming (5 % of capacity adversarial)

| attack | middle share (%) | exit share (%) | excess (%) | users' queueing at attacker (ms) |
|---|---|---|---|---|
| drop φ=0.05 | 5.08 ± 0.51 | 5.16 ± 0.26 | 0.91 ± 0.03 | 38.38 ± 2.00 |
| drop φ=0.2 | 5.22 ± 0.54 | 5.68 ± 0.31 | -0.56 ± 0.13 | 29.66 ± 0.51 |
| drop φ=0.5 | 1.46 ± 0.41 | 4.43 ± 0.49 | 0.48 ± 0.43 | 16.75 ± 0.44 |
| selective DoS | 6.35 ± 1.01 | 0.00 ± 0.00 | 2.66 ± 0.26 | 36.84 ± 5.61 |
| favour-new f=0.2 | 4.88 ± 0.50 | 4.99 ± 0.27 | 1.40 ± 0.02 | 48.03 ± 4.53 |
| favour-new f=0.5 | 32.91 ± 4.31 | 38.86 ± 2.43 | 328.78 ± 134.60 | 29505.85 ± 260.54 |
| geo spoof +50 ms | 7.92 ± 0.83 | 6.01 ± 0.36 | 1.83 ± 0.05 | 488.44 ± 74.11 |
| geo spoof +100 ms | 8.66 ± 1.01 | 6.00 ± 0.44 | 2.04 ± 0.07 | 1789.61 ± 238.23 |
| none (fair share) | 4.96 ± 0.50 | 4.98 ± 0.25 | 1.39 ± 0.02 | 42.33 ± 2.75 |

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
| 12 h β=0.0 | 10 | 10 | 0.8799 | 10 | 0.8706 | 0.0 | 1.0 |
| 12 h β=0.2 | 10 | 10 | 0.9004 | 0 | 0.7593 | 0.0 | 0.63 |
| capture honest | 10 | 10 | 0.8757 | 7 | 0.8643 | 0.0 | 1.0 |
| capture persistent | 10 | 10 | 0.9004 | 0 | 0.7593 | 0.0 | 0.62 |
| capture bait-and-switch | 10 | 10 | 1.0 | 0 | 0.7688 | 0.0 | 0.62 |
| capture extreme | 10 | 10 | 1.0 | 0 | 0.7712 | 0.0 | 0.62 |

## Caveats found on report seeds (not visible in the tuning-seed choice)

1. **Capture constraint fails on report seeds.** Bait-and-switch and extreme (unprojected) lists give 14.1–14.2 %
   (excess 7.6–7.7 % ± 7.5, a few seeds blow up), vs (c)'s 12.3 % (Stage C): more than (c) + 0.5 pp. On tuning seeds
   the chosen version had 12.28 %. Cause: the 25 %-trimmed mean keeps the middle half of the seat weight, and dishonest
   choosers hold up to 38 % of the seats in some draws (min honest seat fraction 0.62).
2. **Favour-new at f = 0.5 is not closed** (32.9 % middle share, excess 329 %). Members propose one step from the reference
   using a single reading per relay; when half of the readings skip the queue, half of the committee sees an idle relay.
   The Stage-C versions (cumulative Hedge over many windows) were not affected. Tuning only tested f = 0.2 (4.9 %, closed).
3. **The drift lemma does not hold per step for the trimmed mean** (violations in every seed, even with no dishonest
   choosers): the lemma is about the median. The lemma-corrected Theorem 6.4 bound still holds (0/10 in every strategy).
4. RTT at σ = 0.67 with own guards: median +22 ms vs FlashFlow (significant); p90 9.0 ± 9.5 s vs 0.39 s (p = 0.069), with
   8.3 % of circuits through an overloaded relay vs 0.1 % — the same excess cost but a heavier tail.
