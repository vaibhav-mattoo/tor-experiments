# QUICK CHECK (after the amendment; tuning seeds 1000–1002; central curve)

Rules: Quick check (tuning seeds 1000–1002; 12-h switching on the same 3 seeds): A6s and A5u on static σ = 0 and 0.67, aligned switching, drop (recovery R-rel and R-abs, old and joint), 12-h switching, extreme capture β = 0.2, persistent capture, dishonest members (framing), favour probes a = 0.99, favour tests, favour tests + favour probes a = 0.95 by a single relay, MirageFlow n = 20 and MirageFlow + favour probes a = 0.95 each with the cluster in one /24 and over distinct /24s, favour members a ∈ {0.5, 0.87}, passive (fair share; also single-relay passive). A6+a reuses its A6b runs and adds the new attacks; A4+A5 (labelled infeasible) and DELAY-ONLY reuse their runs and add the attacks. Targets as the pilot's; recovery uses R-abs (R-rel shown); the attack target uses the worst attack (attacks: max over middle/exit of share ÷ passive share; single relay vs single passive; capture and framing: accomplices' share ÷ capacity). Also reported: own-traffic check false positives on honest relays (static and switching runs) and the largest transient gain (max 10-min mean share ÷ fair share after the warm-up) per attack.

Amendment (user, 2026-11-29 ~16:40 CT; registered before any quick-check result was read; the first quick check, started earlier, finished as registered and is superseded for the anchored candidates): (1) absolute scale from members: K̂ = seat-weighted median over seated members of (own carried bytes min(ρ,1)·c ÷ own list share, guard + middle + exit), ŷ_u = K̂ × (guard + middle + exit share), in every anchored candidate (A6s and A6+a rerun; keys an_khat); (2) own-traffic check over a 4-period window: a member contributes if it expects ≥ 300 circuits through u over the window; the check acts only if ≥ 3 members contribute, on their seat-weighted median ratio (< 0.9); the probe check is decided by the median over the probe readers; u is hot if either fires; r_u uses the median probe reading and the seat-weighted median ratio; (3) extra candidate A6s−own = A6s without the own-traffic check, on the full quick-check set; own-traffic false-positive rate for A6s = honest relay-periods in which the check fires while the relay's true mean utilisation over the window is < 0.9, ÷ honest relay-periods in which it was evaluated (≥ 3 contributors), measurement phase only (after the 6-h warm-up), static σ = 0.67 and aligned switching runs (also reported ÷ all honest relay-periods); (4) common absolute recovery for every scheme: minutes until the smoothed (1-min) old-metric excess falls below 5 % and stays below it to the end of the run, else 'never'; the headline recovery number and the recovery target (green ≤ 20 min in every seed, amber ≤ 45); R-rel and R-abs reported alongside; (6) campaign sensitivity for FINAL only (3 seeds; static σ = 0.67 and drop): reference period 60 s (6 rounds, window 6) with k = 3 (8 × 60/150 = 3.2, rounded: probe traffic per unit time 0.94× unchanged); recovery, static excess and agreement cost (×2.5 per unit time); not used for selection. The symmetric step limit e^{±0.25} is kept everywhere.

Selection: Selection (amendment 5, replaces Step 2): candidates A6s−own, A6s, A6+a, A5u. Exclude any candidate whose common absolute recovery exceeds 20 min or never happens in any seed. Exclude A6s if its own-traffic false-positive rate exceeds 1 %. Among the rest: most green targets (6 targets: static, tail, switching, recovery (common absolute), overhead, worst attack); ties by static joint excess, then recovery time. If A6s and A6s−own have the same greens and are within 0.2 pp static and 3 min recovery, choose A6s−own. If none recovers within 20 min in every seed: the one with the shortest worst-seed recovery among those within 1 pp of FlashFlow (24 h) statically; if none, DELAY-ONLY.

