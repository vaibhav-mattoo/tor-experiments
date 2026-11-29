# Final campaign (Phase 2)

Final version: `ours_c1` + `{'probe_timing': 'lifetime', 'committee_probe': True, 'cp_budget': 1000, 'committee_size': 100, 'ref_theta_guard': 0.25, 'ref_theta_middle': 0.25, 'aggregate_rule': 'median', 'ref_period': 15, 'loss': 'logutil', 'eta': 1.0, 'mom_k': 8, 'rho_floor': 0.02, 'probe_size': 0.003399604743083004, 'guard_period': 360, 'guard_warm': 2160, 'guard_rule': 'avg_ref', 'cover_r': 15, 'ref_clip': True}`


## F1 Efficiency vs σ (10 seeds)

Ours: measurement hours 6–8 after the 6-h guard warm-up; baselines: hours 3–4 of 4 h. Guards: 'own' = drawn from the scheme's own weights; 'consensus' = Tor's consensus guard weights (the scheme has no weights of its own). Late window = the measurement window. Paired t-tests over seeds.

| scheme | guards | condition | excess, joint (%) | p90 RTT, late (s) | RTT > 25 s, late (%) | overloaded relays / seed | excess, old metric (%) | Ours − scheme, joint |
|---|---|---|---|---|---|---|---|---|
| Ours | own (learned) | σ=0 | 1.39 ± 0.01 | 0.36 ± 0.00 | 0.00 ± 0.00 | 0.0 ± 0.0 | 1.39 ± 0.01 |  |
| Ours | own (learned) | σ=0.25 | 1.41 ± 0.01 | 0.36 ± 0.00 | 0.00 ± 0.00 | 0.0 ± 0.0 | 1.41 ± 0.01 |  |
| Ours | own (learned) | σ=0.5 | 1.42 ± 0.01 | 0.36 ± 0.00 | 0.00 ± 0.00 | 0.0 ± 0.0 | 1.41 ± 0.01 |  |
| Ours | own (learned) | σ=0.67 | 1.42 ± 0.01 | 0.36 ± 0.00 | 0.00 ± 0.00 | 0.0 ± 0.0 | 1.41 ± 0.01 |  |
| FlashFlow | own | σ=0 | 1.43 ± 0.02 | 0.39 ± 0.00 | 0.12 ± 0.11 | 11.8 ± 1.8 | 1.43 ± 0.02 | -0.04 pp, p = 0.015 |
| FlashFlow | own | σ=0.25 | 1.43 ± 0.02 | 0.39 ± 0.00 | 0.12 ± 0.11 | 11.8 ± 1.8 | 1.43 ± 0.02 | -0.02 pp, p = 0.112 |
| FlashFlow | own | σ=0.5 | 1.43 ± 0.02 | 0.39 ± 0.00 | 0.12 ± 0.11 | 11.8 ± 1.8 | 1.43 ± 0.02 | -0.01 pp, p = 0.186 |
| FlashFlow | own | σ=0.67 | 1.43 ± 0.02 | 0.39 ± 0.00 | 0.12 ± 0.11 | 11.8 ± 1.8 | 1.43 ± 0.02 | -0.01 pp, p = 0.241 |
| PeerFlow | own | σ=0 | 1.10 ± 0.01 | 0.38 ± 0.00 | 0.05 ± 0.07 | 6.1 ± 1.1 | 1.10 ± 0.01 | +0.29 pp, p = 0.000 |
| PeerFlow | own | σ=0.25 | 1.18 ± 0.03 | 0.38 ± 0.00 | 0.03 ± 0.06 | 6.6 ± 1.8 | 1.18 ± 0.03 | +0.23 pp, p = 0.000 |
| PeerFlow | own | σ=0.5 | 2.44 ± 0.17 | 0.39 ± 0.00 | 0.05 ± 0.07 | 8.7 ± 1.9 | 2.44 ± 0.17 | -1.02 pp, p = 0.000 |
| PeerFlow | own | σ=0.67 | 4.37 ± 0.30 | 0.42 ± 0.00 | 0.19 ± 0.15 | 11.3 ± 2.3 | 4.37 ± 0.30 | -2.95 pp, p = 0.000 |
| Tor (sbws, 5-day averaging) | own | σ=0 | 7.16 ± 0.17 | 26.05 ± 7.31 | 12.72 ± 2.34 | 11.3 ± 2.2 | 7.15 ± 0.17 | -5.76 pp, p = 0.000 |
| Tor (sbws, 5-day averaging) | own | σ=0.25 | 18.12 ± 1.98 | 41.05 ± 8.55 | 45.75 ± 2.25 | 27.6 ± 2.9 | 16.93 ± 1.52 | -16.71 pp, p = 0.000 |
| Tor (sbws, 5-day averaging) | own | σ=0.5 | 28.47 ± 2.31 | 61.60 ± 0.00 | 58.73 ± 1.20 | 36.6 ± 2.3 | 26.00 ± 1.78 | -27.05 pp, p = 0.000 |
| Tor (sbws, 5-day averaging) | own | σ=0.67 | 33.19 ± 2.68 | 61.60 ± 0.00 | 64.49 ± 2.36 | 41.9 ± 2.5 | 29.95 ± 1.90 | -31.77 pp, p = 0.000 |
| CAR | consensus | σ=0 | 4.18 ± 2.08 | 0.62 ± 0.34 | 0.05 ± 0.11 | 31.9 ± 47.9 | 4.17 ± 2.08 | -2.78 pp, p = 0.014 |
| CAR | consensus | σ=0.25 | 9.34 ± 0.99 | 1.68 ± 0.32 | 0.49 ± 0.40 | 99.0 ± 38.6 | 9.19 ± 0.99 | -7.93 pp, p = 0.000 |
| CAR | consensus | σ=0.5 | 16.41 ± 7.77 | 30.87 ± 9.83 | 18.88 ± 13.77 | 120.0 ± 16.6 | 14.21 ± 7.70 | -15.00 pp, p = 0.002 |
| CAR | consensus | σ=0.67 | 44.91 ± 20.45 | 47.04 ± 10.98 | 50.95 ± 19.53 | 156.8 ± 29.8 | 37.65 ± 19.71 | -43.49 pp, p = 0.001 |
| PredicTor | consensus | σ=0 | 16.59 ± 2.46 | 31.57 ± 0.00 | 46.89 ± 12.39 | 97.0 ± 18.2 | 16.58 ± 2.46 | -15.20 pp, p = 0.000 |
| PredicTor | consensus | σ=0.25 | 15.44 ± 0.89 | 34.66 ± 2.83 | 44.23 ± 1.87 | 138.0 ± 8.9 | 15.28 ± 0.92 | -14.03 pp, p = 0.000 |
| PredicTor | consensus | σ=0.5 | 23.28 ± 1.98 | 61.60 ± 0.00 | 59.91 ± 1.37 | 139.8 ± 7.1 | 20.94 ± 1.83 | -21.87 pp, p = 0.000 |
| PredicTor | consensus | σ=0.67 | 36.86 ± 2.58 | 61.60 ± 0.00 | 70.81 ± 1.61 | 158.0 ± 8.2 | 29.92 ± 2.12 | -35.44 pp, p = 0.000 |
| CLAPS | consensus | σ=0 | 3.32 ± 0.13 | 1.58 ± 1.30 | 4.24 ± 1.75 | 28.6 ± 2.5 | 2.96 ± 0.10 | -1.92 pp, p = 0.000 |
| CLAPS | consensus | σ=0.25 | 9.78 ± 0.53 | 31.69 ± 0.26 | 34.72 ± 2.30 | 91.2 ± 6.0 | 8.33 ± 0.48 | -8.37 pp, p = 0.000 |
| CLAPS | consensus | σ=0.5 | 32.06 ± 2.55 | 61.60 ± 0.00 | 69.95 ± 2.28 | 139.3 ± 7.6 | 25.51 ± 2.30 | -30.64 pp, p = 0.000 |
| CLAPS | consensus | σ=0.67 | 60.27 ± 5.90 | 62.49 ± 1.12 | 80.81 ± 1.62 | 147.2 ± 7.9 | 45.44 ± 5.20 | -58.86 pp, p = 0.000 |
| Tor (fixed weights) | consensus | σ=0 | 2.88 ± 0.11 | 0.78 ± 0.19 | 2.46 ± 0.81 | 26.2 ± 2.4 | 2.87 ± 0.11 | -1.48 pp, p = 0.000 |
| Tor (fixed weights) | consensus | σ=0.25 | 9.18 ± 0.49 | 31.57 ± 0.00 | 32.85 ± 2.87 | 91.7 ± 4.2 | 9.02 ± 0.46 | -7.76 pp, p = 0.000 |
| Tor (fixed weights) | consensus | σ=0.5 | 31.07 ± 2.26 | 61.60 ± 0.00 | 69.54 ± 2.29 | 141.2 ± 5.8 | 28.57 ± 1.96 | -29.65 pp, p = 0.000 |
| Tor (fixed weights) | consensus | σ=0.67 | 58.38 ± 5.37 | 62.94 ± 1.35 | 81.04 ± 1.75 | 149.6 ± 5.8 | 50.32 ± 4.30 | -56.97 pp, p = 0.000 |


