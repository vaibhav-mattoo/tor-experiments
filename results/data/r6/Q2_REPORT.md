# Q2: favour-probes threshold (Q1 version, report seeds 3000–3004; hours 6–8)

Rule: Report only (Q1 version, report seeds 3000–3004): favour probes, catch rate a ∈ {0.8, 0.85, 0.9, 0.95, 0.99} × false-alarm rate {0.01, 0.1}, plus the passive attacker (fair share) on the same seeds. Attacker middle/exit share and joint excess over hours 6–8. a* (per false-alarm rate) = the smallest a in the grid at which the attacker's mean middle share OR mean exit share exceeds 2× its share in the same position under the passive attacker.

| false-alarm rate | catch rate a | middle share (%) | exit share (%) | excess, joint (%) | > 2× fair share |
|---|---|---|---|---|---|
| 0.01 | 0.8 | 6.09 ± 0.24 | 5.04 ± 0.74 | 4.31 ± 0.84 | no |
| 0.01 | 0.85 | 7.17 ± 0.35 | 14.65 ± 4.49 | 38.63 ± 20.08 | yes |
| 0.01 | 0.9 | 13.51 ± 6.44 | 42.54 ± 8.52 | 276.84 ± 114.22 | yes |
| 0.01 | 0.95 | 40.24 ± 4.58 | 44.64 ± 4.81 | 470.48 ± 86.08 | yes |
| 0.01 | 0.99 | 60.11 ± 6.42 | 51.59 ± 6.83 | 870.53 ± 250.69 | yes |
| 0.1 | 0.8 | 6.04 ± 0.30 | 5.03 ± 0.76 | 4.13 ± 0.63 | no |
| 0.1 | 0.85 | 7.02 ± 0.78 | 14.55 ± 3.85 | 37.41 ± 23.56 | yes |
| 0.1 | 0.9 | 12.27 ± 6.58 | 43.36 ± 8.78 | 253.07 ± 33.27 | yes |
| 0.1 | 0.95 | 40.55 ± 6.00 | 44.39 ± 5.32 | 469.84 ± 84.17 | yes |
| 0.1 | 0.99 | 59.71 ± 6.05 | 51.52 ± 7.32 | 851.48 ± 228.97 | yes |
| – | passive (fair share) | 4.84 ± 0.54 | 4.97 ± 0.28 | 3.12 ± 0.08 |  |


false-alarm 0.01: a* = 0.85; false-alarm 0.1: a* = 0.85 (fair share: middle 4.84 %, exit 4.97 %).

