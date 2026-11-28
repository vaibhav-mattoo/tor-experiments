# D6: full suite for the final version

Spec: `ours_c1` + `{'probe_timing': 'lifetime', 'committee_probe': True, 'cp_budget': 1000, 'committee_size': 100, 'ref_theta_guard': 0.25, 'ref_theta_middle': 0.25, 'aggregate_rule': 'median', 'ref_period': 15, 'loss': 'logutil', 'eta': 1.0, 'mom_k': 8, 'rho_floor': 0.02, 'probe_size': 0.003399604743083004}`

= c-cp median + D2 (k=8, ρ̂ floor=0.02, real probe share (user decision)) + D3 (B_c = 1000 × n/654).

**Headline guard emulation: (iii) last 4 h of a 12-h warm-up.** The other emulation, (i) whole 4-h warm-up average, is reported next to it. Probes at the real network's share (probe_size × 0.093) unless marked 'unscaled'.

**Efficiency metric:** excess against the JOINT optimum (guard, middle and exit loads all optimised) first; the tail metrics (p90 RTT, circuits with RTT > 25 s, overloaded relays = ρ > 1 in ≥ 25 % of the late window's rounds) next; the current metric (optimum given each scheme's guard load) last. Late window: hours 3–4 (static), from 30 min (switching), from 30 min after the drop (drop).

## Efficiency, every scheme with guards from its own weights (paired tests vs FlashFlow over seeds 3000–3009)

