# A6b: A6 with the gate (a) and/or multiplicative decrease (b) (tuning seeds; central curve)

Rule (pre-registered after the pilot): Added 2026-11-29 AFTER the pilot showed A6's recovery failure (designed in response to it; user instruction), before any A6/A6b Phase-A run. A6b = A6 with two fixes, each also run alone: (a) gate: if the committee's median probe reading exceeds w(0.85), ρ̂ = max(ŷ/ĉ, w⁻¹(q̂)) for that relay in that period, otherwise ρ̂ = ŷ/ĉ (key an_gate); (b) multiplicative decrease: while a relay is hot, ĉ ← ĉ·e^{−0.25} each period (replacing ĉ ← ŷ/0.85); ĉ rises only through a test; the 30-min retest is scheduled after the first hot period (key an_mdec = 0.25). Arms: A6+a, A6+b, A6+a+b; same tests and tuning seeds as A6; same adopt rule as A6 (with R-abs recovery). Among passing arms, the one with the lowest static σ = 0.67 joint excess.

Deviation (user-approved after the pilot): User-approved deviation made after the pilot (2026-11-29): recovery is reported under both R-rel (registered: smoothed excess stays within 1.5× the 30-min pre-drop mean) and R-abs (within max(1.5× pre-drop, pre-drop + 2 pp)) for every scheme on both metrics. The adopt rules of A6 and A6b use R-abs (old metric, all seeds), applied equally to every scheme; R-rel is reported alongside. A1–A5 rules are unchanged.

| version | test | joint (%) | RTT > 25 s (%) | delay (%) | old (%) | FlashFlow 24 h joint (%) | recovery old | recovery joint |
|---|---|---|---|---|---|---|---|---|
| A6+a (gate) | static σ=0 | 1.82 ± 0.06 | 0.000 ± 0.000 | 6.65 ± 0.80 | 1.82 ± 0.06 | 1.39 ± 0.09 |  |  |
| A6+a (gate) | static σ=0.67 | 1.81 ± 0.07 | 0.000 ± 0.000 | 6.77 ± 0.67 | 1.80 ± 0.07 | 1.39 ± 0.09 |  |  |
| A6+a (gate) | aligned switching | 15.62 ± 4.64 |  | 115.72 ± 39.77 | 12.77 ± 2.92 |  |  |  |
| A6+a (gate) | drop | 30–60 14.13 ± 1.33; pre 1.81 ± 0.06 |  |  | 30–60 4.08 ± 0.30; pre 1.80 ± 0.05 |  | R-rel 58.67 ± 2.87 [3/3]; R-abs 45.67 ± 1.43 [3/3] | R-rel – [0/3]; R-abs – [0/3] |
| A6+a (gate) | 12-h switching | h0–3 16.02 ± 4.67; h9–12 31.74 ± 7.40 |  |  | h0–3 12.98 ± 3.32; h9–12 23.09 ± 6.47 |  |  |  |
| A6+b (multiplicative decrease) | static σ=0 | 1.83 ± 0.12 | 0.000 ± 0.000 | 6.49 ± 0.61 | 1.83 ± 0.12 | 1.39 ± 0.09 |  |  |
| A6+b (multiplicative decrease) | static σ=0.67 | 6.46 ± 4.29 | 0.070 ± 0.303 | 18.55 ± 16.52 | 6.46 ± 4.30 | 1.39 ± 0.09 |  |  |
| A6+b (multiplicative decrease) | aligned switching | 21.15 ± 6.08 |  | 184.77 ± 79.77 | 17.25 ± 4.27 |  |  |  |
| A6+b (multiplicative decrease) | drop | 30–60 33.51 ± 19.68; pre 6.64 ± 4.42 |  |  | 30–60 19.86 ± 13.52; pre 6.64 ± 4.43 |  | R-rel – [0/3]; R-abs – [0/3] | R-rel – [0/3]; R-abs – [0/3] |
| A6+b (multiplicative decrease) | 12-h switching | h0–3 21.28 ± 6.71; h9–12 56.63 ± 25.12 |  |  | h0–3 17.08 ± 4.89; h9–12 44.81 ± 23.45 |  |  |  |
| A6+a+b | static σ=0 | 1.90 ± 0.07 | 0.000 ± 0.000 | 6.74 ± 0.71 | 1.90 ± 0.07 | 1.39 ± 0.09 |  |  |
| A6+a+b | static σ=0.67 | 6.35 ± 3.96 | 0.000 ± 0.000 | 17.91 ± 11.11 | 6.35 ± 3.97 | 1.39 ± 0.09 |  |  |
| A6+a+b | aligned switching | 20.99 ± 7.40 |  | 182.00 ± 88.77 | 17.13 ± 5.46 |  |  |  |
| A6+a+b | drop | 30–60 33.78 ± 15.40; pre 6.51 ± 4.15 |  |  | 30–60 20.15 ± 9.62; pre 6.50 ± 4.16 |  | R-rel – [0/3]; R-abs – [0/3] | R-rel – [0/3]; R-abs – [0/3] |
| A6+a+b | 12-h switching | h0–3 21.22 ± 7.95; h9–12 54.96 ± 23.77 |  |  | h0–3 17.03 ± 5.70; h9–12 43.25 ± 20.49 |  |  |  |
| A4 choice (delay-only) | static σ=0 | 5.78 ± 1.18 | 0.000 ± 0.000 | 14.98 ± 4.17 | 5.78 ± 1.18 | 1.39 ± 0.09 |  |  |
| A4 choice (delay-only) | static σ=0.67 | 8.77 ± 1.16 | 0.000 ± 0.000 | 40.17 ± 12.34 | 8.72 ± 0.99 | 1.39 ± 0.09 |  |  |
| A4 choice (delay-only) | aligned switching | 19.42 ± 3.36 |  | 137.52 ± 26.76 | 15.42 ± 1.71 |  |  |  |
| A4 choice (delay-only) | drop | 30–60 14.65 ± 2.29; pre 8.88 ± 1.03 |  |  | 30–60 3.43 ± 0.53; pre 8.82 ± 0.88 |  | R-rel 8.00 ± 0.00 [3/3]; R-abs 8.00 ± 0.00 [3/3] | R-rel 57.00 [1/3]; R-abs 57.00 [1/3] |
| A4 choice (delay-only) | 12-h switching | h0–3 20.13 ± 3.56; h9–12 34.82 ± 8.39 |  |  | h0–3 16.00 ± 1.88; h9–12 24.66 ± 7.23 |  |  |  |