## F2 Hourly switching and capacity drop (10 seeds)

Switching: from 30 min; drop: 30–60 min after the drop (a quarter of the capacity falls to one fifth). Ours: offset by the 6-h warm-up. Recovery: minutes until the 1-min old-metric excess stays within 1.5× the pre-drop level.

| scheme | guards | condition | excess, joint (%) | p90 RTT, late (s) | RTT > 25 s, late (%) | overloaded relays / seed | excess, old metric (%) | recovery (min) [seeds] | Ours − scheme, joint |
|---|---|---|---|---|---|---|---|---|---|
| Ours | own (learned) | switch | 5.00 ± 0.68 | 8.10 ± 9.39 | 8.05 ± 1.62 | 23.3 ± 2.6 | 3.16 ± 0.32 |  |  |
| Ours | own (learned) | drop | 11.93 ± 0.21 | 31.57 ± 0.00 | 26.56 ± 0.31 | 103.2 ± 9.9 | 2.36 ± 0.01 | 46.80 ± 0.81 [10/10] |  |
| FlashFlow | own | switch | 9.21 ± 0.66 | 27.20 ± 6.91 | 11.41 ± 1.11 | 69.1 ± 6.2 | 8.55 ± 0.64 |  | -4.21 pp, p = 0.000 |
| FlashFlow | own | drop | 62.10 ± 0.89 | 61.60 ± 0.00 | 57.69 ± 0.31 | 173.7 ± 7.0 | 47.56 ± 0.48 | – [0/10] | -50.16 pp, p = 0.000 |
| PeerFlow | own | switch | 33.61 ± 2.31 | 61.60 ± 0.00 | 41.26 ± 1.79 | 177.0 ± 10.4 | 30.16 ± 1.85 |  | -28.60 pp, p = 0.000 |
| PeerFlow | own | drop | 77.36 ± 3.19 | 61.60 ± 0.00 | 58.07 ± 0.91 | 195.5 ± 7.7 | 59.65 ± 1.84 | 23.00 ± 0.00 [9/10] | -65.42 pp, p = 0.000 |
| Tor (sbws, 5-day averaging) | own | switch | 78.08 ± 4.19 | 93.95 ± 0.00 | 86.13 ± 0.86 | 188.3 ± 8.7 | 66.23 ± 3.81 |  | -73.07 pp, p = 0.000 |
| Tor (sbws, 5-day averaging) | own | drop | 77.98 ± 2.23 | 93.95 ± 0.00 | 97.34 ± 0.41 | 96.9 ± 5.3 | 67.35 ± 1.91 | 23.00 ± 0.00 [6/10] | -66.05 pp, p = 0.000 |
| CAR | consensus | switch | 42.66 ± 14.22 | 46.83 ± 10.83 | 45.37 ± 15.73 | 165.4 ± 31.8 | 32.59 ± 14.07 |  | -37.66 pp, p = 0.000 |
| CAR | consensus | drop | 71.31 ± 17.76 | 67.93 ± 3.90 | 82.72 ± 5.67 | 293.7 ± 6.6 | 41.83 ± 15.58 | 32.60 ± 25.97 [5/10] | -59.37 pp, p = 0.000 |
| PredicTor | consensus | switch | 52.42 ± 5.09 | 61.60 ± 0.00 | 73.89 ± 1.97 | 206.5 ± 8.4 | 41.52 ± 3.45 |  | -47.42 pp, p = 0.000 |
| PredicTor | consensus | drop | 56.56 ± 6.70 | 93.63 ± 0.73 | 89.01 ± 1.04 | 297.3 ± 9.4 | 29.35 ± 2.05 | 23.00 ± 0.00 [10/10] | -44.62 pp, p = 0.000 |
| CLAPS | consensus | switch | 73.15 ± 7.94 | 63.39 ± 1.50 | 81.81 ± 1.56 | 173.8 ± 10.6 | 52.90 ± 4.93 |  | -68.15 pp, p = 0.000 |
| CLAPS | consensus | drop | 81.09 ± 5.38 | 93.95 ± 0.00 | 91.61 ± 0.55 | 244.7 ± 12.1 | 40.79 ± 4.02 | 23.00 ± 0.00 [10/10] | -69.16 pp, p = 0.000 |
| Tor (fixed weights) | consensus | switch | 72.74 ± 9.02 | 64.62 ± 3.24 | 81.45 ± 1.66 | 173.6 ± 8.2 | 60.07 ± 6.52 |  | -67.74 pp, p = 0.000 |
| Tor (fixed weights) | consensus | drop | 76.70 ± 6.82 | 93.95 ± 0.00 | 91.52 ± 0.64 | 249.8 ± 9.9 | 46.11 ± 4.48 | 23.00 ± 0.00 [10/10] | -64.77 pp, p = 0.000 |