| scheme | condition | excess, joint optimum (%) | p90 RTT, late window (s) | RTT > 25 s, late window (%) | overloaded relays / seed | excess, current metric (%) | joint excess − FlashFlow | p90 − FlashFlow | recovery (min) [seeds] |
|---|---|---|---|---|---|---|---|---|---|
| Final, own guards (iii) — headline | σ=0 | 1.49 ± 0.04 | 0.36 ± 0.00 | 0.44 ± 0.25 | 1.9 ± 1.1 | 1.35 ± 0.01 | +0.06 pp, p = 0.024 | -21 ms, p = 0.000 |  |
| Final, own guards (iii) — headline | σ=0.25 | 2.01 ± 0.12 | 0.42 ± 0.02 | 3.34 ± 1.28 | 5.9 ± 1.9 | 1.32 ± 0.02 | +0.58 pp, p = 0.000 | +29 ms, p = 0.011 |  |
| Final, own guards (iii) — headline | σ=0.5 | 2.89 ± 0.20 | 16.24 ± 11.56 | 9.97 ± 2.75 | 12.6 ± 3.7 | 1.29 ± 0.02 | +1.46 pp, p = 0.000 | +15858 ms, p = 0.013 |  |
| Final, own guards (iii) — headline | σ=0.67 | 3.07 ± 0.17 | 22.38 ± 10.59 | 11.84 ± 2.20 | 14.6 ± 2.4 | 1.28 ± 0.02 | +1.64 pp, p = 0.000 | +21994 ms, p = 0.001 |  |
| Final, own guards (iii) — headline | switch | 5.89 ± 0.51 | 31.57 ± 0.00 | 15.50 ± 2.08 | 25.4 ± 3.1 | 2.19 ± 0.12 | -3.32 pp, p = 0.000 | +4375 ms, p = 0.186 |  |
| Final, own guards (iii) — headline | drop | 25.12 ± 2.87 | 31.57 ± 0.00 | 35.51 ± 2.28 | 88.1 ± 8.3 | 1.19 ± 0.07 | -36.98 pp, p = 0.000 | -30028 ms, p = 0.000 | 23.10 ± 1.24 [10/10] |
| Final, own guards (i) | σ=0 | 1.46 ± 0.03 | 0.36 ± 0.00 | 0.36 ± 0.21 | 1.7 ± 0.8 | 1.36 ± 0.01 | +0.03 pp, p = 0.191 | -21 ms, p = 0.000 |  |
| Final, own guards (i) | σ=0.25 | 1.84 ± 0.08 | 0.39 ± 0.01 | 1.66 ± 0.77 | 3.3 ± 1.6 | 1.33 ± 0.02 | +0.41 pp, p = 0.000 | +6 ms, p = 0.099 |  |
| Final, own guards (i) | σ=0.5 | 2.42 ± 0.16 | 3.64 ± 7.02 | 6.60 ± 2.08 | 9.4 ± 2.2 | 1.29 ± 0.02 | +0.99 pp, p = 0.000 | +3249 ms, p = 0.323 |  |
| Final, own guards (i) | σ=0.67 | 2.50 ± 0.14 | 6.80 ± 9.34 | 6.38 ± 2.50 | 8.7 ± 2.8 | 1.29 ± 0.02 | +1.07 pp, p = 0.000 | +6411 ms, p = 0.155 |  |
| Final, own guards (i) | switch | 5.14 ± 0.48 | 16.53 ± 10.66 | 10.30 ± 2.55 | 20.0 ± 3.3 | 2.26 ± 0.13 | -4.07 pp, p = 0.000 | -10671 ms, p = 0.028 |  |
| Final, own guards (i) | drop | 22.56 ± 2.46 | 31.57 ± 0.00 | 31.64 ± 2.45 | 91.6 ± 9.3 | 1.30 ± 0.08 | -39.54 pp, p = 0.000 | -30028 ms, p = 0.000 | 25.50 ± 1.73 [10/10] |
| Final, own guards (iii), unscaled probes | σ=0.67 | 6.16 ± 0.18 | 16.32 ± 11.51 | 11.31 ± 2.05 | 12.4 ± 2.5 | 4.37 ± 0.05 | +4.73 pp, p = 0.000 | +15929 ms, p = 0.012 |  |
| Final, own guards (iii), unscaled probes | drop | 27.91 ± 2.79 | 31.57 ± 0.00 | 36.60 ± 2.26 | 107.2 ± 7.3 | 3.77 ± 0.15 | -34.19 pp, p = 0.000 | -30028 ms, p = 0.000 | 17.00 ± 0.89 [10/10] |
| PeerFlow, own guards | σ=0 | 1.10 ± 0.01 | 0.38 ± 0.00 | 0.05 ± 0.07 | 6.1 ± 1.1 | 1.10 ± 0.01 | -0.33 pp, p = 0.000 | -11 ms, p = 0.000 |  |
| PeerFlow, own guards | σ=0.25 | 1.18 ± 0.03 | 0.38 ± 0.00 | 0.03 ± 0.06 | 6.6 ± 1.8 | 1.18 ± 0.03 | -0.25 pp, p = 0.000 | -11 ms, p = 0.000 |  |
| PeerFlow, own guards | σ=0.5 | 2.44 ± 0.17 | 0.39 ± 0.00 | 0.05 ± 0.07 | 8.7 ± 1.9 | 2.44 ± 0.17 | +1.01 pp, p = 0.000 | +3 ms, p = 0.168 |  |
| PeerFlow, own guards | σ=0.67 | 4.37 ± 0.30 | 0.42 ± 0.00 | 0.19 ± 0.15 | 11.3 ± 2.3 | 4.37 ± 0.30 | +2.94 pp, p = 0.000 | +34 ms, p = 0.000 |  |
| PeerFlow, own guards | switch | 33.61 ± 2.31 | 61.60 ± 0.00 | 41.26 ± 1.79 | 177.0 ± 10.4 | 30.16 ± 1.85 | +24.39 pp, p = 0.000 | +34403 ms, p = 0.000 |  |
| PeerFlow, own guards | drop | 77.36 ± 3.19 | 61.60 ± 0.00 | 58.07 ± 0.91 | 195.5 ± 7.7 | 59.65 ± 1.84 | +15.26 pp, p = 0.000 | +0 ms, p = 1.000 | 23.00 ± 0.00 [9/10] |
| Tor (sbws), own guards | σ=0 | 186.57 ± 5.39 | 93.95 ± 0.00 | 99.22 ± 0.08 | 70.1 ± 2.5 | 139.74 ± 2.93 | +185.14 pp, p = 0.000 | +93568 ms, p = 0.000 |  |
| Tor (sbws), own guards | σ=0.25 | 133.63 ± 6.60 | 93.95 ± 0.00 | 97.80 ± 0.27 | 79.1 ± 4.2 | 106.17 ± 3.65 | +132.20 pp, p = 0.000 | +93568 ms, p = 0.000 |  |
| Tor (sbws), own guards | σ=0.5 | 114.34 ± 4.97 | 93.95 ± 0.00 | 96.99 ± 0.14 | 84.2 ± 2.7 | 94.07 ± 4.07 | +112.91 pp, p = 0.000 | +93568 ms, p = 0.000 |  |
| Tor (sbws), own guards | σ=0.67 | 112.35 ± 4.65 | 93.95 ± 0.00 | 96.71 ± 0.19 | 83.2 ± 2.8 | 92.73 ± 3.87 | +110.92 pp, p = 0.000 | +93568 ms, p = 0.000 |  |
| Tor (sbws), own guards | switch | 78.08 ± 4.19 | 93.95 ± 0.00 | 86.13 ± 0.86 | 188.3 ± 8.7 | 66.23 ± 3.81 | +68.86 pp, p = 0.000 | +66757 ms, p = 0.000 |  |
| Tor (sbws), own guards | drop | 77.98 ± 2.23 | 93.95 ± 0.00 | 97.34 ± 0.41 | 96.9 ± 5.3 | 67.35 ± 1.91 | +15.89 pp, p = 0.000 | +32354 ms, p = 0.000 | 23.00 ± 0.00 [6/10] |
| FlashFlow, own guards | σ=0 | 1.43 ± 0.02 | 0.39 ± 0.00 | 0.12 ± 0.11 | 11.8 ± 1.8 | 1.43 ± 0.02 |  |  |  |
| FlashFlow, own guards | σ=0.25 | 1.43 ± 0.02 | 0.39 ± 0.00 | 0.12 ± 0.11 | 11.8 ± 1.8 | 1.43 ± 0.02 |  |  |  |
| FlashFlow, own guards | σ=0.5 | 1.43 ± 0.02 | 0.39 ± 0.00 | 0.12 ± 0.11 | 11.8 ± 1.8 | 1.43 ± 0.02 |  |  |  |
| FlashFlow, own guards | σ=0.67 | 1.43 ± 0.02 | 0.39 ± 0.00 | 0.12 ± 0.11 | 11.8 ± 1.8 | 1.43 ± 0.02 |  |  |  |
| FlashFlow, own guards | switch | 9.21 ± 0.66 | 27.20 ± 6.91 | 11.41 ± 1.11 | 69.1 ± 6.2 | 8.55 ± 0.64 |  |  |  |
| FlashFlow, own guards | drop | 62.10 ± 0.89 | 61.60 ± 0.00 | 57.69 ± 0.31 | 173.7 ± 7.0 | 47.56 ± 0.48 |  |  | – [0/10] |


