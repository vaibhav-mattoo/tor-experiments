# FINAL VERSION (Phase 1)

`ours_c1` + `{'probe_timing': 'lifetime', 'committee_probe': True, 'cp_budget': 1000, 'committee_size': 100, 'ref_theta_guard': 0.25, 'ref_theta_middle': 0.25, 'aggregate_rule': 'median', 'ref_period': 15, 'loss': 'logutil', 'eta': 1.0, 'mom_k': 8, 'rho_floor': 0.02, 'probe_size': 0.003399604743083004, 'guard_period': 360, 'guard_warm': 2160, 'guard_rule': 'avg_ref', 'cover_r': 15, 'ref_clip': True}`

- P1 guard weights: {'guard_rule': 'avg_ref'} — no learner passes; fallback: lowest joint excess with RTT > 25 s ≤ 2 %: current rule (averaged middle reference)
- P2 starvation fix: r = 15 — neither r meets both conditions; fallback: lower hours 9–12 excess -> r = 15
- P3 validity rule: on — static 1.40 vs 1.40, drop 2.36 vs 2.36 (old metric) -> adopt
- P4 step size: η = 1.0 — η = 0.5 not at least as good on both -> keep η = 1
- Oracle gap: At σ = 0.67: current rule 2.04 %, oracle 5.08 %, FlashFlow 1.39 %, chosen 2.04 % joint excess. Of the current rule's gap to FlashFlow (+0.65 pp), the oracle guard rule closes -3.04 pp; the remaining +3.69 pp is not the guard rule (it is the middle/exit routing given capacity-proportional guards).
