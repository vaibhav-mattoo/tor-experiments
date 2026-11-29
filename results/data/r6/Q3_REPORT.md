# Q3: speed-test capacity cap (tuning seeds 1000–1002; 12 h on 1000–1004)

Rule (pre-registered): Speed-test cap (cap_mode='speedtest'): every relay is speed-tested once per 24 h at a staggered offset (all once at start), measured = true capacity × LN(0, 0.056) (× cluster n for MirageFlow clusters; no other lever); position weights as for FlashFlow's own weights; cap π̄(u) ≤ e^θcap × measured position share, applied after the validity rule and share floor, then renormalised (capped water-fill). Variants: θcap = 0.25; θcap = 0.7; θcap = 0.25 with measured capacity as the initial reference. Tuning seeds 1000–1002 (12 h: 1000–1004). Adopt the variant with the lowest static σ = 0.67 joint excess among those with (i) favour probes a = 0.99 (false alarm 0.1): attacker middle and exit share each ≤ 2× the share in the same position under the passive attacker (same variant, same seeds); (ii) static σ = 0.67 joint ≤ the Q1 version (no cap, same seeds) + 0.3 pp; (iii) recovery (old metric) in all seeds; (iv) aligned switching joint excess ≤ the Q1 version + 1 pp. If none passes: report, do not adopt.

| arm | static σ=0 joint (%) | static σ=0.67 joint (%) | RTT > 25 s σ=0.67 (%) | switching joint (%) | drop 30–60 old (%) | recovery old (min) [seeds] | 12 h joint, first switch to end (%) [5 seeds] | extreme capture β=0.2 share (%) | favour probes a=0.95: mid / exit (%) | favour probes a=0.99: mid / exit (%) | MirageFlow n=20 share (%) | MirageFlow + favour probes a=0.95: mid / exit (%) | passive (fair share): mid / exit (%) | cap-bound violating updates |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| no cap (Q1 version) | 3.12 ± 0.08 | 3.10 ± 0.18 | 0.00 ± 0.00 | 10.11 ± 2.55 | 1.62 ± 0.01 | 15.00 ± 0.00 [3/3] | 15.20 ± 1.27 | 10.47 ± 0.46 | 43.42 ± 18.79 / 43.54 ± 19.69 | 60.23 ± 14.87 / 52.82 ± 12.65 | 4.76 ± 0.24 | 40.19 ± 15.09 / 53.20 ± 9.76 | 5.28 / 4.97 |  |
| cap θ=0.25 | 3.02 ± 0.11 | 3.00 ± 0.11 | 0.00 ± 0.00 | 15.03 ± 3.32 | 3.64 ± 0.35 | 28.33 ± 3.79 [3/3] | 27.99 ± 2.77 | 10.70 ± 1.10 | 6.94 ± 1.51 / 6.41 ± 0.31 | 6.93 ± 1.52 / 6.41 ± 0.30 | 38.71 ± 3.51 | 48.12 ± 3.63 / 49.03 ± 2.06 | 5.34 / 5.00 | 0/2304 |
| cap θ=0.7 | 3.13 ± 0.07 | 3.08 ± 0.04 | 0.00 ± 0.00 | 11.67 ± 2.58 | 1.63 ± 0.01 | 15.00 ± 0.00 [3/3] | 17.98 ± 1.17 | 10.69 ± 1.09 | 10.87 ± 2.38 / 10.05 ± 0.51 | 10.87 ± 2.37 / 10.06 ± 0.50 | 6.29 ± 4.41 | 42.23 ± 5.61 / 48.73 ± 1.70 | 5.37 / 4.96 | 0/2304 |
| cap θ=0.25, initial reference = measured capacity | 3.04 ± 0.11 | 3.24 ± 0.05 | 0.00 ± 0.00 | 15.15 ± 3.33 | 3.60 ± 0.32 | 23.00 ± 0.00 [3/3] | 28.03 ± 2.60 | 10.67 ± 1.16 | 6.93 ± 1.52 / 6.41 ± 0.30 | 6.93 ± 1.53 / 6.41 ± 0.30 | 38.70 ± 3.51 | 48.91 ± 3.98 / 46.98 ± 2.41 | 5.40 / 4.98 | 0/2304 |


Conditions (i) favour probes a=0.99 ≤ 2× fair share, (ii) static ≤ no cap + 0.3 pp, (iii) recovery in all seeds, (iv) switching ≤ no cap + 1 pp:

- cap θ=0.25: ['yes', 'yes', 'yes', 'no']
- cap θ=0.7: ['no', 'yes', 'yes', 'no']
- cap θ=0.25, initial reference = measured capacity: ['yes', 'yes', 'yes', 'no']


**Decision: none passes; the cap is not adopted.**


## Speed-test traffic on the real network (analytic)

| quantity | value |
|---|---|
| relays tested per day | 9357 |
| test length per relay (s), once per 24 h | 30 |
| speed-test bytes per day, whole network (TB) | 4.74 |
| share of relay-carried bytes per day (50 % utilisation) (%) | 0.069 |
| mean concurrent tests (relays under test at any time) | 3.25 |
| largest relay: test rate (MB/s) for 30 s | 140.1 |