## Final version with consensus guards (secondary)

| sigma | excess, joint optimum (%) | p90 RTT h3–4 (s) | RTT > 25 s h3–4 (%) | overloaded relays / seed | excess, current metric (%) |
|---|---|---|---|---|---|
| 0 | 1.39 ± 0.01 | 0.36 ± 0.00 | 0.05 ± 0.11 | 0.6 ± 0.5 | 1.38 ± 0.01 |
| 0.25 | 1.51 ± 0.04 | 0.37 ± 0.00 | 0.47 ± 0.41 | 1.5 ± 1.0 | 1.37 ± 0.01 |
| 0.5 | 3.28 ± 0.30 | 25.42 ± 9.28 | 12.80 ± 2.22 | 12.7 ± 3.0 | 1.31 ± 0.01 |
| 0.67 | 6.67 ± 1.00 | 31.57 ± 0.00 | 22.13 ± 3.55 | 18.4 ± 3.8 | 1.26 ± 0.03 |


## Drop and switching (consensus guards)

| 30–60 min after drop, joint (%) | 30–60 min after drop, current (%) | recovery (min) [seeds] | hourly switching, joint (%) | hourly switching, current (%) |
|---|---|---|---|---|
| 22.79 ± 5.15 | 1.43 ± 0.09 | 22.20 ± 1.61 [10/10] | 10.05 ± 1.32 | 2.20 ± 0.08 |


## 12-hour runs (excess %)

| dishonest | 0–3 h | 3–6 h | 6–9 h | 9–12 h |
|---|---|---|---|---|
| 0.0 | 4.51 ± 0.20 | 4.11 ± 0.33 | 5.20 ± 0.50 | 5.73 ± 0.48 |
| 0.2 | 5.01 ± 0.28 | 4.72 ± 0.32 | 5.76 ± 0.54 | 6.23 ± 0.52 |


## Capture by dishonest choosers (6 h; β = 0.2 unless stated; accomplices' capacity ≈ 9.94 %)

