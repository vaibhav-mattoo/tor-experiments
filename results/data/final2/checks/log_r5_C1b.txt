# C1b: solver fixed (iteration cap 60 → 1000) and every joint number recomputed

**PASS.**

- 224 distinct environment sequences (681,120 rounds) behind every F1–F10 and C2–C4 run with the joint metric replayed with the fixed solver; rounds whose F*_joint changed: 3; largest relative change 4.40e-07; rounds at the new cap: 0.
- The reports now take F*_joint from these recomputed series (excess_joint = F / F*_joint − 1, with F from each run's log).
- 20 diverse snapshots (after switches and drops, attacker configurations, 654 / 1,500 / 3,000 relays) against cvxpy/CLARABEL: max relative difference 4.37e-13; 6 distinct optima.

| seed | round | capacity | adversary | relays | F_waterfill | F_cvxpy | rel_diff |
|---|---|---|---|---|---|---|---|
| 3001 | 370 | static | drop_fraction | 654 | 42001.5576870116 | 42001.5576870299 | 0.0 |
| 3001 | 1437 | static | favor_new | 654 | 42001.5576870116 | 42001.5576870299 | 0.0 |
| 3000 | 1732 | static | mirageflow | 654 | 42001.5576870116 | 42001.5576870299 | 0.0 |
| 3004 | 41 | static | none | 654 | 42001.5576870116 | 42001.5576870299 | 0.0 |
| 3002 | 426 | static | none | 1501 | 96331.8733318913 | 96331.8733319038 | 0.0 |
| 3002 | 2673 | static | none | 2999 | 192665.7164131009 | 192665.7164131045 | 0.0 |
| 3002 | 304 | static | passive | 654 | 42001.5576870116 | 42001.5576870299 | 0.0 |
| 3002 | 373 | static | selective_dos | 654 | 42001.5576870116 | 42001.5576870299 | 0.0 |
| 3005 | 694 | step | none | 654 | 52426.2987416589 | 52426.2987416777 | 0.0 |
| 3002 | 532 | step | none | 1501 | 120313.4323896149 | 120313.4323896566 | 0.0 |
| 3002 | 406 | step | none | 2999 | 240699.5559312802 | 240699.5559312869 | 0.0 |
| 3008 | 1941 | switch | none | 654 | 42001.5576870116 | 42001.5576870299 | 0.0 |
| 3004 | 1908 | static | drop_fraction | 654 | 42001.5576870116 | 42001.5576870299 | 0.0 |
| 3004 | 792 | static | favor_new | 654 | 42001.5576870116 | 42001.5576870299 | 0.0 |
| 3003 | 397 | static | mirageflow | 654 | 42001.5576870116 | 42001.5576870299 | 0.0 |
| 3006 | 2269 | static | none | 654 | 42001.5576870116 | 42001.5576870299 | 0.0 |
| 3001 | 1930 | static | none | 1501 | 96331.8733318913 | 96331.8733319038 | 0.0 |
| 3002 | 1475 | static | none | 2999 | 192665.7164131009 | 192665.7164131045 | 0.0 |
| 3001 | 2352 | static | passive | 654 | 42001.5576870116 | 42001.5576870299 | 0.0 |
| 3004 | 1581 | static | selective_dos | 654 | 42001.5576870116 | 42001.5576870299 | 0.0 |