## F3 12-h hourly switching (10 seeds; Ours: hours after the warm-up)

| scheme | guards | metric | 0–3 h (%) | 3–6 h (%) | 6–9 h (%) | 9–12 h (%) |
|---|---|---|---|---|---|---|
| Ours | own (learned) | joint | 5.78 ± 0.64 | 9.60 ± 0.62 | 11.93 ± 1.04 | 13.70 ± 1.36 |
| Ours | own (learned) | old metric | 3.76 ± 0.24 | 5.14 ± 0.34 | 6.32 ± 0.48 | 6.75 ± 0.34 |
| FlashFlow | own | joint | 13.53 ± 1.11 | 42.16 ± 3.37 | 53.71 ± 2.91 | 56.74 ± 2.72 |
| FlashFlow | own | old metric | 12.30 ± 0.97 | 36.43 ± 2.75 | 45.20 ± 2.12 | 47.38 ± 1.70 |
| PeerFlow | own | joint | 36.64 ± 2.23 | 44.03 ± 3.34 | 53.52 ± 3.12 | 56.02 ± 2.39 |
| PeerFlow | own | old metric | 32.63 ± 1.77 | 38.07 ± 2.69 | 45.17 ± 2.26 | 47.06 ± 1.52 |


## F4 Capture by dishonest choosers (10 seeds; 6 h after the warm-up; share over hours 1–6; accomplices' capacity ≈ 9.94 %)

