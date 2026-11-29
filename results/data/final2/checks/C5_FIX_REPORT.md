# C5 fix: share floor (tuning seeds)

Rule: Only if C5_explain holds: test the share floor (π̄(u) ≥ e^{-θ_p} × its share at the last update where ≥ ⌈r/2⌉ members read it). Adopt if, on tuning seeds, it lowers the interval regret (static σ = 0.67, middle, 1 h, comparator ≥ 0.01 % of capacity) AND the 12-h drift (hours 9–12 minus hours 3–6, old metric) without raising static σ = 0.67 or drop excess (old metric) by more than 0.2 pp.

**ADOPT.**

| arm | interval regret (static, middle, 1 h) | 12-h drift (pp, h9–12 minus h3–6) | static σ=0.67 old / joint (%) | drop old / joint (%) |
|---|---|---|---|---|
| final | 0.196 | 2.87 ± 2.09 | 1.40 ± 0.05 / 1.41 ± 0.08 | 2.36 ± 0.09 / 12.05 ± 0.76 |
| final + share floor | 0.167 | 2.81 ± 1.96 | 1.40 ± 0.04 / 1.41 ± 0.07 | 2.36 ± 0.09 / 12.08 ± 0.76 |

