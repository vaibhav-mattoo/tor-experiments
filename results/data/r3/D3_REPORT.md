# D3: B_c proportional to pool size (seeds 3000–3002, own guards for every scheme)

B_c = 1000 × n / 654 (c = 1000/654 ≈ 1.53 per relay; the exit pool scales in proportion), with the D2 setting (k=8, ρ̂ floor=0.02, real probe share (user decision)). Ours' guards: emulation (iii) at each size. Excess against the joint optimum first, the current metric second; 'late' = hours 3–4 (static) or from 30 min after the drop.

| relays | scheme | condition | excess, joint optimum (%) | p90 RTT, late (s) | RTT > 25 s, late (%) | overloaded relays / seed | excess, current metric (%) | recovered |
|---|---|---|---|---|---|---|---|---|
| 1500 | Final setting, B_c = 1000 | static σ=0.67 | 3.07 ± 0.50 | 31.57 ± 0.00 | 12.25 ± 3.22 | 32.0 ± 13.1 | 1.23 ± 0.07 |  |
| 1500 | Final setting, B_c = 1000 | 30–60 min after drop | 20.85 ± 4.36 | 31.57 ± 0.00 | 34.04 ± 0.91 | 194.0 ± 141.1 | 1.34 ± 0.33 | 3/3 |
| 1500 | Final setting, B_c = 2294 (∝ pool) | static σ=0.67 | 3.14 ± 0.53 | 31.57 ± 0.00 | 12.67 ± 3.85 | 35.3 ± 13.7 | 1.29 ± 0.06 |  |
| 1500 | Final setting, B_c = 2294 (∝ pool) | 30–60 min after drop | 20.83 ± 4.45 | 31.57 ± 0.00 | 34.29 ± 2.45 | 167.3 ± 78.6 | 1.33 ± 0.24 | 3/3 |
| 1500 | FlashFlow, own guards | static σ=0.67 | 1.42 ± 0.03 | 0.36 ± 0.00 | 0.11 ± 0.18 | 28.0 ± 4.3 | 1.42 ± 0.03 |  |
| 1500 | FlashFlow, own guards | 30–60 min after drop | 62.49 ± 1.32 | 61.60 ± 0.00 | 57.87 ± 0.76 | 400.7 ± 18.6 | 48.08 ± 1.15 | 0/3 |
| 3000 | Final setting, B_c = 1000 | static σ=0.67 | 3.15 ± 0.41 | 31.57 ± 0.00 | 13.36 ± 1.83 | 67.3 ± 20.1 | 1.16 ± 0.03 |  |
| 3000 | Final setting, B_c = 1000 | 30–60 min after drop | 22.83 ± 4.78 | 31.57 ± 0.00 | 35.78 ± 3.61 | 382.0 ± 280.8 | 1.53 ± 0.43 | 3/3 |
| 3000 | Final setting, B_c = 4587 (∝ pool) | static σ=0.67 | 3.29 ± 0.37 | 31.57 ± 0.00 | 13.59 ± 2.28 | 67.7 ± 16.9 | 1.31 ± 0.03 |  |
| 3000 | Final setting, B_c = 4587 (∝ pool) | 30–60 min after drop | 22.41 ± 4.58 | 31.57 ± 0.00 | 35.61 ± 2.15 | 325.7 ± 237.4 | 1.30 ± 0.13 | 3/3 |
| 3000 | FlashFlow, own guards | static σ=0.67 | 1.41 ± 0.06 | 0.38 ± 0.00 | 0.07 ± 0.09 | 47.0 ± 6.6 | 1.41 ± 0.06 |  |
| 3000 | FlashFlow, own guards | 30–60 min after drop | 62.48 ± 0.12 | 61.60 ± 0.00 | 57.92 ± 0.24 | 772.0 ± 49.9 | 47.92 ± 0.06 | 0/3 |


## Analytic real-network overhead (2026-10-02 consensus; at 9,357 relays the B_c ∝ pool rule gives B_c = 14307)

| setting | members_mid | members_exit | probes_per_member_mid | probes_per_member_exit | KBps_sent_per_member_mid | KBps_sent_per_member_exit | KBps_received_per_relay_mean | KBps_received_per_relay_max | network_share_pct | vs_all_chooser_pct | total_MBps |
|---|---|---|---|---|---|---|---|---|---|---|---|
| 9,357 relays, B_c = 14307 (∝ pool), k = 8 | 97.2 | 97.3 | 34848 | 23048 | 1393.6 | 921.6 | 38.56 | 514.4 | 0.7408 | 0.437 | 585.6 |
| B_c = 1000, k = 8 | 97.2 | 97.3 | 7592 | 7696 | 304.0 | 308.0 | 9.52 | 135.2 | 0.188 | 0.437 | 148.8 |
| c-cp median (B_c = 1000, k = 1) | 97.2 | 97.3 | 949 | 962 | 38.0 | 38.5 | 1.19 | 16.9 | 0.0235 | 0.437 | 18.6 |

## Reading (written after the run)

**With median-of-means (k = 8) and the median aggregate, recovery no longer degrades with size, even at a fixed B_c = 1000.**

| relays | 30–60 min after drop, current metric | seeds recovered |
|---|---|---|
| 1,500 | 1.3 % | 3/3 |
| 3,000 | 1.5 % | 3/3 |

N5 measured 31 % at 3,000 relays, on the trimmed-mean, k = 1 version. Making B_c proportional to pool size changes nothing within noise, and at 9,357 relays it would raise the real probe share from 0.19 % to 0.74 %. **Recommendation: drop the D3 rule and keep B_c = 1000.** D6 is unaffected, because the rule gives B_c = 1000 at 654 relays.

On the joint metric, Ours stays at about 3.1 % at both sizes against FlashFlow's 1.4 %.

The tail problem from D1 persists at every size: about 12–14 % of circuits have RTT > 25 s in hours 3–4, against 0.1 % for FlashFlow. The cause is the guard weights (emulation (iii)), not the size.

Seeds 3000–3002 only (n = 3).
