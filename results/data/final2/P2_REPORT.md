# P2: starvation fix (tuning seeds; 12-h hourly switching after the 6-h warm-up; hours counted from the end of the warm-up)

Rule (pre-registered): Readers-only median + coverage with r ∈ {9, 15} (12-h hourly switching after the warm-up, and extreme unprojected capture β = 0.2; tuning seeds). Choose the smaller r whose hours 9-12 excess (old metric) is within 1 pp of its hours 3-6 excess and whose capture is no worse than the same version without the fix (P1 choice; stands in for D6 on these seeds) by more than 0.5 pp; else the r with the lower hours 9-12 excess.

**Choice: r = 15** — neither r meets both conditions; fallback: lower hours 9–12 excess -> r = 15.

| arm | 0–3 h, old (%) | 3–6 h, old (%) | 6–9 h, old (%) | 9–12 h, old (%) | 0–3 h, joint (%) | 3–6 h, joint (%) | 6–9 h, joint (%) | 9–12 h, joint (%) | starved relays h9–12 | optimal share on starved (%) | extreme capture β=0.2 (%) | probe share sim (%) |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| no fix | 4.59 ± 0.23 | 5.86 ± 0.69 | 7.14 ± 2.62 | 10.14 ± 1.70 | 7.49 ± 1.66 | 11.70 ± 3.53 | 14.29 ± 5.70 | 17.77 ± 1.70 | 59.3 ± 14.1 | 9.5 ± 1.4 | 10.54 ± 0.59 | 0.174 ± 0.008 |
| readers-only + coverage r = 9 | 4.05 ± 0.68 | 5.11 ± 0.90 | 5.72 ± 1.29 | 7.93 ± 1.53 | 6.71 ± 1.87 | 10.37 ± 3.27 | 12.18 ± 4.70 | 14.98 ± 1.87 | 28.0 ± 8.6 | 4.6 ± 2.8 | 10.57 ± 0.89 | 0.180 ± 0.013 |
| readers-only + coverage r = 15 | 4.06 ± 0.69 | 5.10 ± 0.97 | 5.77 ± 1.21 | 7.84 ± 1.41 | 6.71 ± 1.87 | 10.37 ± 3.40 | 12.20 ± 4.60 | 14.81 ± 1.48 | 27.7 ± 13.7 | 4.3 ± 3.4 | 10.57 ± 0.74 | 0.180 ± 0.012 |