β = 0.2 unless stated. Honest-majority failure = an update in which honest readers hold at most half of the readers' seats (worst seed). Drift lemma checked at the accomplices and 20 random relays.

| strategy | accomplices' share (%) | excess, joint (%) | excess, old (%) | honest-majority failures (% of updates) | drift-lemma step violations (seeds) | max cumulative ratio | Thm 6.4 violated | lemma-corrected bound violated |
|---|---|---|---|---|---|---|---|---|
| honest | 9.95 ± 0.13 | 1.41 ± 0.01 | 1.41 ± 0.01 | 0.00 | 0/10 | 0.95 |  |  |
| persistent | 10.40 ± 0.15 | 1.37 ± 0.02 | 1.35 ± 0.01 | 0.03 | 0/10 | 1.00 | 0/10 | 0/10 |
| bait-and-switch | 11.14 ± 0.17 | 1.79 ± 0.06 | 1.78 ± 0.06 | 0.00 | 0/10 | 0.95 | 0/10 | 0/10 |
| extreme β=0.2 (unprojected) | 10.74 ± 0.20 | 1.88 ± 0.08 | 1.86 ± 0.08 | 0.03 | 0/10 | 1.00 | 0/10 | 0/10 |
| extreme β=0.3 (unprojected) | 11.17 ± 0.26 | 2.86 ± 0.24 | 2.84 ± 0.23 | 0.36 | 0/10 | 1.28 | 0/10 | 0/10 |


## F5 RTT tail vs FlashFlow (own guards for both; paired t-tests over 10 seeds)

