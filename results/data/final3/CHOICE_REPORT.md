# CHOICE of FINAL

Rule: Choice of FINAL (user, 2026-11-29 ~23:10 CT, pre-registered before the synctest-cc runs; replaces DR_adopt for this choice): candidates synctest-cc (chosen r), the reservation version synctest-rf (DF), FINAL-v1 (A6s−own). A synchronised candidate qualifies if, on report seeds: three-way attack ≤ 3× fair share under both cluster models ((i) one /24, (ii) distinct /24s); dishonest testers: accomplices ≤ 1.5× and honest relays' capacity-weighted mean loss ≤ 10 %; static and switching joint excess ≤ FINAL-v1 + 0.1 pp and worst-seed 5 %-absolute recovery ≤ FINAL-v1 + 2 min (3 seeds, window excluded); synctest-cc only: user throughput in the window within 5 % of outside it. Choose synctest-cc if it qualifies; else synctest-rf if it qualifies (its user-visible window cost reported prominently); else FINAL-v1, with the best synchronised candidate reported as an evaluated defence. Then the registered simplification rule (S_simplify) on the chosen FINAL, and F1/F2 (10 seeds) rerun if anything is dropped or FINAL changed; then the campaign for the chosen FINAL (cached runs reused where identical).

Rule: synctest-cc (user, 2026-11-29 ~23:10 CT, pre-registered before its runs): the feasible two-half-round window with k = 7 testers assigned in proportion to remaining capacity (as DF), but no user throttling: honest relays carry test traffic at the lowest priority (users first), so the test reads spare capacity s = c − y and users see no test load (the model's strict priority is idealised); an attacker may prioritise tests, dropping its users (s up to its whole share; window load c at its relays). ĉ_u = median over the 7 testers of [s + min(ŷ_u, r/(1 − r)·s)], ŷ_u from the public lists (K̂ scale); retest cap kept; probes, committee, learner unchanged. r ∈ {0.5, 0.6}: take 0.5 unless its static or switching joint excess (window excluded, 3 seeds) is more than 0.1 pp worse than 0.6's. Run on the DF tests for both r. User throughput in the window: users' carried traffic in the window round ÷ its mean over the previous 60 rounds (static σ = 0.67, window forced at 7 h).


r for synctest-cc: **synctest-cc r=0.5** (0.5 static 74.79 / switching 110.29; 0.6 75.41 / 111.72).

| candidate | three-way (i) / (ii) (× fair) | probes + tests, no co-res. (×) | MirageFlow alone (×) | dishonest testers: accomplices (×) / honest loss (%) / losing > 10 % (%) | static joint (%) vs FINAL-v1 | switching joint (%) | recovery worst (min), window excl. / literal | user throughput in window ÷ outside | qualifies |
|---|---|---|---|---|---|---|---|---|---|
| synctest-rf | 2.26 / 2.26 | 1.38 | 1.07 | 1.05 / 7.02 / 15.7 | 2.91 (+1.03) | 12.71 (+0.30) | 36.0 / 41.0 (FINAL-v1 19.0) | 0.355 | no |
| synctest-cc r=0.5 (chosen r) | 3.50 / 3.50 | 3.22 | 0.73 | 1.02 / 5.98 / 14.1 | 74.79 (+72.92) | 110.29 (+97.88) | never (some seed) / never (some seed) (FINAL-v1 19.0) | 1.001 | no |
| synctest-cc r=0.6 | 3.48 / 3.48 | 3.33 | 0.56 | 1.02 / 7.85 / 16.7 | 75.41 (+73.54) | 111.72 (+99.31) | never (some seed) / never (some seed) (FINAL-v1 19.0) | 0.999 | no |


> **synctest-rf's window throttles users to r = 25 % of capacity for 10 s a day (DF_REPORT.md: window cost).**


**FINAL = FINAL-v1** (best synchronised candidate, reported as an evaluated defence: synctest-rf)


`{'probe_timing': 'lifetime', 'committee_probe': True, 'cp_budget': 1000, 'committee_size': 100, 'ref_theta_guard': 0.25, 'ref_theta_middle': 0.25, 'aggregate_rule': 'median', 'ref_period': 15, 'loss': 'logutil', 'eta': 1.0, 'mom_k': 8, 'rho_floor': 0.02, 'probe_size': 0.003399604743083004, 'guard_period': 360, 'guard_warm': 2160, 'guard_rule': 'avg_ref', 'cover_r': 15, 'ref_clip': True, 'share_floor': True, 'reading': 'anchored', 'pm_E': 6, 'pm_leg_only': True, 'an_hot_q': 0.0158815, 'an_simple': True, 'an_ot_thr': 0.9, 'an_ot_min': 300.0, 'an_rmax': 5.0, 'an_retest_lo': 150, 'an_retest_hi': 210, 'an_khat': True, 'an_ot_win': 4, 'an_ot_minc': 3, 'an_fp_from': 2160, 'an_ot_check': False}`

