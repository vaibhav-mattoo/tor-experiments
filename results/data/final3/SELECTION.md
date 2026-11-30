# SELECTION (final round, part 2)

Rule: Selection (amendment 5, replaces Step 2): candidates A6s−own, A6s, A6+a, A5u. Exclude any candidate whose common absolute recovery exceeds 20 min or never happens in any seed. Exclude A6s if its own-traffic false-positive rate exceeds 1 %. Among the rest: most green targets (6 targets: static, tail, switching, recovery (common absolute), overhead, worst attack); ties by static joint excess, then recovery time. If A6s and A6s−own have the same greens and are within 0.2 pp static and 3 min recovery, choose A6s−own. If none recovers within 20 min in every seed: the one with the shortest worst-seed recovery among those within 1 pp of FlashFlow (24 h) statically; if none, DELAY-ONLY.

Quick-check greens: {'A6s−own': 2, 'A6s': 3, 'A6+a': 3, 'A5u': 3, 'A4+A5 (synchronised; INFEASIBLE)': 2, 'DELAY-ONLY': 3}

**FINAL = A6s−own** — no candidate recovers within 20 min in every seed (excluded: {'A6s−own': 'recovery > 20 min', 'A6s': 'recovery > 20 min; own-traffic FP > 1 %', 'A6+a': 'recovery > 20 min', 'A5u': 'recovery > 20 min'}); shortest worst-seed recovery within 1 pp of FlashFlow: A6s−own

`{'probe_timing': 'lifetime', 'committee_probe': True, 'cp_budget': 1000, 'committee_size': 100, 'ref_theta_guard': 0.25, 'ref_theta_middle': 0.25, 'aggregate_rule': 'median', 'ref_period': 15, 'loss': 'logutil', 'eta': 1.0, 'mom_k': 8, 'rho_floor': 0.02, 'probe_size': 0.003399604743083004, 'guard_period': 360, 'guard_warm': 2160, 'guard_rule': 'avg_ref', 'cover_r': 15, 'ref_clip': True, 'share_floor': True, 'reading': 'anchored', 'pm_E': 6, 'pm_leg_only': True, 'an_hot_q': 0.0158815, 'an_simple': True, 'an_ot_thr': 0.9, 'an_ot_min': 300.0, 'an_rmax': 5.0, 'an_retest_lo': 150, 'an_retest_hi': 210, 'an_khat': True, 'an_ot_win': 4, 'an_ot_minc': 3, 'an_fp_from': 2160, 'an_ot_check': False}`

DELAY-ONLY = `{'probe_timing': 'lifetime', 'committee_probe': True, 'cp_budget': 1000, 'committee_size': 100, 'ref_theta_guard': 0.25, 'ref_theta_middle': 0.25, 'aggregate_rule': 'median', 'ref_period': 15, 'loss': 'logutil', 'eta': 0.5, 'mom_k': 8, 'rho_floor': 0.02, 'probe_size': 0.003399604743083004, 'guard_period': 360, 'guard_warm': 2160, 'guard_rule': 'avg_ref', 'cover_r': 15, 'ref_clip': True, 'share_floor': True, 'reading': 'pathmin', 'pm_E': 6, 'pm_leg_only': True, 'logdelay': True}`


Earlier selection (A4 + synchronised A5 cap; infeasible) is superseded; its Phase-B runs are kept as the fallback.

