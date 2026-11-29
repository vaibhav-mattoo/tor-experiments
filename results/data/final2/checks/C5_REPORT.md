# C5: regret diagnosis (static σ = 0.67, 10 seeds, 1-h intervals of the measurement phase)

Rule (explain): Underused relays explain the regret if, in at least 50 % of (seed, position, 1-h interval) cases in the static σ = 0.67 runs, the best relay in hindsight (all relays) has a mean reference share below 0.5 × its water-filling optimal share (measurement-phase average).

**Best relay in hindsight held below half its optimal share in 50 % of intervals → underused relays explain the regret; the fix is tested on tuning seeds (C5fix).**

## Best relay in hindsight (medians over seeds and intervals)

| position | regret (log units, ≥0.01 % cap) | best relay (all): capacity share (%) | ref / optimal share (all) | best relay (≥0.01 %): capacity share (%) | ref / optimal share (≥0.01 %) | readers of best relay (mean per update) | readers, median relay | delay regret, 1,000 clients (ms per circuit) |
|---|---|---|---|---|---|---|---|---|
| exit | 0.1206 | 0.1 | 0.853 | 0.1 | 0.853 | 77.8542 | 78.125 | 11.1033 |
| mid | 0.1986 | 0.0009 | 0.1753 | 0.0542 | 0.6868 | 25.5625 | 66.6458 | 14.0491 |


## Measured regret vs the regret-of-the-reference lemma (per update, log units; means over seeds and intervals)

Bound = ln(1/π_start(u*))/(ηT) + (η/2)·mean Σπ ℓ̃² + bias, with ℓ̃ the implied loss from consecutive references (exact Hedge identity) and the bias either measured exactly (|<π, ℓ − ℓ̃>| + |ℓ(u*) − ℓ̃(u*)|) or from A2.

| position | measured regret | KL term | constant-step term | bias term (exact) | bias term (A2: 2 × share-weighted |Eℓ̃−ℓ|) | bound (KL + step + exact bias) | bound (KL + step + A2 bias) |
|---|---|---|---|---|---|---|---|
| exit | 0.1237 | 0.2622 | 0.0005 | 0.1353 | 0.028 | 0.398 | 0.2907 |
| mid | 0.246 | 0.298 | 0.0006 | 0.2423 | 0.038 | 0.5409 | 0.3367 |