| σ | p50 Ours / FlashFlow (s) | p50 diff | p90 Ours / FlashFlow (s) | p90 diff | RTT > 25 s Ours / FlashFlow (%) | RTT > 25 s diff |
|---|---|---|---|---|---|---|
| 0 | 0.254 ± 0.002 / 0.255 ± 0.000 | -1 ms, p = 0.343 | 0.362 ± 0.000 / 0.386 ± 0.004 | -24 ms, p = 0.000 | 0.00 ± 0.00 / 0.12 ± 0.11 | -0.12 pp, p = 0.039 |
| 0.67 | 0.255 ± 0.000 / 0.255 ± 0.000 | +0 ms, p = 1.000 | 0.362 ± 0.000 / 0.386 ± 0.004 | -24 ms, p = 0.000 | 0.00 ± 0.00 / 0.12 ± 0.11 | -0.12 pp, p = 0.037 |


## F6 Guard guessing (σ = 0.67, from F1)

| linked circuits | guard guessed, Ours (%) | Tor (%) |
|---|---|---|
| 200 | 3.60 ± 0.85 | 3.64 |
| 1000 | 3.60 ± 0.85 | 3.64 |


## F7 Gaming (5 seeds; attacker holds 5 % of capacity; measurement hours 6–8)

| attack | middle share (%) | exit share (%) | excess, joint (%) | excess, old (%) | attacker capacity (%) |
|---|---|---|---|---|---|
| drop φ=0.2 | 1.42 ± 0.33 | 0.65 ± 0.16 | 4.08 ± 0.55 | 4.07 ± 0.55 | 4.92 |
| drop φ=0.5 | 0.00 ± 0.00 | 0.00 ± 0.00 | 6.45 ± 0.21 | 6.45 ± 0.21 | 4.92 |
| selective DoS | 5.49 ± 0.66 | 0.00 ± 0.00 | 2.53 ± 0.41 | 2.50 ± 0.43 | 4.92 |
| favour-new f=0.2 | 4.84 ± 0.40 | 4.96 ± 0.28 | 1.42 ± 0.01 | 1.41 ± 0.01 | 4.92 |
| favour-new f=0.5 | 4.89 ± 0.37 | 4.91 ± 0.30 | 1.42 ± 0.01 | 1.41 ± 0.01 | 4.92 |
| favour-new f=0.8 | 5.77 ± 0.43 | 4.19 ± 0.74 | 2.10 ± 0.83 | 2.07 ± 0.84 | 4.92 |
| geo spoof +50 ms | 6.19 ± 0.47 | 5.68 ± 0.35 | 1.74 ± 0.04 | 1.73 ± 0.04 | 4.92 |
| none (fair share) | 4.87 ± 0.43 | 4.99 ± 0.30 | 1.42 ± 0.01 | 1.41 ± 0.01 | 4.92 |


## F8 MirageFlow (5 seeds): attacker's share of middle and exit choices

| cluster n | Ours (%) | FlashFlow, own guards (%) | Tor (sbws, 5-day averaging), own guards (%) | attacker capacity (%) |
|---|---|---|---|---|
| 5 | 4.91 ± 0.26 | 20.35 ± 1.01 | 17.82 ± 2.84 | 4.92 |
| 20 | 4.91 ± 0.30 | 50.52 ± 1.56 | 46.16 ± 7.20 | 4.92 |


## F9 Ablation of the final version (5 seeds, σ = 0.67)

One piece removed at a time. '− band' also removes the validity rule.

