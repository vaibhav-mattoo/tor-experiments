# R2: delay optimum D* validation (10 snapshots of a drop run, tuning seed 1000)

Rule: A2: delay excess = D/D* − 1, D = Σ_u y_u·w(ρ_u) (w extended linearly above ρ = 1 with its last slope; backlog waits are not in D), D* = Σ y*·w(y*/c) at the joint optimum; validated against the convex-envelope LP on 10 snapshots (pass if ≤ 1e-3 on the central curve). Reported for every scheme in every efficiency table, after the quadratic joint excess.

The LP minimises Σ t_u with t_u ≥ c_u·φ̂(y_u/c_u), φ̂ the lower convex envelope of φ(ρ) = ρ·w(ρ) on [0, 1.3] (w extended linearly above 1), so D*_LP is a lower bound on the true optimum for any curve; equality means the water-fill is globally optimal. A non-convex φ (e.g. the isotonic curve's plateaus) can leave a gap.

| curve | round | D* water-fill (s·circuits) | D* LP (convex-envelope bound) | relative difference |
|---|---|---|---|---|
| central | 10 | 675.466 | 675.411 | +8.08e-05 |
| central | 306 | 675.466 | 675.411 | +8.08e-05 |
| central | 603 | 675.466 | 675.411 | +8.08e-05 |
| central | 900 | 675.466 | 675.411 | +8.08e-05 |
| central | 1197 | 675.466 | 675.411 | +8.08e-05 |
| central | 1494 | 675.466 | 675.411 | +8.08e-05 |
| central | 1791 | 675.466 | 675.411 | +8.08e-05 |
| central | 2088 | 675.466 | 675.411 | +8.08e-05 |
| central | 2385 | 1239.75 | 1239.75 | -4.42e-07 |
| central | 2682 | 1239.75 | 1239.75 | -4.42e-07 |
| isotonic | 10 | 800.37 | 777.692 | +2.92e-02 |
| isotonic | 306 | 800.37 | 777.692 | +2.92e-02 |
| isotonic | 603 | 800.37 | 777.692 | +2.92e-02 |
| isotonic | 900 | 800.37 | 777.692 | +2.92e-02 |
| isotonic | 1197 | 800.37 | 777.692 | +2.92e-02 |
| isotonic | 1494 | 800.37 | 777.692 | +2.92e-02 |
| isotonic | 1791 | 800.37 | 777.692 | +2.92e-02 |
| isotonic | 2088 | 800.37 | 777.692 | +2.92e-02 |
| isotonic | 2385 | 1140.29 | 1140.29 | -1.82e-07 |
| isotonic | 2682 | 1140.29 | 1140.29 | -1.82e-07 |


**Central curve: max |relative difference| = 8.08e-05 → PASS.**

