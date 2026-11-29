# C3: FlashFlow sensitivity (own guards, 10 seeds)

Each relay is re-measured once per period at its own offset (true capacity × LN(0.056)); the latest measurements are published every hour and guards re-drawn then. The F1/F2 FlashFlow arm re-measured every relay at once every 24 h.

| FlashFlow re-measurement | static σ=0.67 joint / old (%) | RTT > 25 s static (%) | drop 30–60 min joint / old (%) | recovery joint (min) [seeds] | recovery old (min) [seeds] | switching aligned joint / old (%) |
|---|---|---|---|---|---|---|
| every 1 h, staggered (published hourly) | 1.40 ± 0.02 / 1.40 ± 0.02 | 0.07 ± 0.07 | 46.60 ± 1.70 / 35.96 ± 1.40 | – [0/10] | – [0/10] | 20.12 ± 1.68 / 18.22 ± 1.40 |
| every 4 h, staggered (published hourly) | 1.41 ± 0.04 / 1.41 ± 0.04 | 0.00 ± 0.00 | 58.77 ± 1.34 / 45.35 ± 0.93 | – [0/10] | – [0/10] | 22.70 ± 1.51 / 20.70 ± 1.47 |
| every 24 h, staggered (published hourly) | 1.43 ± 0.03 / 1.43 ± 0.03 | 0.08 ± 0.12 | 61.80 ± 0.70 / 47.31 ± 0.49 | – [0/10] | – [0/10] | 23.82 ± 1.71 / 21.56 ± 1.71 |

