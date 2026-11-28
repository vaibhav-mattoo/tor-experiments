# P1: guard weights with feedback (tuning seeds 1000–1002; 6-h warm-up with hourly guard re-draws, then 2 h with guards fixed)

Rule (pre-registered): Guard learner passes if at σ = 0.67 (tuning seeds, measurement hours 6-8) its joint excess is within 0.5 pp of FlashFlow (own guards) and RTT > 25 s ≤ 1 %. If η_g = 0.3 fails, η_g ∈ {0.1, 1} are tried at σ = 0.67. Final = the passing η_g with the lowest joint excess; if none passes, the arm (any rule, incl. current and the learner variants; the oracle is a reference, not a choice) with the lowest joint excess whose RTT > 25 s ≤ 2 %; otherwise the current rule.

**Choice: {'guard_rule': 'avg_ref'}** — no learner passes; fallback: lowest joint excess with RTT > 25 s ≤ 2 %: current rule (averaged middle reference).

**Oracle gap.** At σ = 0.67: current rule 2.04 %, oracle 5.08 %, FlashFlow 1.39 %, chosen 2.04 % joint excess. Of the current rule's gap to FlashFlow (+0.65 pp), the oracle guard rule closes -3.04 pp; the remaining +3.69 pp is not the guard rule (it is the middle/exit routing given capacity-proportional guards).

| guard rule | condition | excess, joint (%) | p90 RTT h6–8 (s) | RTT > 25 s h6–8 (%) | overloaded relays / seed | excess, old metric (%) |
|---|---|---|---|---|---|---|
| current rule (averaged middle reference) | σ=0 | 1.47 ± 0.15 | 0.36 ± 0.00 | 0.00 ± 0.00 | 0.0 ± 0.0 | 1.47 ± 0.15 |
| current rule (averaged middle reference) | σ=0.67 | 2.04 ± 0.45 | 0.36 ± 0.00 | 0.00 ± 0.00 | 0.0 ± 0.0 | 2.03 ± 0.46 |
| learner η_g = 0.3 | σ=0 | 1.38 ± 0.01 | 0.36 ± 0.00 | 0.00 ± 0.00 | 0.7 ± 1.4 | 1.38 ± 0.01 |
| learner η_g = 0.3 | σ=0.67 | 2.89 ± 0.81 | 0.38 ± 0.02 | 0.14 ± 0.58 | 0.7 ± 1.4 | 2.49 ± 0.82 |
| oracle (∝ true capacity) | σ=0 | 5.08 ± 0.44 | 1.18 ± 0.06 | 0.00 ± 0.00 | 1.0 ± 0.0 | 1.40 ± 0.01 |
| oracle (∝ true capacity) | σ=0.67 | 5.08 ± 0.44 | 1.18 ± 0.06 | 0.00 ± 0.00 | 1.3 ± 1.4 | 1.40 ± 0.01 |
| learner η_g = 0.1 | σ=0.67 | 2.37 ± 0.97 | 0.44 ± 0.08 | 3.09 ± 3.39 | 5.7 ± 3.8 | 1.45 ± 0.07 |
| learner η_g = 1 | σ=0.67 | 3.44 ± 1.15 | 0.38 ± 0.00 | 0.15 ± 0.65 | 0.3 ± 1.4 | 3.25 ± 1.04 |
| FlashFlow, own guards | σ=0 | 1.39 ± 0.09 | 0.38 ± 0.02 | 0.00 ± 0.00 | 10.3 ± 2.9 | 1.39 ± 0.09 |
| FlashFlow, own guards | σ=0.67 | 1.39 ± 0.09 | 0.38 ± 0.02 | 0.00 ± 0.00 | 10.3 ± 2.9 | 1.39 ± 0.09 |

## Reading (written after the run)

**The emulation, not the rule, caused D1's tail.**
- Here every client re-draws its guard hourly during the 6-h warm-up from the running average of the middle reference.
- Under that emulation the current rule shows **no tail**: RTT > 25 s is 0.0 %, with 0 overloaded relays at σ = 0 and 0.67.
- D1's 12 % tail came from the old emulation, which drew guards once from a reference that had learned around *consensus* guards.
- With repeated re-draws, guard load and the middle reference adjust to each other.

**Learner.**
- At η_g = 0.3 it is close at σ = 0: 1.38 % joint against 1.39 % for FlashFlow.
- At σ = 0.67 it fails the rule: 2.89 % joint, 1.5 pp worse than its own σ = 0 result.
- η_g = 0.1 has a 3 % tail; η_g = 1 has 3.4 % joint excess.
- Pre-registered fallback: the current rule, which has the lowest joint excess (2.04 %) with RTT > 25 s ≤ 2 %.

**The oracle is not a useful reference (contradiction with the item's premise).**
- Guard weights proportional to raw capacity give 5.1 % joint excess and p90 1.2 s, worse than every learned rule.
- Raw capacity ignores Tor's position balancing (Wgg/Wgd), which FlashFlow's own guards do include.
- So the automatic "oracle gap" sentence above should not be read as an attribution.
- The usable statement: the current rule is 0.65 pp (±0.5, n = 3) from FlashFlow in joint excess at σ = 0.67 and level with it at σ = 0. That 0.65 pp is the most the guard rule could still recover.
