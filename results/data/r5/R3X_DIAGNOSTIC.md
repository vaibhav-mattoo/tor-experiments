# R3 diagnostic (tuning seeds; NOT a design change, not pre-registered)

The spec inverts the excess over the path minimum directly, ρ̂ = w⁻¹(q̂); but w(ρ) includes the low-load floor w(0) ≈ 5.4 ms, so every relay whose excess over its minimum is below 5.4 ms reads ρ̂ = 0 → 0.02. This compares the inversion with the floor added back.

| arm | static σ=0.67 joint / old (%) | drop 30–60 old (%) | recovery old (min) [seeds] |
|---|---|---|---|
| pathmin E = 6 h (spec: w⁻¹(q̂)) | 3.28 ± 1.14 / 3.24 ± 0.97 | 14.06 ± 3.70 | – [0/3] |
| pathmin E = 6 h, w⁻¹(q̂ + w(0)) | 2.91 ± 1.12 / 2.86 ± 0.91 | 16.24 ± 6.64 | – [0/3] |
| pathmin E = 6 h, middle probes time only the member→u leg | 3.10 ± 0.18 / 3.09 ± 0.14 | 1.62 ± 0.01 | 15.00 ± 0.00 [3/3] |

