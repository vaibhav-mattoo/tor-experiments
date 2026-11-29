# A5: synchronised speed-test cap (A4 choice, tuning seeds)

Rule (pre-registered): A5 (as registered in round 7) on the A4 choice: synchronised speed test, θcap ∈ {0.7, 1.0} × (i) daily (30-s test, error LN(0.056), cap from the latest test) and (ii) every 2.5-min period (0.15-s test, error LN(0.79), cap from exp(mean log) of the last 24 tests). Test traffic and feasibility use Shadow's 1.1 MB/s per circuit (a test needs ⌈c_u / 1.1 MB/s⌉ parallel circuits): the every-period variant is marked infeasible, and cannot be adopted, if its real-network test traffic exceeds 0.2 % of relay-carried bytes. Adopt the feasible variant with the lowest static joint excess among those with: favour probes a = 0.99 middle and exit shares each ≤ 2.5× passive; MirageFlow n = 20 + favour probes a = 0.95 likewise ≤ 2.5×; MirageFlow n = 20 each ≤ 2× passive; aligned switching joint ≤ no cap + 1.5 pp; recovery (old metric) in all seeds. If none: no cap.

| arm | feasible | static joint (%) | RTT > 25 s (%) | static delay (%) | switching joint (%) | recovery old (min) [seeds] | favour probes a=0.99 mid / exit (%) | MirageFlow n=20 mid / exit (%) | MirageFlow + favour probes a=0.95 mid / exit (%) | extreme capture β=0.2 share (%) | passive mid / exit (%) |
|---|---|---|---|---|---|---|---|---|---|---|---|
| no cap (A4 choice) |  | 8.77 ± 1.16 | 0.000 ± 0.000 | 40.17 ± 12.34 | 19.42 ± 3.36 | 8.00 ± 0.00 [3/3] | 99.59 ± 0.21 / 99.87 ± 0.05 | 5.85 ± 1.15 / 4.98 ± 0.98 | 97.94 ± 3.60 / 98.71 ± 3.51 | 11.04 ± 0.95 | 4.92 / 5.10 |
| cap θ=0.7, daily | yes | 8.44 ± 0.64 | 0.009 ± 0.038 | 37.18 ± 3.73 | 19.39 ± 2.90 | 8.00 ± 0.00 [3/3] | 10.70 ± 1.98 / 10.02 ± 0.45 | 5.57 ± 1.28 / 4.64 ± 1.21 | 10.71 ± 1.98 / 10.02 ± 0.45 | 11.31 ± 1.35 | 4.90 / 5.08 |
| cap θ=1.0, daily | yes | 8.58 ± 1.16 | 0.000 ± 0.000 | 37.57 ± 7.51 | 19.18 ± 2.90 | 8.00 ± 0.00 [3/3] | 14.45 ± 2.68 / 13.52 ± 0.63 | 5.55 ± 1.39 / 4.64 ± 1.24 | 14.45 ± 2.63 / 13.52 ± 0.63 | 11.35 ± 1.32 | 4.97 / 5.08 |
| cap θ=0.7, every period | yes | 8.62 ± 0.26 | 0.000 ± 0.000 | 36.16 ± 2.75 | 19.26 ± 3.27 | 8.33 ± 1.43 [3/3] | 11.03 ± 2.52 / 9.81 ± 1.25 | 5.43 ± 1.28 / 4.58 ± 1.31 | 11.04 ± 2.50 / 9.82 ± 1.26 | 11.32 ± 1.10 | 4.86 / 5.15 |
| cap θ=1.0, every period | yes | 8.71 ± 0.52 | 0.000 ± 0.000 | 37.93 ± 4.37 | 19.16 ± 3.23 | 8.00 ± 0.00 [3/3] | 14.89 ± 3.39 / 13.26 ± 1.72 | 5.35 ± 0.82 / 4.60 ± 1.31 | 14.90 ± 3.39 / 13.25 ± 1.69 | 11.24 ± 1.13 | 4.88 / 5.07 |


Conditions (feasible, favour probes ≤ 2.5×, combined ≤ 2.5×, MirageFlow ≤ 2×, switching ≤ no cap + 1.5 pp, recovery):

- cap θ=0.7, daily: ['yes', 'yes', 'yes', 'yes', 'yes', 'yes']
- cap θ=1.0, daily: ['yes', 'no', 'no', 'yes', 'yes', 'yes']
- cap θ=0.7, every period: ['yes', 'yes', 'yes', 'yes', 'yes', 'yes']
- cap θ=1.0, every period: ['yes', 'no', 'no', 'yes', 'yes', 'yes']


**Decision: adopt cap θ=0.7, daily.**


## Test traffic and feasibility on the real network (analytic; 2026-10-02 consensus, relay-carried bytes = 50 % of capacity)

| schedule | test bytes per day (TB) | share of relay-carried bytes (%) | parallel circuits per relay test (1.1 MB/s each): median / p90 / max | synchronised slot: total test throughput (Gbit/s) / per member of 100 | feasible (≤ 0.2 %) |
|---|---|---|---|---|---|
| daily, 30 s per relay | 4.74 | 0.0694 | 12 / 33 / 128 | 1265 / 12.6 | yes |
| every 2.5-min period, 0.15 s per relay | 13.66 | 0.2000 | 12 / 33 / 128 | 1265 / 12.6 | yes |


A synchronised slot tests every relay at once: the committee must source the whole network's capacity during the slot (row above), which no 100-member committee can; the staggered alternative loses the MirageFlow defence.