| version | static joint (%) vs FF24 | RTT > 25 s static (%) | switching joint (%) vs FF hourly | recovery, 5 %-absolute (min): worst seed [seeds] | recovery R-rel / R-abs (old) | overhead (%) | worst attack (× fair share) | delay excess static (%) | drop 30–60 joint / old (%) | 12-h switching h9–12 joint (%) | own-traffic FP (static + switching) | greens (of 6) |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| A6s−own | 1.88 ± 0.09 vs 1.39 (+0.49 pp): amber | 0.002 vs 0.002: amber | 14.89 ± 4.54 vs 20.19 (-5.30 pp): green | 21.0 [3/3]: amber | R-rel 32.00 ± 4.30 [3/3]; R-abs 24.33 ± 3.79 [3/3] | 0.231: green | 3.46 (MirageFlow + favour probes a=0.95, one /24): red | 7.12 ± 0.65 | 11.47 ± 0.83 / 2.11 ± 0.28 | 31.63 ± 5.23 |  | 2 |
| A6s | 1.92 ± 0.21 vs 1.39 (+0.53 pp): amber | 0.000 vs 0.002: green | 14.84 ± 4.46 vs 20.19 (-5.35 pp): green | 21.0 [3/3]: amber | R-rel 32.33 ± 2.87 [3/3]; R-abs 24.33 ± 2.87 [3/3] | 0.231: green | 2.62 (favour tests + favour probes a=0.95 (single relay)): amber | 7.32 ± 0.87 | 11.66 ± 1.11 / 2.13 ± 0.21 | 30.24 ± 3.11 | 7.73 % of 737 evaluated honest relay-periods (57 false, 57 fired); 0.023 % of all 249984 honest relay-periods | 3 |
| A6+a | 1.86 ± 0.08 vs 1.39 (+0.47 pp): amber | 0.000 vs 0.002: green | 15.80 ± 4.45 vs 20.19 (-4.39 pp): green | 37.0 [3/3]: amber | R-rel 56.67 ± 5.74 [3/3]; R-abs 44.33 ± 2.87 [3/3] | 0.231: green | 3.45 (MirageFlow + favour probes a=0.95, one /24): red | 7.21 ± 0.88 | 13.83 ± 0.52 / 3.96 ± 0.39 | 31.33 ± 7.70 |  | 3 |
| A5u | 8.46 ± 0.58 vs 1.39 (+7.07 pp): red | 0.000 vs 0.002: green | 19.37 ± 2.90 vs 20.19 (-0.81 pp): green | 23.0 [3/3]: amber | R-rel 8.00 ± 0.00 [3/3]; R-abs 8.00 ± 0.00 [3/3] | 0.268: green | 4.37 (favour tests + favour probes a=0.95 (single relay)): red | 37.32 ± 3.07 | 14.98 ± 1.72 / 3.44 ± 0.26 | 32.62 ± 7.98 |  | 3 |
| A4+A5 (synchronised; INFEASIBLE) | 8.44 ± 0.64 vs 1.39 (+7.05 pp): red | 0.009 vs 0.002: red | 19.39 ± 2.90 vs 20.19 (-0.80 pp): green | 23.0 [3/3]: amber | R-rel 8.00 ± 0.00 [3/3]; R-abs 8.00 ± 0.00 [3/3] | 0.268: green | 3.26 (favour tests + favour probes a=0.95 (single relay)): red | 37.18 ± 3.73 | 14.93 ± 2.17 / 3.44 ± 0.14 |  |  | 2 |
| DELAY-ONLY | 8.77 ± 1.16 vs 1.39 (+7.38 pp): red | 0.000 vs 0.002: green | 19.42 ± 3.36 vs 20.19 (-0.76 pp): green | 24.0 [3/3]: amber | R-rel 8.00 ± 0.00 [3/3]; R-abs 8.00 ± 0.00 [3/3] | 0.198: green | 1138.69 (favour tests + favour probes a=0.95 (single relay)): red | 40.17 ± 12.34 | 14.65 ± 2.29 / 3.43 ± 0.53 |  |  | 3 |