| arm | static σ=0.67 joint / old (%) | drop joint / old (%) | recovery (min) [seeds] | RTT > 25 s static (%) | extreme β=0.2 capture (%) | largest single-update change: log ratio / share |
|---|---|---|---|---|---|---|
| final | 1.42 ± 0.01 / 1.41 ± 0.01 | 11.93 ± 0.50 / 2.36 ± 0.02 | 46.00 ± 0.88 [5/5] | 0.00 ± 0.00 | 10.81 ± 0.41 | 0.25 / 0.0086 |
| − band (no step limit) | 3.10 ± 1.06 / 3.08 ± 1.05 | 11.69 ± 0.56 / 2.16 ± 0.41 | 31.40 ± 17.77 [5/5] | 1.02 ± 0.59 | 12.04 ± 0.54 | 7.79 / 0.1273 |
| − median-of-means (k = 1) | 1.09 ± 0.02 / 1.06 ± 0.01 | 11.55 ± 0.29 / 2.04 ± 0.07 | 51.60 ± 2.72 [5/5] | 0.00 ± 0.01 |  |  |
| − geo-correction | 21.88 ± 0.12 / 21.86 ± 0.11 | 54.72 ± 2.76 / 35.67 ± 1.18 | 52.20 ± 2.69 [5/5] | 0.02 ± 0.04 |  |  |
| − coverage fix | 2.22 ± 0.45 / 2.19 ± 0.44 | 13.05 ± 1.08 / 2.97 ± 0.41 | 38.40 ± 2.86 [5/5] | 0.00 ± 0.00 |  |  |
| − log-utilisation (delay loss, η = 10) | 1.66 ± 0.16 / 1.56 ± 0.09 | 13.26 ± 0.23 / 3.97 ± 0.69 | – [0/5] | 0.00 ± 0.00 |  |  |
| − committee-only probing (all relays probe) | 2.88 ± 0.18 / 2.88 ± 0.17 | 13.47 ± 0.39 / 3.72 ± 0.18 | 37.80 ± 0.56 [5/5] | 0.00 ± 0.00 |  |  |


## F10 Scaling (3 seeds)

| relays | scheme | guards | condition | excess, joint (%) | p90 RTT, late (s) | RTT > 25 s, late (%) | excess, old (%) | recovered |
|---|---|---|---|---|---|---|---|---|
| 1500 | Ours | own (learned) | σ=0.67 | 1.34 ± 0.02 | 0.35 ± 0.00 | 0.00 ± 0.01 | 1.33 ± 0.01 |  |
| 1500 | Ours | own (learned) | drop | 11.99 ± 0.43 | 31.57 ± 0.00 | 26.08 ± 0.31 | 2.35 ± 0.07 | 3/3 |
| 1500 | FlashFlow | own | σ=0.67 | 1.42 ± 0.03 | 0.36 ± 0.00 | 0.11 ± 0.18 | 1.42 ± 0.03 |  |
| 1500 | FlashFlow | own | drop | 62.49 ± 1.32 | 61.60 ± 0.00 | 57.87 ± 0.76 | 48.08 ± 1.15 | 0/3 |
| 3000 | Ours | own (learned) | σ=0.67 | 1.23 ± 0.03 | 0.35 ± 0.00 | 0.00 ± 0.00 | 1.23 ± 0.02 |  |
| 3000 | Ours | own (learned) | drop | 11.98 ± 0.50 | 31.57 ± 0.00 | 26.06 ± 0.12 | 2.23 ± 0.05 | 3/3 |
| 3000 | FlashFlow | own | σ=0.67 | 1.41 ± 0.06 | 0.38 ± 0.00 | 0.07 ± 0.09 | 1.41 ± 0.06 |  |
| 3000 | FlashFlow | own | drop | 62.48 ± 0.12 | 61.60 ± 0.00 | 57.92 ± 0.24 | 47.92 ± 0.06 | 0/3 |


## A1 No-regret evidence (measurement phase after the 6-h warm-up)

Interval regret of each position's reference against the best fixed relay in hindsight, with true losses ln(ρ_u/ρ̄) from the true window-average queueing delay; per update, in loss units (the band limits a change to 0.25 per update). The literal comparator is usually a relay with ~0.001 % of capacity that stays under-used: its absolute traffic is negligible, so the second column restricts the comparator to relays with at least 0.01 % of capacity. Sampled clients draw one relay per update from the reference. 10 seeds; switching from the 12-h runs (F3).

