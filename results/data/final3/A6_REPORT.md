# A6: capacity-anchored utilisation (tuning seeds; central curve)

Rule (pre-registered): A6 capacity-anchored utilisation (reading = 'anchored') on the A4 choice (its η and k; loss logutil; probes unchanged, used for the hot-relay rule): ŷ_u = N × (guard share + middle reference + exit reference) from public data; ĉ_u = s_u + ŷ_u where s_u is the spare capacity measured by a committee test once per 24 h per relay at a random, unannounced, staggered time under normal load (15 parallel circuits, 30 s; error LN(0.056); a relay that prioritises test traffic reads at most its true capacity); hot-relay rule: if the committee's median probe reading exceeds w(0.85) on the central curve, ĉ_u ← min(ĉ_u, ŷ_u/0.85) and u is retested 30 min later; ρ̂_u = ŷ_u/ĉ_u (clipped to [0.02, 1]); MirageFlow: a test sees the machine's spare capacity (sum over the co-resident cluster, clusters of n attacker relays). The 15-circuit throughput limit (16.5 MB/s) is not modelled in the simulator; the share of real relays whose spare capacity exceeds it is reported. Tests (tuning seeds): static σ = 0 and 0.67, aligned switching, drop (recovery on both metrics), 12-h switching, favour probes a = 0.99, favour tests, MirageFlow n = 20, MirageFlow + favour probes a = 0.95, extreme capture β = 0.2; plus passive for the fair share. Adopt iff static σ = 0.67 joint excess ≤ FlashFlow (24 h) + 0.3 pp AND aligned switching joint ≤ the A4 choice + 1 pp AND recovery (old metric) in all seeds AND every attack ≤ 2.5× fair share (attacks: middle and exit shares each ≤ 2.5× passive; extreme capture: accomplices' share ≤ 2.5× their capacity share).

Deviation (user-approved after the pilot): User-approved deviation made after the pilot (2026-11-29): recovery is reported under both R-rel (registered: smoothed excess stays within 1.5× the 30-min pre-drop mean) and R-abs (within max(1.5× pre-drop, pre-drop + 2 pp)) for every scheme on both metrics. The adopt rules of A6 and A6b use R-abs (old metric, all seeds), applied equally to every scheme; R-rel is reported alongside. A1–A5 rules are unchanged.

Version: `{'probe_timing': 'lifetime', 'committee_probe': True, 'cp_budget': 1000, 'committee_size': 100, 'ref_theta_guard': 0.25, 'ref_theta_middle': 0.25, 'aggregate_rule': 'median', 'ref_period': 15, 'loss': 'logutil', 'eta': 0.5, 'mom_k': 8, 'rho_floor': 0.02, 'probe_size': 0.003399604743083004, 'guard_period': 360, 'guard_warm': 2160, 'guard_rule': 'avg_ref', 'cover_r': 15, 'ref_clip': True, 'share_floor': True, 'reading': 'anchored', 'pm_E': 6, 'pm_leg_only': True, 'an_hot_q': 0.0158815}`

| version | test | joint (%) | RTT > 25 s (%) | delay (%) | old (%) | FlashFlow 24 h joint (%) | recovery old | recovery joint |
|---|---|---|---|---|---|---|---|---|
| A6 anchored | static σ=0 | 1.81 ± 0.11 | 0.000 ± 0.000 | 6.64 ± 0.95 | 1.81 ± 0.11 | 1.39 ± 0.09 |  |  |
| A6 anchored | static σ=0.67 | 1.81 ± 0.16 | 0.027 ± 0.118 | 6.76 ± 0.93 | 1.80 ± 0.16 | 1.39 ± 0.09 |  |  |
| A6 anchored | aligned switching | 17.36 ± 3.08 |  | 161.73 ± 11.32 | 14.50 ± 1.76 |  |  |  |
| A6 anchored | drop | 30–60 26.54 ± 0.93; pre 1.81 ± 0.15 |  |  | 30–60 15.42 ± 1.34; pre 1.80 ± 0.15 |  | R-rel – [0/3]; R-abs – [0/3] | R-rel – [0/3]; R-abs – [0/3] |
| A6 anchored | 12-h switching | h0–3 17.58 ± 5.21; h9–12 37.44 ± 6.40 |  |  | h0–3 14.51 ± 3.74; h9–12 28.87 ± 5.23 |  |  |  |
| A4 choice (delay-only) | static σ=0 | 5.78 ± 1.18 | 0.000 ± 0.000 | 14.98 ± 4.17 | 5.78 ± 1.18 | 1.39 ± 0.09 |  |  |
| A4 choice (delay-only) | static σ=0.67 | 8.77 ± 1.16 | 0.000 ± 0.000 | 40.17 ± 12.34 | 8.72 ± 0.99 | 1.39 ± 0.09 |  |  |
| A4 choice (delay-only) | aligned switching | 19.42 ± 3.36 |  | 137.52 ± 26.76 | 15.42 ± 1.71 |  |  |  |
| A4 choice (delay-only) | drop | 30–60 14.65 ± 2.29; pre 8.88 ± 1.03 |  |  | 30–60 3.43 ± 0.53; pre 8.82 ± 0.88 |  | R-rel 8.00 ± 0.00 [3/3]; R-abs 8.00 ± 0.00 [3/3] | R-rel 57.00 [1/3]; R-abs 57.00 [1/3] |
| A4 choice (delay-only) | 12-h switching | h0–3 20.13 ± 3.56; h9–12 34.82 ± 8.39 |  |  | h0–3 16.00 ± 1.88; h9–12 24.66 ± 7.23 |  |  |  |


## Attacks

| version | attack | middle (%) | exit (%) | ratio to passive mid / exit | ≤ 2.5× |
|---|---|---|---|---|---|
| A6 anchored | favour probes a=0.99 | 5.88 ± 1.39 | 5.96 ± 1.03 | 1.11 / 1.19 | yes |
| A6 anchored | favour tests | 5.94 ± 1.09 | 5.44 ± 0.52 | 1.12 / 1.08 | yes |
| A6 anchored | MirageFlow n=20 | 6.06 ± 1.02 | 5.20 ± 0.47 | 1.14 / 1.03 | yes |
| A6 anchored | MirageFlow + favour probes a=0.95 | 22.52 ± 10.12 | 25.83 ± 6.58 | 4.24 / 5.14 | NO |
| A6 anchored | extreme capture β=0.2 | accomplices' share 9.89 ± 0.78 |  | 1.00 (vs capacity 9.91 %) | yes |
| A6 anchored | passive (fair share) | 5.31 ± 0.77 | 5.03 ± 0.52 |  |  |


## Test traffic on the real network (analytic; 15 circuits × 1.1 MB/s, 30 s, once per relay per day, +5 % hot retests)

| assumed utilisation | test bytes per day (GB) | share of relay-carried bytes (%) | relays whose spare exceeds 15 circuits × 1.1 MB/s (%) | capacity on those relays (%) |
|---|---|---|---|---|
| 0.3 | 2661.4 | 0.0390 | 23.9 | 53.2 |
| 0.5 | 2130.7 | 0.0312 | 12.0 | 33.7 |
| 0.7 | 1391.7 | 0.0204 | 2.8 | 11.2 |



Conditions (static 1.81 vs FlashFlow 1.39 + 0.3; switching 17.36 vs A4 19.42 + 1): {'static': False, 'switching': True, 'recovery_abs': False, 'attacks': False}; recovery under the registered R-rel: False.

**Decision: A6 not adopted.**

