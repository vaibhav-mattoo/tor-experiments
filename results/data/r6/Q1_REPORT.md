# Q1: leg-only confirmation (fresh report seeds 3010–3019)

Rule (pre-registered): Report seeds 3010–3019, static σ = 0.67 and drop, leg-only (pm_leg_only) vs the spec version (whole path). Adopt leg-only if it recovers (old metric; 1-min excess within 1.5× its mean over the 30 min before the drop, staying there) in ≥ 9/10 seeds AND its static joint excess (hours 6–8) ≤ the spec version's + 0.2 pp. Otherwise keep the spec version.

| version | static σ=0.67 joint (%) | p90 RTT (s) | RTT > 25 s (%) | static old (%) | drop 30–60 min joint / old (%) | recovery joint (min) [seeds] | recovery old (min) [seeds] |
|---|---|---|---|---|---|---|---|
| leg-only | 3.12 ± 0.04 | 0.304 ± 0.000 | 0.00 ± 0.00 | 3.11 ± 0.04 | 11.41 ± 0.45 / 1.62 ± 0.01 | – [0/10] | 14.50 ± 0.77 [10/10] |
| spec (whole path) | 3.37 ± 0.22 | 0.308 ± 0.004 | 0.00 ± 0.00 | 3.32 ± 0.18 | 25.13 ± 1.58 / 14.53 ± 1.61 | – [0/10] | – [0/10] |


Leg-only recovers in 10/10 seeds; static joint 3.12 % vs spec 3.37 % (+0.2 pp = 3.57 %). **Decision: adopt leg-only.**