| run | position | interval | intervals | per-update regret vs best relay | vs best relay with ≥ 0.01 % of capacity | 1,000 sampled clients |
|---|---|---|---|---|---|---|
| static σ=0.67 | middle | 1 h | 20 | 0.679 (max 1.368) | 0.224 (max 0.359) | 0.679 |
| static σ=0.67 | exit | 1 h | 20 | 0.127 (max 0.195) | 0.127 (max 0.195) | 0.127 |
| static σ=0 | middle | 1 h | 20 | 0.654 (max 0.985) | 0.209 (max 0.497) | 0.654 |
| static σ=0 | exit | 1 h | 20 | 0.136 (max 0.263) | 0.136 (max 0.263) | 0.136 |
| hourly switching (12 h) | middle | 1 h | 120 | 1.423 (max 3.430) | 1.293 (max 3.430) | 1.423 |
| hourly switching (12 h) | middle | 3 h | 40 | 1.207 (max 3.365) | 1.036 (max 3.365) |  |
| hourly switching (12 h) | middle | 12 h | 10 | 1.039 (max 1.557) | 0.767 (max 1.557) |  |
| hourly switching (12 h) | exit | 1 h | 120 | 0.758 (max 3.430) | 0.743 (max 3.430) | 0.758 |
| hourly switching (12 h) | exit | 3 h | 40 | 0.608 (max 3.371) | 0.601 (max 3.371) |  |
| hourly switching (12 h) | exit | 12 h | 10 | 0.491 (max 1.583) | 0.491 (max 1.583) |  |
| drop | middle | 1 h | 20 | 0.513 (max 1.169) | 0.155 (max 0.389) | 0.513 |
| drop | exit | 1 h | 20 | 0.070 (max 0.157) | 0.070 (max 0.157) | 0.071 |
| extreme capture β=0.2 (6 h) | middle | 1 h | 60 | 2.476 (max 3.559) | 2.462 (max 3.559) | 2.476 |
| extreme capture β=0.2 (6 h) | middle | 3 h | 20 | 2.454 (max 3.487) | 2.454 (max 3.487) |  |
| extreme capture β=0.2 (6 h) | exit | 1 h | 60 | 1.102 (max 2.309) | 1.102 (max 2.309) | 1.102 |
| extreme capture β=0.2 (6 h) | exit | 3 h | 20 | 1.099 (max 2.217) | 1.099 (max 2.217) |  |


## A1 Equilibrium gap Ψ − Ψ* (Ψ = Σ c(ρ ln ρ − ρ); Ψ* at the water-filling optimum given guard load) and utilisation spread

| run | gap after warm-up (% of |Ψ*|) | utilisation spread (CV) | gap before drop / at end (%) | time to within 5 % of the final gap after the drop (min) |
|---|---|---|---|---|
| static σ=0.67 | 0.092 | 0.091 |  |  |
| static σ=0 | 0.089 | 0.090 |  |  |
| hourly switching (12 h) | 1.646 | 0.308 |  |  |
| drop | 1.379 | 0.400 | 0.091 / 0.168 | 75.0 |
| extreme capture β=0.2 (6 h) | 0.345 | 0.147 |  |  |


## A2 Implied-loss bias (Ours; negative = attacker's relays treated as better than they are)