## Attacks

| version | attack | middle (%) | exit (%) | ratio to passive mid / exit | ≤ 2.5× |
|---|---|---|---|---|---|
| A6+a (gate) | favour probes a=0.99 | 5.91 ± 1.65 | 5.93 ± 1.11 | 1.12 / 1.17 | yes |
| A6+a (gate) | favour tests | 5.93 ± 1.09 | 5.34 ± 0.39 | 1.12 / 1.06 | yes |
| A6+a (gate) | MirageFlow n=20 | 6.13 ± 0.98 | 5.18 ± 0.38 | 1.16 / 1.02 | yes |
| A6+a (gate) | MirageFlow + favour probes a=0.95 | 22.54 ± 10.32 | 25.89 ± 8.67 | 4.27 / 5.12 | NO |
| A6+a (gate) | extreme capture β=0.2 | accomplices' share 9.88 ± 1.07 |  | 1.00 (vs capacity 9.91 %) | yes |
| A6+a (gate) | passive (fair share) | 5.28 ± 0.85 | 5.06 ± 0.68 |  |  |
| A6+b (multiplicative decrease) | favour probes a=0.99 | 6.44 ± 2.32 | 5.94 ± 0.19 | 1.22 / 1.19 | yes |
| A6+b (multiplicative decrease) | favour tests | 5.14 ± 2.31 | 4.81 ± 0.25 | 0.97 / 0.96 | yes |
| A6+b (multiplicative decrease) | MirageFlow n=20 | 3.57 ± 1.30 | 3.05 ± 2.20 | 0.68 / 0.61 | yes |
| A6+b (multiplicative decrease) | MirageFlow + favour probes a=0.95 | 22.63 ± 10.19 | 25.61 ± 7.87 | 4.29 / 5.11 | NO |
| A6+b (multiplicative decrease) | extreme capture β=0.2 | accomplices' share 9.49 ± 1.89 |  | 0.96 (vs capacity 9.91 %) | yes |
| A6+b (multiplicative decrease) | passive (fair share) | 5.27 ± 2.44 | 5.01 ± 0.60 |  |  |
| A6+a+b | favour probes a=0.99 | 6.48 ± 2.36 | 6.12 ± 0.68 | 1.25 / 1.23 | yes |
| A6+a+b | favour tests | 5.44 ± 1.40 | 5.19 ± 0.38 | 1.05 / 1.04 | yes |
| A6+a+b | MirageFlow n=20 | 4.10 ± 1.42 | 4.62 ± 1.05 | 0.79 / 0.92 | yes |
| A6+a+b | MirageFlow + favour probes a=0.95 | 22.63 ± 10.00 | 26.10 ± 11.98 | 4.35 / 5.22 | NO |
| A6+a+b | extreme capture β=0.2 | accomplices' share 9.45 ± 1.96 |  | 0.95 (vs capacity 9.91 %) | yes |
| A6+a+b | passive (fair share) | 5.20 ± 2.09 | 5.00 ± 0.53 |  |  |


## Conditions

- A6+a (gate): {'static': False, 'switching': True, 'recovery_abs': True, 'attacks': False} (static 1.81 vs FlashFlow 1.39 + 0.3; switching 15.62 vs A4 19.42 + 1); recovery under R-rel: True
- A6+b (multiplicative decrease): {'static': False, 'switching': False, 'recovery_abs': False, 'attacks': False} (static 6.46 vs FlashFlow 1.39 + 0.3; switching 21.15 vs A4 19.42 + 1); recovery under R-rel: False
- A6+a+b: {'static': False, 'switching': False, 'recovery_abs': False, 'attacks': False} (static 6.35 vs FlashFlow 1.39 + 0.3; switching 20.99 vs A4 19.42 + 1); recovery under R-rel: False


**Decision: no A6b arm passes.**

