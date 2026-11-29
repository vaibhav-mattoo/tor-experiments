# Q0: w(ρ) source (final version, tuning seeds 1000–1002)

Rule (pre-registered): (Added 2026-11-29, before Q0 ran; shadow/results/w_fit.json arrived after Q1–Q3.) Q0 runs after Q4 on the FINAL version (Q1 + Q3 decisions), tuning seeds 1000–1002: static σ = 0.67 (hours 6–8) and drop (30–60 min after), r5 fit vs Shadow's fit (w_rho = util, w_s = q_s). If the mean static excess or the mean drop excess moves by more than 0.2 pp on either metric (joint or old), F1 and F2 of the final version are rerun with Shadow's fit on report seeds (Ours, and the baselines' latency reruns, since baseline excess does not depend on w) and those numbers replace Q4's F1/F2; otherwise Q4's numbers stand and the difference is noted.

Version: `{'probe_timing': 'lifetime', 'committee_probe': True, 'cp_budget': 1000, 'committee_size': 100, 'ref_theta_guard': 0.25, 'ref_theta_middle': 0.25, 'aggregate_rule': 'median', 'ref_period': 15, 'loss': 'logutil', 'eta': 1.0, 'mom_k': 8, 'rho_floor': 0.02, 'probe_size': 0.003399604743083004, 'guard_period': 360, 'guard_warm': 2160, 'guard_rule': 'avg_ref', 'cover_r': 15, 'ref_clip': True, 'share_floor': True, 'reading': 'pathmin', 'pm_E': 6, 'pm_leg_only': True}`

| w(ρ) | drop 30–60 min joint (%) | static σ=0.67 joint / old (%) | p90 RTT (s) | RTT > 25 s (%) | drop 30–60 min old (%) | recovery old (min) [seeds] |
|---|---|---|---|---|---|---|
| r5 fit | 11.38 ± 2.03 | 3.10 ± 0.18 / 3.09 ± 0.14 | 0.304 ± 0.000 | 0.00 ± 0.00 | 1.62 ± 0.01 | 15.00 ± 0.00 [3/3] |
| Shadow fit | 13.19 ± 3.39 | 7.47 ± 0.96 / 7.41 ± 0.74 | 0.318 ± 0.016 | 0.00 ± 0.00 | 2.52 ± 0.07 | 10.00 ± 0.00 [3/3] |


Change, Shadow fit − r5 fit (pp): static joint +4.37, static old +4.32, drop joint +1.81, drop old +0.91

**Decision: rerun F1 and F2 with Shadow’s fit (a change exceeds 0.2 pp).**

