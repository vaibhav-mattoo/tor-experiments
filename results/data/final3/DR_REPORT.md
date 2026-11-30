# DR: synctest-r (FlashFlow's reservation rule in the synchronised window)

Rule: synctest-r (user, 2026-11-29 ~22:20 CT, after the D result; FINAL unchanged unless it passes) = synctest plus FlashFlow's reservation rule (key an_sync_r = 0.25): in the daily synchronised 10-s window every relay limits user traffic to r = 0.25 of its capacity (honest relays comply: the test gets c − min(y, r·c); a relay that prioritises tests drops its users: the test gets its whole share, co-resident relays sharing their machine); ĉ_u = median over the k = 3 testers of (test rate ÷ (1 − r)), no ŷ term; window load (1 − r)·c per honest relay, c per test-favouring relay; hot-relay retests cannot raise ĉ above the last synchronised value; probes, committee, learner and step limit unchanged. An idle relay (y < r·c) reads up to c/(1 − r) by the same rule.

Rule: Metric correction (user-approved 2026-11-29 ~22:20 CT, made after seeing the synctest result), for synctest and synctest-r: the window round is left out of the efficiency metrics (each per-round series takes the preceding round's value there, equivalent to leaving the round out) so test traffic does not count as user load; the rounds after it stay in. The literal-rule figures are reported alongside; the window's user-visible cost is reported separately.

Rule: Tests (report seeds 3000–3004): three-way attack (MirageFlow n = 20 + favour probes a = 0.95 + favour tests) under (i) one /24 and (ii) distinct /24s; favour probes a = 0.95 + favour tests by the attacker's relays (frac 0.05) without co-residence, also run for FINAL to replace the single-relay proxy; dishonest testers (paired with passive frac 0.2); MirageFlow n = 20 alone; passive (fair share). Honest check (3000–3002): static σ = 0.67, switching, drop, window excluded. Window cost: static σ = 0.67, first window forced at 7 h, 3 seeds.

Rule: Adopt synctest-r into FINAL if the three-way attack ≤ 2× fair share under both (i) and (ii); dishonest testers ≤ 1.5× for accomplices and honest loss ≤ 10 %; static and switching joint excess ≤ FINAL + 0.1 pp and worst-seed 5 %-absolute recovery ≤ FINAL + 1 min (window excluded). If adopted: FINAL's F1/F2/F4/F7 kept if the honest check confirms them, F8 rows replaced, DESIGN.md and paper_numbers.md updated with the bound (inflation ≤ 1/(1 − r) = 1.33×, following FlashFlow; simultaneity following Douceur 2002). If not: the three options side by side in paper_numbers.md with the baselines, FINAL unchanged.


## Attacks (5 seeds; ratio = max over middle/exit of share ÷ the scheme's passive share)

| attack | placement | FINAL | group24 | synctest | synctest-r |
|---|---|---|---|---|---|
| three-way | (i) one /24 | 12.56× | 3.73× (18.36 ± 2.83 / 17.65 ± 1.66) | 4.56× (22.20 ± 3.56 / 22.01 ± 5.55) | 1.44× (6.92 ± 1.05 / 6.95 ± 0.48) |
| three-way | (ii) distinct /24s | 12.56× | 12.56× (61.74 ± 2.79 / 56.86 ± 4.53) | 4.56× (22.20 ± 3.56 / 22.01 ± 5.55) | 1.44× (6.92 ± 1.05 / 6.95 ± 0.48) |
| MirageFlow n=20 alone | (i) one /24 | 1.13× | 1.12× (5.52 ± 1.04 / 5.49 ± 0.52) | 1.08× (5.25 ± 0.74 / 5.43 ± 0.61) | 1.05× (5.05 ± 0.46 / 5.09 ± 0.25) |
| probes + tests, no co-residence (attacker's relays) | – | 1.91× | – | – | 1.42× (6.83 ± 0.75 / 6.97 ± 0.58) |


## synctest-r: dishonest testers (5 seeds, paired with passive frac 0.2)

| accomplices: share ÷ passive share | honest loss, capacity-weighted (%) | honest relays losing > 10 % (%) |
|---|---|---|
| 1.07× (21.16 ± 0.65 / 20.99 ± 0.67) | 7.67 | 17.4 |


## Honest check (3000–3002; same configs for FINAL)

| version | metric | static σ=0.67 joint (%) | switching joint (%) | drop: 5 %-abs recovery, worst / mean (min) | RTT > 25 s static (%) | within 0.1 pp / 1 min |
|---|---|---|---|---|---|---|
| FINAL | – | 1.87 ± 0.09 (+0.00 pp) | 12.41 ± 6.02 (+0.00 pp) | 19.0 / 18.3 (FINAL 19.0) | 0.000 ± 0.000 | yes |
| synctest | window excluded (rule) | 1.92 ± 0.45 (+0.05 pp) | 11.25 ± 3.91 (-1.17 pp) | 21.0 / 19.7 (FINAL 19.0) | 0.002 ± 0.003 | no |
| synctest | literal | 2.38 ± 1.33 (+0.50 pp) | 11.54 ± 4.03 (-0.87 pp) | 41.0 / 27.3 (FINAL 19.0) | 0.002 ± 0.003 | no |
| synctest-r | window excluded (rule) | 1.86 ± 0.23 (-0.01 pp) | 11.60 ± 5.63 (-0.81 pp) | 21.0 / 19.7 (FINAL 19.0) | 0.000 ± 0.000 | no |
| synctest-r | literal | 2.16 ± 0.78 (+0.29 pp) | 11.80 ± 5.44 (-0.61 pp) | 41.0 / 27.3 (FINAL 19.0) | 0.000 ± 0.000 | no |


## synctest-r: the window's user-visible cost (static σ = 0.67, window forced at 7 h, 3 seeds)

| seed | joint excess in the window round, literal (%) | joint excess, 10 min after − 10 min before (pp) | old excess, 10 min after − 10 min before (pp) |
|---|---|---|---|
| 3000 | 331.5 | +0.234 | +0.234 |
| 3001 | 331.2 | +0.274 | +0.274 |
| 3002 | 331.4 | +0.139 | +0.139 |


Users keep r = 25 % of capacity for 10 s per 24 h: 0.75 × 10 s / 86400 s = 0.0087 % of capacity-time lost. Test traffic ≈ 2 × 0.75 × Σc × 10 s ÷ relay-carried bytes = 0.0347 %.


## Decision

three-way 1.44× (i) / 1.44× (ii); dishonest testers 1.07×, honest loss 7.67 %; honest check (window excluded) fails.

**SYNCTEST-R: NOT ADOPTED (FINAL unchanged)**

