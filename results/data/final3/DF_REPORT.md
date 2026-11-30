# DF: synctest-rf

Rule: synctest-r (user, 2026-11-29 ~22:20 CT, after the D result; FINAL unchanged unless it passes) = synctest plus FlashFlow's reservation rule (key an_sync_r = 0.25): in the daily synchronised 10-s window every relay limits user traffic to r = 0.25 of its capacity (honest relays comply: the test gets c − min(y, r·c); a relay that prioritises tests drops its users: the test gets its whole share, co-resident relays sharing their machine); ĉ_u = median over the k = 3 testers of (test rate ÷ (1 − r)), no ŷ term; window load (1 − r)·c per honest relay, c per test-favouring relay; hot-relay retests cannot raise ĉ above the last synchronised value; probes, committee, learner and step limit unchanged. An idle relay (y < r·c) reads up to c/(1 − r) by the same rule.

Rule: Metric correction (user-approved 2026-11-29 ~22:20 CT, made after seeing the synctest result), for synctest and synctest-r: the window round is left out of the efficiency metrics (each per-round series takes the preceding round's value there, equivalent to leaving the round out) so test traffic does not count as user load; the rounds after it stay in. The literal-rule figures are reported alongside; the window's user-visible cost is reported separately.

Rule: Tests (report seeds 3000–3004): three-way attack (MirageFlow n = 20 + favour probes a = 0.95 + favour tests) under (i) one /24 and (ii) distinct /24s; favour probes a = 0.95 + favour tests by the attacker's relays (frac 0.05) without co-residence, also run for FINAL to replace the single-relay proxy; dishonest testers (paired with passive frac 0.2); MirageFlow n = 20 alone; passive (fair share). Honest check (3000–3002): static σ = 0.67, switching, drop, window excluded. Window cost: static σ = 0.67, first window forced at 7 h, 3 seeds.

Rule: Adopt synctest-r into FINAL if the three-way attack ≤ 2× fair share under both (i) and (ii); dishonest testers ≤ 1.5× for accomplices and honest loss ≤ 10 %; static and switching joint excess ≤ FINAL + 0.1 pp and worst-seed 5 %-absolute recovery ≤ FINAL + 1 min (window excluded). If adopted: FINAL's F1/F2/F4/F7 kept if the honest check confirms them, F8 rows replaced, DESIGN.md and paper_numbers.md updated with the bound (inflation ≤ 1/(1 − r) = 1.33×, following FlashFlow; simultaneity following Douceur 2002). If not: the three options side by side in paper_numbers.md with the baselines, FINAL unchanged.

Rule: synctest-rf (user amendments, 2026-11-29 ~22:50 CT, pre-registered before running; replaces the idealised testers): synctest-r with a feasible testing model (key an_sync_feas) and k = 7 testers. The daily window has two half-rounds: a random half of relays (public seed, redrawn each window) is tested by the other half, then roles swap. Each testee splits its test traffic over its 7 testers (same total bytes), assigned from the public seed in proportion to their remaining test capacity (balanced assignment; a weight-proportional draw left half the testers over-subscribed and honest relays at median ĉ/c = 0.71 in a pre-registration smoke run); a tester's test traffic counts against its own capacity: it delivers at most c − min(y, r·c) in total, so a testee is limited by what its testers deliver; each tester reports 7 × its stream rate (error LN(0.056)); ĉ = median of the 7 ÷ (1 − r), r = 0.25. Co-resident relays share their machine within each half-round (the cluster's testees in that half split the machine's test capacity; siblings in the other half are free), so a cluster split across halves claims the machine once per half (≈ 2× for an even split; a member alone in its half claims the whole machine, n×, probability n / 2^(n−1) per window). Reported: the co-residence factor (cluster capacity ÷ capacity of its members tested in the half) per cluster and half, attackers' ĉ/c, testers short of capacity. Everything else as synctest-r (window load, retest cap, metric correction).

Rule: The whole synctest-r campaign (DR_tests, DR_metric) rerun for synctest-rf, with the DR_adopt rule (adopt into FINAL if three-way ≤ 2× under (i) and (ii), dishonest testers ≤ 1.5× and honest loss ≤ 10 %, honest check within 0.1 pp / 1 min with the window excluded). Dishonest testers rerun with k = 7: honest loss reported as the capacity-weighted mean and the share of honest relays losing > 10 %. If the three-way attack exceeds 3× fair share it is stated prominently; the paper reports the feasible number, not the idealised one.


## Attacks (5 seeds; ratio = max over middle/exit of share ÷ the scheme's passive share)

| attack | placement | FINAL | group24 | synctest | synctest-r | synctest-rf |
|---|---|---|---|---|---|---|
| three-way | (i) one /24 | 12.56× | 3.73× (18.36 ± 2.83 / 17.65 ± 1.66) | 4.56× (22.20 ± 3.56 / 22.01 ± 5.55) | 1.44× (6.92 ± 1.05 / 6.95 ± 0.48) | 2.26× (11.12 ± 2.67 / 11.28 ± 2.37) |
| three-way | (ii) distinct /24s | 12.56× | 12.56× (61.74 ± 2.79 / 56.86 ± 4.53) | 4.56× (22.20 ± 3.56 / 22.01 ± 5.55) | 1.44× (6.92 ± 1.05 / 6.95 ± 0.48) | 2.26× (11.12 ± 2.67 / 11.28 ± 2.37) |
| MirageFlow n=20 alone | (i) one /24 | 1.13× | 1.12× (5.52 ± 1.04 / 5.49 ± 0.52) | 1.08× (5.25 ± 0.74 / 5.43 ± 0.61) | 1.05× (5.05 ± 0.46 / 5.09 ± 0.25) | 1.07× (5.27 ± 0.36 / 5.10 ± 0.23) |
| probes + tests, no co-residence (attacker's relays) | – | 1.91× | – | – | 1.42× (6.83 ± 0.75 / 6.97 ± 0.58) | 1.38× (5.81 ± 0.74 / 6.92 ± 0.43) |


## synctest-rf: dishonest testers (5 seeds, paired with passive frac 0.2)

| accomplices: share ÷ passive share | honest loss, capacity-weighted (%) | honest relays losing > 10 % (%) |
|---|---|---|
| 1.05× (20.96 ± 0.95 / 20.95 ± 0.32) | 7.02 | 15.7 |


## Honest check (3000–3002; same configs for FINAL)

| version | metric | static σ=0.67 joint (%) | switching joint (%) | drop: 5 %-abs recovery, worst / mean (min) | RTT > 25 s static (%) | within 0.1 pp / 1 min |
|---|---|---|---|---|---|---|
| FINAL | – | 1.87 ± 0.09 (+0.00 pp) | 12.41 ± 6.02 (+0.00 pp) | 19.0 / 18.3 (FINAL 19.0) | 0.000 ± 0.000 | yes |
| synctest | window excluded (rule) | 1.92 ± 0.45 (+0.05 pp) | 11.25 ± 3.91 (-1.17 pp) | 21.0 / 19.7 (FINAL 19.0) | 0.002 ± 0.003 | no |
| synctest | literal | 2.38 ± 1.33 (+0.50 pp) | 11.54 ± 4.03 (-0.87 pp) | 41.0 / 27.3 (FINAL 19.0) | 0.002 ± 0.003 | no |
| synctest-r | window excluded (rule) | 1.86 ± 0.23 (-0.01 pp) | 11.60 ± 5.63 (-0.81 pp) | 21.0 / 19.7 (FINAL 19.0) | 0.000 ± 0.000 | no |
| synctest-r | literal | 2.16 ± 0.78 (+0.29 pp) | 11.80 ± 5.44 (-0.61 pp) | 41.0 / 27.3 (FINAL 19.0) | 0.000 ± 0.000 | no |
| synctest-rf | window excluded (rule) | 2.91 ± 1.36 (+1.03 pp) | 12.71 ± 4.15 (+0.30 pp) | 36.0 / 30.7 (FINAL 19.0) | 0.000 ± 0.000 | no |
| synctest-rf | literal | 3.21 ± 0.81 (+1.34 pp) | 12.91 ± 3.86 (+0.49 pp) | 41.0 / 35.0 (FINAL 19.0) | 0.000 ± 0.000 | no |


## synctest-rf: the window's user-visible cost (static σ = 0.67, window forced at 7 h, 3 seeds)

| seed | joint excess in the window round, literal (%) | joint excess, 10 min after − 10 min before (pp) | old excess, 10 min after − 10 min before (pp) |
|---|---|---|---|
| 3000 | 332.5 | -0.045 | -0.045 |
| 3001 | 332.2 | -0.014 | -0.014 |
| 3002 | 333.2 | -0.116 | -0.116 |


Users keep r = 25 % of capacity for 10 s per 24 h: 0.75 × 10 s / 86400 s = 0.0087 % of capacity-time lost. Test traffic ≈ 2 × 0.75 × Σc × 10 s ÷ relay-carried bytes = 0.0347 %.


## Feasible model: what co-residence can claim (all tests in these runs, 5 seeds)

| attack | placement | co-residence factor: mean / max (cluster-halves) | attackers' ĉ/c after a test: median / max | testers short of capacity (%) |
|---|---|---|---|---|
| MirageFlow n=20 + favour probes a=0.95 + favour tests | (i) one /24 | 2.37 / 8.70 (28) | 2.36 / 11.62 | 70.8 |
| MirageFlow n=20 + favour probes a=0.95 + favour tests | (ii) distinct /24s | 2.37 / 8.70 (28) | 2.36 / 11.62 | 70.8 |
| MirageFlow n=20 | (i) one /24 | 2.44 / 8.70 (28) | 1.81 / 8.71 | 64.2 |


Worst case the model allows: a cluster member alone in its half-round claims the whole machine (n = 20×, before the 1/(1 − r) = 1.33× of dropping users); with halves drawn from the public seed this happens with probability n / 2^(n−1) ≈ 4 × 10⁻⁵ per cluster and window. An even split gives ≈ 2×, so test recognition plus co-residence gives ≈ 2 × 1.33 = 2.67× per test.


## Decision

three-way 2.26× (i) / 2.26× (ii); dishonest testers 1.05×, honest loss 7.02 % (15.7 % of honest relays lose > 10 %); honest check (window excluded) fails.

**SYNCTEST-RF: NOT ADOPTED (FINAL unchanged)**

