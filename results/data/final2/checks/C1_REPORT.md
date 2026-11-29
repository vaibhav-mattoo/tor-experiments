# C1: joint-optimum validation

Rule: Pass if (i) max relative difference in F* between waterfill.joint_optimum and cvxpy (CLARABEL) on 20 snapshots ≤ 1e-6; (ii) 0 rounds with F*_joint > F*_conditional (tolerance 1e-9 relative) in all F1–F3 runs; (iii) 0 rounds where the solver ended with rel > 1e-7 or at the 60-iteration cap, and the replayed F*_joint equals the logged one; (iv) a cold-started window matches the warm-started values within 1e-6. Otherwise fix the solver and recompute every joint number.

**FAIL.**

- (i) 20 snapshots vs cvxpy/CLARABEL: max relative difference in F* = 4.37e-13 (median 4.37e-13).
- (ii) F*_joint > F*_conditional: 0 of 828,000 rounds (all F1–F3 runs with the joint metric).
- (iii) 80 distinct environment sequences replayed (223,200 rounds): rel > tol in 1, 60-iteration cap in 1; max relative difference between replayed and logged F*_joint = 0.00e+00.
- (iv) cold-started recomputation of one 15-round window: max relative difference 0.00e+00.

## Snapshots

| seed | round | capacity | adversary | F_waterfill | F_cvxpy | rel_diff |
|---|---|---|---|---|---|---|
| 3005 | 937 | switch | none | 38282.5767530333 | 38282.5767530346 | 0.0 |
| 3004 | 645 | step | none | 52595.9098387398 | 52595.9098387407 | 0.0 |
| 3006 | 558 | switch | none | 38965.9163612137 | 38965.9163612137 | 0.0 |
| 3006 | 337 | switch | none | 42001.5576870116 | 42001.5576870299 | 0.0 |
| 3004 | 450 | static | none | 42001.5576870116 | 42001.5576870299 | 0.0 |
| 3002 | 1310 | switch | none | 42001.5576870116 | 42001.5576870299 | 0.0 |
| 3003 | 7 | switch | none | 42001.5576870116 | 42001.5576870299 | 0.0 |
| 3009 | 1231 | step | none | 42001.5576870116 | 42001.5576870299 | 0.0 |
| 3000 | 1147 | static | none | 42001.5576870116 | 42001.5576870299 | 0.0 |
| 3009 | 701 | static | none | 42001.5576870116 | 42001.5576870299 | 0.0 |
| 3005 | 454 | switch | none | 42001.5576870116 | 42001.5576870299 | 0.0 |
| 3007 | 417 | switch | none | 42001.5576870116 | 42001.5576870299 | 0.0 |
| 3007 | 183 | step | none | 42001.5576870116 | 42001.5576870299 | 0.0 |
| 3009 | 667 | switch | none | 38547.1508169866 | 38547.1508169866 | 0.0 |
| 3008 | 756 | step | none | 42001.5576870116 | 42001.5576870299 | 0.0 |
| 3006 | 398 | switch | none | 42001.5576870116 | 42001.5576870299 | 0.0 |
| 3000 | 716 | switch | none | 40006.459209688 | 40006.4592096879 | 0.0 |
| 3004 | 1188 | switch | none | 42001.5576870116 | 42001.5576870299 | 0.0 |
| 3006 | 447 | step | none | 52494.0019721465 | 52494.0019721537 | 0.0 |
| 3007 | 1483 | switch | none | 42001.5576870116 | 42001.5576870299 | 0.0 |