| strategy | share h1–6 (%) | excess (%) | Thm 6.4 violated | lemma-corrected bound violated |
|---|---|---|---|---|
| honest | 9.91 ± 0.33 | 1.27 ± 0.02 |  |  |
| persistent | 10.60 ± 0.42 | 1.32 ± 0.06 | 0/10 | 0/10 |
| bait-and-switch | 11.11 ± 0.41 | 1.79 ± 0.12 | 0/10 | 0/10 |
| extreme β=0.2 (unprojected) | 11.13 ± 0.41 | 1.84 ± 0.13 | 0/10 | 0/10 |
| extreme β=0.3 (unprojected) | 15.90 ± 8.51 | 37.08 ± 76.20 | 0/10 | 0/10 |


## MirageFlow (attacker capacity 4.97 %)

| cluster n | attacker share (%) |
|---|---|
| 1 | 4.97 ± 0.21 |
| 2 | 4.19 ± 0.19 |
| 5 | 3.53 ± 0.18 |
| 10 | 3.23 ± 0.28 |
| 20 | 3.02 ± 0.36 |


## Gaming (5 % of capacity adversarial)

| attack | middle share (%) | exit share (%) | excess (%) | users' queueing at attacker (ms) |
|---|---|---|---|---|
| drop φ=0.05 | 4.55 ± 0.49 | 4.93 ± 0.27 | 0.89 ± 0.05 | 31.92 ± 0.87 |
| drop φ=0.2 | 0.82 ± 0.09 | 0.69 ± 0.09 | 3.20 ± 0.15 | 14.80 ± 1.05 |
| drop φ=0.5 | 0.00 ± 0.00 | 0.01 ± 0.00 | 4.11 ± 0.15 | 10.33 ± 0.23 |
| selective DoS | 6.34 ± 1.01 | 0.00 ± 0.00 | 2.54 ± 0.26 | 32.65 ± 2.63 |
| favour-new f=0.2 | 4.90 ± 0.50 | 4.95 ± 0.25 | 1.26 ± 0.03 | 38.03 ± 1.46 |
| favour-new f=0.5 | 4.97 ± 0.51 | 4.94 ± 0.26 | 1.26 ± 0.03 | 40.58 ± 2.94 |
| favour-new f=0.8 | 5.74 ± 0.55 | 5.12 ± 0.33 | 1.49 ± 0.11 | 756.31 ± 296.26 |
| geo spoof +50 ms | 7.75 ± 0.84 | 5.91 ± 0.33 | 1.69 ± 0.05 | 1006.75 ± 56.85 |
| geo spoof +100 ms | 8.17 ± 0.93 | 5.86 ± 0.38 | 1.79 ± 0.06 | 1754.06 ± 144.07 |
| none (fair share) | 4.97 ± 0.50 | 4.98 ± 0.25 | 1.26 ± 0.03 | 38.22 ± 1.38 |


## Guard discovery (σ = 0.67, consensus guards)

| linked circuits | guard guessed (%) | Tor (%) |
|---|---|---|
| 10 | 3.60 ± 0.85 | 3.64 |
| 50 | 3.60 ± 0.85 | 3.64 |
| 200 | 3.60 ± 0.85 | 3.64 |
| 1000 | 3.60 ± 0.85 | 3.64 |


## Overhead

| setting | probe share of simulated traffic (%) | members_mid | members_exit | probes_per_member_mid | probes_per_member_exit | KBps_sent_per_member_mid | KBps_sent_per_member_exit | KBps_received_per_relay_mean | KBps_received_per_relay_max | network_share_pct | vs_all_chooser_pct | total_MBps |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 654 relays (simulated) | 0.189 ± 0.003 |  |  |  |  |  |  |  |  |  |  |  |
| real network, B_c = 1000, k = 8 |  | 97.2 | 97.3 | 7592.0 | 7696.0 | 304.0 | 308.0 | 9.52 | 135.2 | 0.188 | 0.437 | 148.8 |
| real network, 9,357 relays, B_c = 14307 (∝ pool), k = 8 |  | 97.2 | 97.3 | 34848.0 | 23048.0 | 1393.6 | 921.6 | 38.56 | 514.4 | 0.7408 | 0.437 | 585.6 |


## Scaling (from D3, seeds 3000–3002, own guards for every scheme)

