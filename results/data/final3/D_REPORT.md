# D: Douceur-style test options and baselines against the three-way attack

Rule: Douceur-style options (user, 2026-11-29 ~21:30 CT; Douceur 2002: resource tests must be simultaneous to resist Sybil identities), alternatives to FINAL's daily staggered tests; co-resident relays tested in the same slot share their machine (each reads its capacity-proportional share, also when prioritising tests). (a) group24 (key an_group24): relays sharing a /24 (IPv6 /48) are tested in the same slot (scheduled tests and retests take the whole /24); otherwise unchanged. Only the MirageFlow clusters share a /24 in the model (placement (i)); honest relays' /24s are not in the data and, as separate machines, would read the same. (b) synctest (key an_sync): once per 24 h at a random round revealed as it starts, all relays are tested in the same 10-s round by k = 3 peer testers drawn ∝ consensus weight from the public seed (idealised to saturate the relay); each reads the relay's spare capacity under its user load (its whole share if it prioritises tests) with error LN(0.056); ĉ = median of the 3 reports + ŷ; the window adds every relay's capacity as test load for that round (the users' 10-s capacity loss); hot-relay retests unchanged but cannot raise ĉ above the last synchronised value (added so retests do not reopen the attack); the round-0 test is synchronised without window load. Dishonest testers (synctest test): the attacker relays, 20 % of relays by weight (adversary frac 0.2), report 3× for accomplices and 0.3× for honest relays. Probes, committee, learner, own-traffic setting and step limit unchanged (= FINAL, A6s−own).

Rule: Tests per option (report seeds 3000–3004): MirageFlow n = 20 alone, + favour probes a = 0.95, + favour probes a = 0.95 + favour tests, each with the clusters (i) in one /24 and (ii) across /24s, and passive (frac 0.05) for the option's own fair share; synctest also: dishonest testers and its passive frac-0.2 reference (paired seeds). Honest check (3000–3002): static σ = 0.67, switching and drop for each option and FINAL (same configs). Window cost (synctest, 3000–3002, static σ = 0.67, first window forced at 7 h): joint and old excess in the window round and the 10 min after it, minus the 10 min before. Test traffic: analytic, as for FINAL's overhead. Attack ratio: max over middle/exit of the attacker's share (hours 6–8) ÷ the option's passive share. Dishonest testers: accomplices = their share ÷ their passive-reference share (max over middle/exit); honest loss = capacity-weighted mean over honest relays of max(0, 1 − s_u / s_u^passive), s_u = the relay's mean middle + exit list share after the warm-up, per seed, then the mean over seeds; also the fraction of honest relays losing > 10 %.

Rule: Adopt rule (one, or neither): synctest if the three-way attack ≤ 2× fair share under BOTH (i) and (ii); dishonest testers ≤ 1.5× for accomplices and honest loss ≤ 10 %; static and switching joint excess ≤ FINAL + 0.1 pp and worst-seed recovery (5 %-absolute) ≤ FINAL + 1 min on the same 3 seeds. Otherwise group24 if the three-way attack ≤ 2× under (i) and the same honest conditions ((ii) reported as the stated limitation). Otherwise neither (FINAL unchanged; the three-way attack is the stated limitation, beside the baselines' numbers). If an option is adopted: FINAL's F1/F2/F4/F7 numbers kept if the 3-seed honest check confirms them (the conditions above), the F8 rows for Ours replaced by the option's, DESIGN.md updated.

Rule: Baselines against the three-way attack (report seeds 3000–3004): FlashFlow (24 h), FlashFlow (hourly, staggered) and sbws (5-day), own guards, against MirageFlow n = 20 that also recognises probes (a = 0.95) and prioritises measurement traffic (their natural analogue of favour tests; in the model a MirageFlow cluster already gives the measured relay the whole link, so it is the same inflation ×20). Fix found while setting this up: the existing F8 'MirageFlow + favour probes' baseline rows had no scanner inflation (measured.py applied it only to the plain MirageFlow kind); rerun with the fix (key scanner_infl) for all three baselines, and MirageFlow n = 20 alone added for FlashFlow hourly.


## Attacks (5 seeds; ratio = max over middle/exit of share ÷ the scheme's passive share; middle / exit share %)

| attack | placement | FINAL (A6s−own) | group24 | synctest |
|---|---|---|---|---|
| MirageFlow n=20 | (i) one /24 | 1.13× (5.54 ± 0.93 / 5.36 ± 0.37) | 1.12× (5.52 ± 1.04 / 5.49 ± 0.52) | 1.08× (5.25 ± 0.74 / 5.43 ± 0.61) |
| MirageFlow n=20 | (ii) distinct /24s | 1.13× (5.54 ± 0.93 / 5.36 ± 0.37) [= (i): nothing groups by subnet] | 1.13× (5.54 ± 0.93 / 5.36 ± 0.37) | 1.08× (5.25 ± 0.74 / 5.43 ± 0.61) |
| MirageFlow n=20 + favour probes a=0.95 | (i) one /24 | 3.09× (15.20 ± 3.52 / 14.48 ± 4.20) | 2.38× (11.68 ± 2.91 / 10.79 ± 1.98) | 3.02× (14.70 ± 5.73 / 15.05 ± 5.98) |
| MirageFlow n=20 + favour probes a=0.95 | (ii) distinct /24s | 3.09× (15.20 ± 3.52 / 14.48 ± 4.20) [= (i): nothing groups by subnet] | 3.09× (15.20 ± 3.52 / 14.48 ± 4.20) | 3.02× (14.70 ± 5.73 / 15.05 ± 5.98) |
| MirageFlow n=20 + favour probes a=0.95 + favour tests | (i) one /24 | 12.56× (61.74 ± 2.79 / 56.86 ± 4.53) | 3.73× (18.36 ± 2.83 / 17.65 ± 1.66) | 4.56× (22.20 ± 3.56 / 22.01 ± 5.55) |
| MirageFlow n=20 + favour probes a=0.95 + favour tests | (ii) distinct /24s | 12.56× (61.74 ± 2.79 / 56.86 ± 4.53) [= (i): nothing groups by subnet] | 12.56× (61.74 ± 2.79 / 56.86 ± 4.53) | 4.56× (22.20 ± 3.56 / 22.01 ± 5.55) |


## synctest: dishonest testers (5 seeds, paired with the passive frac-0.2 reference)

| accomplices (20 % by weight): share ÷ passive share | honest loss, capacity-weighted (%) | honest relays losing > 10 % (%) | honest relays with a dishonest median per test (%) | accomplices with a dishonest median per test (%) |
|---|---|---|---|---|
| 1.01× (20.14 ± 0.96 / 20.32 ± 0.48) | 3.84 | 14.2 | 10.0 | 9.1 |


## Honest check (report seeds 3000–3002, same configs for FINAL)

| version | static σ=0.67 joint (%) | switching joint (%) | drop: 5 %-abs recovery, worst / mean (min) | RTT > 25 s static (%) | within 0.1 pp / 1 min of FINAL | windows in hours 6–8 [seeds] | static joint, window rounds left out (%) (not the rule; the window's test load counts as load in that round) |
|---|---|---|---|---|---|---|---|
| FINAL | 1.87 ± 0.09 (+0.00 pp) | 12.41 ± 6.02 (+0.00 pp) | 19.0 / 18.3 (FINAL 19.0) | 0.000 ± 0.000 | yes | 0 | 1.87 |
| group24 | 1.87 ± 0.09 (+0.00 pp) | 12.41 ± 6.02 (+0.00 pp) | 19.0 / 18.3 (FINAL 19.0) | 0.000 ± 0.000 | yes | 0 | 1.87 |
| synctest | 2.38 ± 1.33 (+0.50 pp) | 11.54 ± 4.03 (-0.87 pp) | 41.0 / 27.3 (FINAL 19.0) | 0.002 ± 0.003 | no | 2 | 1.92 |


## synctest: the daily window's cost to users (static σ = 0.67, 3 seeds, window forced at 7 h)

| seed | window round (h) | joint excess in the window round (%) | joint excess, 10 min after − 10 min before (pp) | old excess, 10 min after − 10 min before (pp) |
|---|---|---|---|---|
| 3000 | 7.00 | 492.4 | +1.141 | +1.140 |
| 3001 | 7.00 | 492.1 | +1.163 | +1.163 |
| 3002 | 7.00 | 492.3 | +1.171 | +1.171 |


Capacity users lose: 10 s per 24 h = 0.0116 % of capacity-time. Test traffic: every relay saturated for 10 s/day, carried by the tested relay and its testers: 2 × Σc × 10 s ÷ relay-carried bytes (0.5 × Σc × 86400 s) = 0.0463 % of relay-carried bytes, replacing FINAL's committee tests (0.033 %); group24's test traffic equals FINAL's (same tests, rescheduled). Hot-relay retests add the same as in FINAL.


## Baselines against the three-way attack (5 seeds; scanner inflation fixed for combined attacks)

| scheme | attack | attacker share (%) | middle / exit (%) | ratio to fair share (FINAL's passive) |
|---|---|---|---|---|
| FlashFlow (24 h) | three-way | 50.52 ± 1.56 | 50.21 ± 2.32 / 50.83 ± 2.00 | 10.22 |
| FlashFlow (24 h) | MirageFlow + favour probes | 50.52 ± 1.56 | 50.21 ± 2.32 / 50.83 ± 2.00 | 10.22 |
| FlashFlow (24 h) | MirageFlow n=20 | 50.52 ± 1.56 | 50.21 ± 2.32 / 50.83 ± 2.00 | 10.22 |
| FlashFlow (hourly) | three-way | 50.82 ± 0.97 | 50.41 ± 1.71 / 51.23 ± 0.70 | 10.26 |
| FlashFlow (hourly) | MirageFlow + favour probes | 50.82 ± 0.97 | 50.41 ± 1.71 / 51.23 ± 0.70 | 10.26 |
| FlashFlow (hourly) | MirageFlow n=20 | 50.82 ± 0.97 | 50.41 ± 1.71 / 51.23 ± 0.70 | 10.26 |
| Tor (sbws, 5-day) | three-way | 46.16 ± 7.20 | 44.50 ± 6.66 / 47.81 ± 8.50 | 9.53 |
| Tor (sbws, 5-day) | MirageFlow + favour probes | 46.16 ± 7.20 | 44.50 ± 6.66 / 47.81 ± 8.50 | 9.53 |
| Tor (sbws, 5-day) | MirageFlow n=20 | 46.16 ± 7.20 | 44.50 ± 6.66 / 47.81 ± 8.50 | 9.53 |


## Decision

synctest: three-way 4.56× (i) / 4.56× (ii), dishonest testers 1.01× / honest loss 3.84 %, honest check fails; group24: three-way 3.73× (i) / 12.56× (ii), honest check ok.

**ADOPT: neither**

