# S: simplification rule on FINAL

Rule: Simplification rule (user, 2026-11-29 ~22:50 CT, pre-registered before running), applied to FINAL (A6s−own, or A6s−own + synctest-rf if DF adopted it): ablate one at a time (3 report seeds 3000–3002; static σ = 0.67, aligned switching, drop, the three-way attack MirageFlow n = 20 + favour probes a = 0.95 + favour tests, favour probes a = 0.99, passive for the fair share) (a) the coordinate cap on the probe baseline (pm_cap: b = min(6-h running minimum, coordinate-predicted RTT × e^0.6) → running minimum only), (b) median-of-means (mom_k 8 → 1), (c) the separate floor (share_floor off; the readers-only median already keeps the share of relays read by fewer than ⌈r/2⌉ members, which is the merged rule), (d) coverage (cover_r off; also removes the floor and the keep-share rule). Drop from FINAL every piece whose removal changes static and switching joint excess by ≤ 0.1 pp (absolute, vs FINAL on the same seeds), worst-seed 5 %-absolute recovery by ≤ 1 min, and no attack ratio (max over middle/exit of share ÷ the variant's passive share) by more than 0.1×. If anything is dropped: F1/F2 (10 report seeds) rerun for the simplified FINAL, both versions reported; the other campaign tables stay on the version they were run with.

FINAL here = `{'probe_timing': 'lifetime', 'committee_probe': True, 'cp_budget': 1000, 'committee_size': 100, 'ref_theta_guard': 0.25, 'ref_theta_middle': 0.25, 'aggregate_rule': 'median', 'ref_period': 15, 'loss': 'logutil', 'eta': 1.0, 'mom_k': 8, 'rho_floor': 0.02, 'probe_size': 0.003399604743083004, 'guard_period': 360, 'guard_warm': 2160, 'guard_rule': 'avg_ref', 'cover_r': 15, 'ref_clip': True, 'share_floor': True, 'reading': 'anchored', 'pm_E': 6, 'pm_leg_only': True, 'an_hot_q': 0.0158815, 'an_simple': True, 'an_ot_thr': 0.9, 'an_ot_min': 300.0, 'an_rmax': 5.0, 'an_retest_lo': 150, 'an_retest_hi': 210, 'an_khat': True, 'an_ot_win': 4, 'an_ot_minc': 3, 'an_fp_from': 2160, 'an_ot_check': False}`


## Ablations (3 seeds; change vs FINAL in brackets)

| version | static σ=0.67 joint (%) | switching joint (%) | recovery worst seed (min) [per seed] | three-way (× fair) | favour probes a=0.99 (× fair) | drop? |
|---|---|---|---|---|---|---|
| FINAL | 1.87 (+0.00) | 12.41 (+0.00) | 19.0 (+0.0) [18.0, 18.0, 19.0] | 12.54 (+0.00) | 1.07 (+0.00) | – |
| − coordinate cap on the probe baseline | 5.63 (+3.76) | 17.63 (+5.22) | inf (+inf) [nan, nan, nan] | 12.72 (+0.18) | 1.06 (-0.01) | keep |
| − median-of-means (k = 1) | 1.48 (-0.39) | 11.26 (-1.15) | 23.0 (+4.0) [22.0, 23.0, 21.0] | 12.58 (+0.04) | 1.09 (+0.02) | keep |
| − separate floor (merged into keep-share) | 1.88 (+0.01) | 12.58 (+0.17) | 18.0 (-1.0) [18.0, 18.0, 18.0] | 12.55 (+0.01) | 1.07 (+0.00) | keep |
| − coverage | 3.70 (+1.83) | 14.02 (+1.61) | 34.0 (+15.0) [31.0, 34.0, 31.0] | 12.24 (-0.30) | 1.09 (+0.02) | keep |



**Dropped: nothing**