| relays | scheme | condition | excess, joint optimum (%) | p90 RTT, late (s) | RTT > 25 s, late (%) | overloaded relays / seed | excess, current metric (%) | recovered |
|---|---|---|---|---|---|---|---|---|
| 1500 | Final setting, B_c = 1000 | static σ=0.67 | 3.07 ± 0.50 | 31.57 ± 0.00 | 12.25 ± 3.22 | 32.0 ± 13.1 | 1.23 ± 0.07 |  |
| 1500 | Final setting, B_c = 1000 | 30–60 min after drop | 20.85 ± 4.36 | 31.57 ± 0.00 | 34.04 ± 0.91 | 194.0 ± 141.1 | 1.34 ± 0.33 | 3/3 |
| 1500 | Final setting, B_c = 2294 (∝ pool) | static σ=0.67 | 3.14 ± 0.53 | 31.57 ± 0.00 | 12.67 ± 3.85 | 35.3 ± 13.7 | 1.29 ± 0.06 |  |
| 1500 | Final setting, B_c = 2294 (∝ pool) | 30–60 min after drop | 20.83 ± 4.45 | 31.57 ± 0.00 | 34.29 ± 2.45 | 167.3 ± 78.6 | 1.33 ± 0.24 | 3/3 |
| 1500 | FlashFlow, own guards | static σ=0.67 | 1.42 ± 0.03 | 0.36 ± 0.00 | 0.11 ± 0.18 | 28.0 ± 4.3 | 1.42 ± 0.03 |  |
| 1500 | FlashFlow, own guards | 30–60 min after drop | 62.49 ± 1.32 | 61.60 ± 0.00 | 57.87 ± 0.76 | 400.7 ± 18.6 | 48.08 ± 1.15 | 0/3 |
| 3000 | Final setting, B_c = 1000 | static σ=0.67 | 3.15 ± 0.41 | 31.57 ± 0.00 | 13.36 ± 1.83 | 67.3 ± 20.1 | 1.16 ± 0.03 |  |
| 3000 | Final setting, B_c = 1000 | 30–60 min after drop | 22.83 ± 4.78 | 31.57 ± 0.00 | 35.78 ± 3.61 | 382.0 ± 280.8 | 1.53 ± 0.43 | 3/3 |
| 3000 | Final setting, B_c = 4587 (∝ pool) | static σ=0.67 | 3.29 ± 0.37 | 31.57 ± 0.00 | 13.59 ± 2.28 | 67.7 ± 16.9 | 1.31 ± 0.03 |  |
| 3000 | Final setting, B_c = 4587 (∝ pool) | 30–60 min after drop | 22.41 ± 4.58 | 31.57 ± 0.00 | 35.61 ± 2.15 | 325.7 ± 237.4 | 1.30 ± 0.13 | 3/3 |
| 3000 | FlashFlow, own guards | static σ=0.67 | 1.41 ± 0.06 | 0.38 ± 0.00 | 0.07 ± 0.09 | 47.0 ± 6.6 | 1.41 ± 0.06 |  |
| 3000 | FlashFlow, own guards | 30–60 min after drop | 62.48 ± 0.12 | 61.60 ± 0.00 | 57.92 ± 0.24 | 772.0 ± 49.9 | 47.92 ± 0.06 | 0/3 |


## Drift-lemma check (median aggregate)

| run | seeds | step_viol_seeds_A | cum_ratio_max_A | step_viol_seeds_rand | cum_ratio_max_rand | maj_fail_frac | hon_seats_min |
|---|---|---|---|---|---|---|---|
| 12 h β=0.0 | 10 | 0 | 0.9433 | 0 | 0.943 | 0.0 | 1.0 |
| 12 h β=0.2 | 10 | 0 | 0.9387 | 0 | 0.9375 | 0.0 | 0.63 |
| capture honest | 10 | 0 | 0.9433 | 0 | 0.943 | 0.0 | 1.0 |
| capture persistent | 10 | 0 | 0.9387 | 0 | 0.9375 | 0.0 | 0.62 |
| capture bait-and-switch | 10 | 0 | 0.9387 | 0 | 0.9375 | 0.0 | 0.62 |
| capture extreme β=0.2 | 10 | 0 | 0.9387 | 0 | 0.9375 | 0.0 | 0.62 |
| capture extreme β=0.3 | 10 | 0 | 0.9391 | 0 | 0.9368 | 0.0069 | 0.5 |