| run | position | mean |Eℓ̃ − ℓ| | share-weighted | max | vs band-clipped ℓ (mean) | attacked relays: mean (Eℓ̃ − ℓ) |
|---|---|---|---|---|---|---|
| static σ=0.67 | mid | 0.037 ± 0.001 | 0.019 ± 0.001 | 0.612 ± 0.185 | 0.034 ± 0.001 | – |
| static σ=0.67 | exit | 0.022 ± 0.001 | 0.014 ± 0.001 | 0.172 ± 0.020 | 0.022 ± 0.001 | – |
| drop φ=0.2 | mid | 0.107 ± 0.018 | 0.042 ± 0.002 | 3.584 ± 0.235 | 0.045 ± 0.005 | 1.142 ± 0.240 |
| drop φ=0.2 | exit | 0.115 ± 0.030 | 0.030 ± 0.004 | 2.913 ± 0.605 | 0.031 ± 0.004 | 1.875 ± 0.417 |
| drop φ=0.5 | mid | 0.205 ± 0.055 | 0.016 ± 0.001 | 3.795 ± 0.001 | 0.051 ± 0.007 | 2.944 ± 0.409 |
| drop φ=0.5 | exit | 0.209 ± 0.054 | 0.011 ± 0.001 | 3.813 ± 0.003 | 0.037 ± 0.005 | 3.808 ± 0.013 |
| selective DoS | mid | 0.040 ± 0.001 | 0.020 ± 0.002 | 0.582 ± 0.281 | 0.037 ± 0.001 | -0.003 ± 0.012 |
| selective DoS | exit | 0.140 ± 0.079 | 0.011 ± 0.001 | 3.818 ± 0.002 | 0.036 ± 0.006 | 2.374 ± 1.032 |
| favour-new f=0.2 | mid | 0.037 ± 0.002 | 0.020 ± 0.002 | 0.566 ± 0.399 | 0.034 ± 0.003 | -0.008 ± 0.012 |
| favour-new f=0.2 | exit | 0.022 ± 0.001 | 0.014 ± 0.001 | 0.170 ± 0.022 | 0.022 ± 0.001 | 0.004 ± 0.013 |
| favour-new f=0.5 | mid | 0.037 ± 0.002 | 0.019 ± 0.002 | 0.485 ± 0.194 | 0.034 ± 0.002 | -0.023 ± 0.019 |
| favour-new f=0.5 | exit | 0.022 ± 0.002 | 0.014 ± 0.001 | 0.191 ± 0.045 | 0.022 ± 0.001 | -0.004 ± 0.018 |
| favour-new f=0.8 | mid | 0.042 ± 0.004 | 0.024 ± 0.002 | 0.636 ± 0.285 | 0.039 ± 0.003 | -0.117 ± 0.024 |
| favour-new f=0.8 | exit | 0.025 ± 0.003 | 0.016 ± 0.001 | 0.248 ± 0.071 | 0.025 ± 0.003 | -0.112 ± 0.022 |
| geo spoof +50 ms | mid | 0.044 ± 0.003 | 0.035 ± 0.002 | 0.671 ± 0.309 | 0.040 ± 0.003 | -0.185 ± 0.034 |
| geo spoof +50 ms | exit | 0.031 ± 0.002 | 0.026 ± 0.001 | 0.226 ± 0.044 | 0.030 ± 0.002 | -0.199 ± 0.005 |
| none (fair share) | mid | 0.037 ± 0.003 | 0.019 ± 0.002 | 0.623 ± 0.341 | 0.034 ± 0.003 | -0.007 ± 0.012 |
| none (fair share) | exit | 0.022 ± 0.002 | 0.014 ± 0.001 | 0.171 ± 0.049 | 0.022 ± 0.002 | 0.001 ± 0.011 |
| extreme capture β=0.2 | mid | 0.092 ± 0.008 | 0.053 ± 0.003 | 2.406 ± 0.451 | 0.066 ± 0.003 | -0.098 ± 0.011 |
| extreme capture β=0.2 | exit | 0.062 ± 0.006 | 0.042 ± 0.004 | 1.095 ± 0.417 | 0.055 ± 0.004 | -0.092 ± 0.010 |


## A3 Probe-volume detectability (simulator, σ = 0.67): probe circuits / client circuits per (committee member, relay) pair per 2.5-min period, median over relays

Probe circuits = k·q(u) with k = 8; client circuits = the member's carried circuits at that position per period × the reference share of u. The simulator's client population is scaled (20,000 clients for 654 relays), so the absolute ratio is indicative only; A4 gives the real-network byte ratio.

| pair | probe/client circuits per pair per period (median over members) | smallest seat-decile members |
|---|---|---|
| guard → middle | 4.699 | 200.0 |
| middle → exit | 1.89 | 25.78 |


## A4 Analytic real-network costs (2026-10-02 consensus)

9357 relays, 3059 exits; k = 8 slots, B_c = 1000, 100 seats per position, 6 KB per relay crossed. Agreement: each member reliably broadcasts its proposal (Bracha-style: payload to the other n − 1 members, then echo and ready of a 32-byte hash, i.e. O(n²) messages per instance and n instances per position, O(n³) hash messages in total); 'interactive consistency' = every honest member ends with the same vector of n proposals and takes the median locally. Latency assumes three message delays of 200 ms and a 1 MB/s member uplink.

| quantity | value |
|---|---|
| probe share of carried traffic (%) | 0.188 |
| probes sent per member (KB/s), middle / exit position | 304.0 / 308.0 |
| probe traffic received per probed relay (KB/s), mean / max | 9.52 / 135.2 |
| proposal size, middle / exit position (KB) | 37.4 / 12.2 |
| agreement bytes per member per period, middle / exit (MB) | 4.34 / 1.84 |
| agreement KB/s per member (both positions) | 41.2 |
| agreement latency (s) vs 150-s period | 4.9 |
| real network: probe bytes / client bytes per (guard member, middle relay) pair per period, median (members by seats) | 0.024 |
| same, smallest seat-decile members | 2.780 |