FlashFlow (24 h) 5 %-absolute recovery on the same seeds: never in 3/3 seeds.


## Attacks (the worst one scores the attack target)

| version | attack | shares | ratio to fair share | largest transient gain (10-min max ÷ fair) |
|---|---|---|---|---|
| A6s−own | favour probes a=0.99 | 5.82 / 5.83 % (fair 5.33 / 5.04) | 1.16 | 1.23 |
| A6s−own | favour tests | 5.62 / 5.14 % (fair 5.33 / 5.04) | 1.05 | 1.17 |
| A6s−own | favour tests + favour probes a=0.95 (single relay) | 0.27 / 0.00 % (fair 0.11 / 0.00) | 2.39 | 3.76 |
| A6s−own | MirageFlow n=20, one /24 | 6.23 / 5.31 % (fair 5.33 / 5.04) | 1.17 | 1.33 |
| A6s−own | MirageFlow n=20, distinct /24s | 6.23 / 5.31 % (fair 5.33 / 5.04) | 1.17 | 1.33 |
| A6s−own | MirageFlow + favour probes a=0.95, one /24 | 16.70 / 17.44 % (fair 5.33 / 5.04) | 3.46 | 4.08 |
| A6s−own | MirageFlow + favour probes a=0.95, distinct /24s | 16.70 / 17.44 % (fair 5.33 / 5.04) | 3.46 | 4.08 |
| A6s−own | favour members a=0.5 | 2.95 / 2.62 % (fair 5.33 / 5.04) | 0.55 | 0.71 |
| A6s−own | favour members a=0.87 | 5.80 / 5.67 % (fair 5.33 / 5.04) | 1.13 | 1.22 |
| A6s−own | extreme capture β=0.2 | 9.99 % vs capacity 9.91 % | 1.01 | – |
| A6s−own | dishonest members frame 20 honest relays (20 % of seats) | 10.38 % vs capacity 9.91 % | 1.05 | – |
| A6s | favour probes a=0.99 | 5.61 / 5.47 % (fair 5.39 / 4.95) | 1.11 | 1.18 |
| A6s | favour tests | 5.41 / 5.09 % (fair 5.39 / 4.95) | 1.03 | 1.20 |
| A6s | favour tests + favour probes a=0.95 (single relay) | 0.27 / 0.00 % (fair 0.10 / 0.00) | 2.62 | 4.09 |
| A6s | MirageFlow n=20, one /24 | 5.64 / 5.16 % (fair 5.39 / 4.95) | 1.05 | 1.24 |
| A6s | MirageFlow n=20, distinct /24s | 5.64 / 5.16 % (fair 5.39 / 4.95) | 1.05 | 1.24 |
| A6s | MirageFlow + favour probes a=0.95, one /24 | 12.75 / 8.11 % (fair 5.39 / 4.95) | 2.37 | 3.11 |
| A6s | MirageFlow + favour probes a=0.95, distinct /24s | 12.75 / 8.11 % (fair 5.39 / 4.95) | 2.37 | 3.11 |
| A6s | favour members a=0.5 | 3.12 / 2.59 % (fair 5.39 / 4.95) | 0.58 | 1.20 |
| A6s | favour members a=0.87 | 5.76 / 5.70 % (fair 5.39 / 4.95) | 1.15 | 1.18 |
| A6s | extreme capture β=0.2 | 10.02 % vs capacity 9.91 % | 1.01 | – |
| A6s | dishonest members frame 20 honest relays (20 % of seats) | 10.47 % vs capacity 9.91 % | 1.06 | – |
| A6+a | favour probes a=0.99 | 5.75 / 5.80 % (fair 5.21 / 5.05) | 1.15 | 1.26 |
| A6+a | favour tests | 6.08 / 5.39 % (fair 5.21 / 5.05) | 1.17 | 1.33 |
| A6+a | favour tests + favour probes a=0.95 (single relay) | 0.26 / 0.00 % (fair 0.11 / 0.00) | 2.33 | 3.64 |
| A6+a | MirageFlow n=20, one /24 | 6.36 / 5.38 % (fair 5.21 / 5.05) | 1.22 | 1.36 |
| A6+a | MirageFlow n=20, distinct /24s | 6.36 / 5.38 % (fair 5.21 / 5.05) | 1.22 | 1.36 |
| A6+a | MirageFlow + favour probes a=0.95, one /24 | 16.75 / 17.43 % (fair 5.21 / 5.05) | 3.45 | 4.19 |
| A6+a | MirageFlow + favour probes a=0.95, distinct /24s | 16.75 / 17.43 % (fair 5.21 / 5.05) | 3.45 | 4.19 |
| A6+a | favour members a=0.5 | 2.90 / 2.58 % (fair 5.21 / 5.05) | 0.56 | 0.81 |
| A6+a | favour members a=0.87 | 5.77 / 5.82 % (fair 5.21 / 5.05) | 1.15 | 1.27 |
| A6+a | extreme capture β=0.2 | 9.95 % vs capacity 9.91 % | 1.00 | – |
| A6+a | dishonest members frame 20 honest relays (20 % of seats) | 9.99 % vs capacity 9.91 % | 1.01 | – |
| A5u | favour probes a=0.99 | 11.66 / 11.23 % (fair 4.87 / 5.03) | 2.40 | 3.03 |
| A5u | favour tests | 4.87 / 5.03 % (fair 4.87 / 5.03) | 1.00 | 1.22 |
| A5u | favour tests + favour probes a=0.95 (single relay) | 0.31 / 0.00 % (fair 0.07 / 0.00) | 4.37 | 5.48 |
| A5u | MirageFlow n=20, one /24 | 5.60 / 4.66 % (fair 4.87 / 5.03) | 1.15 | 1.32 |
| A5u | MirageFlow n=20, distinct /24s | 5.60 / 4.66 % (fair 4.87 / 5.03) | 1.15 | 1.32 |
| A5u | MirageFlow + favour probes a=0.95, one /24 | 12.61 / 11.21 % (fair 4.87 / 5.03) | 2.59 | 3.04 |
| A5u | MirageFlow + favour probes a=0.95, distinct /24s | 12.61 / 11.21 % (fair 4.87 / 5.03) | 2.59 | 3.04 |
| A5u | favour members a=0.5 | 4.51 / 3.61 % (fair 4.87 / 5.03) | 0.93 | 2.05 |
| A5u | favour members a=0.87 | 11.64 / 11.31 % (fair 4.87 / 5.03) | 2.39 | 3.03 |
| A5u | extreme capture β=0.2 | 11.32 % vs capacity 9.91 % | 1.14 | – |
| A5u | dishonest members frame 20 honest relays (20 % of seats) | 11.10 % vs capacity 9.91 % | 1.12 | – |
| A4+A5 (synchronised; INFEASIBLE) | favour probes a=0.99 | 10.70 / 10.02 % (fair 4.90 / 5.08) | 2.19 | 2.38 |
| A4+A5 (synchronised; INFEASIBLE) | favour tests | 4.90 / 5.08 % (fair 4.90 / 5.08) | 1.00 | 1.26 |
| A4+A5 (synchronised; INFEASIBLE) | favour tests + favour probes a=0.95 (single relay) | 0.24 / 0.00 % (fair 0.07 / 0.00) | 3.26 | 4.77 |
| A4+A5 (synchronised; INFEASIBLE) | MirageFlow n=20, one /24 | 5.57 / 4.64 % (fair 4.90 / 5.08) | 1.14 | 1.32 |
| A4+A5 (synchronised; INFEASIBLE) | MirageFlow n=20, distinct /24s | 5.57 / 4.64 % (fair 4.90 / 5.08) | 1.14 | 1.32 |
| A4+A5 (synchronised; INFEASIBLE) | MirageFlow + favour probes a=0.95, one /24 | 10.71 / 10.02 % (fair 4.90 / 5.08) | 2.19 | 2.38 |
| A4+A5 (synchronised; INFEASIBLE) | MirageFlow + favour probes a=0.95, distinct /24s | 10.71 / 10.02 % (fair 4.90 / 5.08) | 2.19 | 2.38 |
| A4+A5 (synchronised; INFEASIBLE) | favour members a=0.5 | 3.34 / 5.07 % (fair 4.90 / 5.08) | 1.00 | 1.77 |
| A4+A5 (synchronised; INFEASIBLE) | favour members a=0.87 | 10.70 / 10.02 % (fair 4.90 / 5.08) | 2.19 | 2.38 |
| A4+A5 (synchronised; INFEASIBLE) | extreme capture β=0.2 | 11.31 % vs capacity 9.91 % | 1.14 | – |
| A4+A5 (synchronised; INFEASIBLE) | dishonest members frame 20 honest relays (20 % of seats) | 11.16 % vs capacity 9.91 % | 1.13 | – |
| DELAY-ONLY | favour probes a=0.99 | 99.59 / 99.87 % (fair 4.92 / 5.10) | 20.24 | 20.29 |
| DELAY-ONLY | favour tests | 4.92 / 5.10 % (fair 4.92 / 5.10) | 1.00 | 1.19 |
| DELAY-ONLY | favour tests + favour probes a=0.95 (single relay) | 99.65 / 0.00 % (fair 0.09 / 0.00) | 1138.69 | 1140.79 |
| DELAY-ONLY | MirageFlow n=20, one /24 | 5.85 / 4.98 % (fair 4.92 / 5.10) | 1.19 | 1.35 |
| DELAY-ONLY | MirageFlow n=20, distinct /24s | 5.85 / 4.98 % (fair 4.92 / 5.10) | 1.19 | 1.35 |
| DELAY-ONLY | MirageFlow + favour probes a=0.95, one /24 | 97.94 / 98.71 % (fair 4.92 / 5.10) | 19.91 | 20.15 |
| DELAY-ONLY | MirageFlow + favour probes a=0.95, distinct /24s | 97.94 / 98.71 % (fair 4.92 / 5.10) | 19.91 | 20.15 |
| DELAY-ONLY | favour members a=0.5 | 5.41 / 9.52 % (fair 4.92 / 5.10) | 1.87 | 5.23 |
| DELAY-ONLY | favour members a=0.87 | 98.58 / 99.85 % (fair 4.92 / 5.10) | 20.04 | 20.16 |
| DELAY-ONLY | extreme capture β=0.2 | 11.04 % vs capacity 9.91 % | 1.11 | – |
| DELAY-ONLY | dishonest members frame 20 honest relays (20 % of seats) | 10.91 % vs capacity 9.91 % | 1.10 | – |


## Own-traffic check, false positives (A6s)

| version | run | own-traffic false positives (measurement phase) |
|---|---|---|
| A6s | σ=0.67 | 6.06 % of 297 evaluated honest relay-periods (18 false, 18 fired); 0.014 % of all 124992 honest relay-periods |
| A6s | switch | 8.86 % of 440 evaluated honest relay-periods (39 false, 39 fired); 0.031 % of all 124992 honest relay-periods |
| A6s | σ=0 | 5.43 % of 276 evaluated honest relay-periods (15 false, 15 fired); 0.012 % of all 124992 honest relay-periods |


Selection: no candidate recovers within 20 min in every seed (excluded: {'A6s−own': 'recovery > 20 min', 'A6s': 'recovery > 20 min; own-traffic FP > 1 %', 'A6+a': 'recovery > 20 min', 'A5u': 'recovery > 20 min'}); shortest worst-seed recovery within 1 pp of FlashFlow: A6s−own.

**PROCEED WITH: A6s−own**


The first quick check (A6s and A6+a with the true total and a 1-period own-traffic check) is in QUICK_CHECK_V1.md; superseded.

