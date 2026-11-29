# R3: reading decision (tuning seeds 1000–1002; Shadow queue model)

Rule (pre-registered): Main arms pathmin E = 6 h and E = 24 h (Shadow queue model, tuning seeds). Choose the main arm with the lower static σ = 0.67 joint excess among those that (i) are within 1 pp of FlashFlow (own guards; cached, excess unchanged), (ii) recover (old metric, 30-min pre-drop window) in all seeds, (iii) have extreme-capture share (β = 0.2) ≤ 9.94 + 1.5 %, (iv) have no relay stuck idle-looking more than 1 h after cold start (an hour h ≥ 2 from the start of the run in which a relay's true mean utilisation is ≥ 0.9 and the committee's median ρ̂ of it is < 0.3; 0 such relay-hours in all seeds), and (v) under baseline inflation (+150 ms for the first 2 h) keep the attacker's mean middle/exit share over hours 2–8 ≤ 2× its capacity share. If neither passes, the one meeting more conditions (ties: lower joint excess).

FlashFlow (own guards) static σ = 0.67 joint excess: 1.39 % (cached; unchanged under the new queue model).

Conditions (i)–(v): pathmin E = 6 h: ['no', 'no', 'yes', 'yes', 'yes']; pathmin E = 24 h: ['no', 'no', 'yes', 'yes', 'yes']

**Choice: pathmin E = 6 h** — neither passes all five; the one meeting more (3/5; ties by joint excess).

| arm | static σ=0.67 joint (%) | p90 RTT (s) | RTT > 25 s (%) | static old (%) | stuck idle-looking relay-hours (h ≥ 2), per seed | relays overloaded in hour 1, per seed | drop 30–60 joint / old (%) | recovery old (min) [seeds] | extreme capture β=0.2 (%) | baseline inflation: attacker share h2–8 / capacity (%) | favour probes a=0.8: middle / exit share (%) | favour probes a=0.8: joint excess (%) | favour probes a=0.95: middle / exit share (%) | favour probes a=0.95: joint excess (%) |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| pathmin E = 6 h | 3.28 ± 1.14 | 0.307 ± 0.016 | 0.00 ± 0.00 | 3.24 ± 0.97 | [0, 0, 0] | [49, 41, 51] | 24.97 ± 4.30 / 14.06 ± 3.70 | – [0/3] | 10.61 ± 1.59 | 3.26 ± 0.13 / 5.20 | 5.01 ± 0.83 / 6.20 ± 0.56 | 3.41 ± 1.31 | 39.58 ± 22.05 / 43.06 ± 27.63 | 562.47 ± 269.20 |
| pathmin E = 24 h | 3.36 ± 0.80 | 0.315 ± 0.000 | 0.00 ± 0.00 | 3.32 ± 0.64 | [0, 0, 0] | [49, 41, 51] | 27.28 ± 3.63 / 16.17 ± 2.89 | – [0/3] | 10.70 ± 1.52 | 3.54 ± 0.08 / 5.20 | 5.70 ± 0.70 / 6.34 ± 0.65 | 3.62 ± 1.05 | 40.66 ± 22.91 / 43.55 ± 27.84 | 588.30 ± 269.95 |
| coordinate reading | 2.95 ± 0.56 | 0.297 ± 0.015 | 0.00 ± 0.00 | 2.93 ± 0.49 | [0, 0, 0] | [29, 24, 24] |  |  |  |  |  |  |  |  |
| pathmin E = 24 h, no cap | 370.14 ± 179.89 | 59.471 ± 0.000 | 78.56 ± 2.18 | 207.65 ± 82.30 | [383, 309, 280] | [67, 57, 50] |  |  |  |  |  |  |  |  |

