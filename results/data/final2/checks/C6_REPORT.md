# C6: committee eligibility (tuning seeds)

Rule: Eligibility: seats only for choosers whose expected client circuits to a typical successor per period (N × chooser share × 15 rounds × Σπ̄²) are at least their probe circuits to it (k × q_eff(Σπ̄²), q_eff including coverage r/100); fall back to all choosers if none is eligible. Adopt if, on tuning seeds, the smallest-seat-decile A3 probe:client ratio falls below 1 without raising static σ = 0.67 or drop excess (old metric) by more than 0.2 pp or extreme-capture (β = 0.2) share by more than 0.5 pp.

**REJECT.**

| arm | static σ=0.67 old / joint (%) | drop old / joint (%) | extreme capture β=0.2 (%) | A3 probe:client ratio, median member | smallest seat-decile members |
|---|---|---|---|---|---|
| final | 1.40 ± 0.05 / 1.41 ± 0.08 | 2.36 ± 0.09 / 12.05 ± 0.76 | 10.62 ± 0.77 | 4.638 | 19.048 |
| final + eligibility | 1.33 ± 0.06 / 1.35 ± 0.11 | 2.33 ± 0.12 / 11.93 ± 0.51 | 10.57 ± 0.57 | 3.532 | 5.079 |


The simulator's client population is scaled (20,000 clients for 654 relays), so per-pair circuit counts are smaller than on the real network; A4 gives the real-network byte ratio for the final version.
