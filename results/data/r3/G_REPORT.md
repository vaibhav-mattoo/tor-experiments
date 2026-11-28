# G: guard-weight fixes (EXPLORATORY, kept out of D6)

Base version c-cp median; guards from each candidate's 30-day average, emulated as in (iii) (last 4 h of a 12-h warm-up on the same seed); seeds 3000–3009. g1 = expected total load N·(guard share + middle reference + exit reference) from public shares; g2 = g1 / ρ̂, ρ̂ = median of the committee's latest readings per relay with the backlog option (ρ̂ up to 4, T = 10 s; also used by the members' loss in that arm). Both restricted to Guard-flag relays.

Rule (fixed before the run): g2 removes the guard overload if, at σ = 0.67, overloaded relays (ρ > 1 in ≥ 25 % of the rounds of hours 3-4) average ≤ 1 per seed AND circuits with RTT > 25 s in hours 3-4 are ≤ 1 %; then drop and hourly switching are rerun with g2 (and with the current rule and FlashFlow for comparison).

**g2 removes the guard overload: YES.**

| scheme | condition | excess, joint optimum (%) | p90 RTT, late window (s) | RTT > 25 s, late window (%) | overloaded relays / seed | excess, current metric (%) | joint excess − FlashFlow | p90 − FlashFlow | recovery (min) [seeds] |
|---|---|---|---|---|---|---|---|---|---|
| current rule: averaged middle reference | σ=0 | 1.70 ± 0.05 | 0.38 ± 0.00 | 0.65 ± 0.48 | 2.0 ± 1.1 | 1.56 ± 0.01 | +0.27 pp, p = 0.000 | -9 ms, p = 0.010 |  |
| current rule: averaged middle reference | σ=0.67 | 3.38 ± 0.19 | 25.50 ± 9.16 | 12.20 ± 2.23 | 14.7 ± 2.2 | 1.50 ± 0.03 | +1.95 pp, p = 0.000 | +25114 ms, p = 0.000 |  |
| current rule: averaged middle reference | switch | 6.58 ± 0.52 | 31.57 ± 0.00 | 16.30 ± 2.35 | 31.1 ± 3.6 | 2.71 ± 0.16 | -2.64 pp, p = 0.000 | +4375 ms, p = 0.186 |  |
| current rule: averaged middle reference | drop | 25.52 ± 2.94 | 31.57 ± 0.00 | 35.05 ± 2.74 | 56.8 ± 5.1 | 1.26 ± 0.05 | -36.57 pp, p = 0.000 | -30028 ms, p = 0.000 | 13.00 ± 0.00 [10/10] |
| g1: averaged expected total load | σ=0 | 5.26 ± 0.08 | 1.20 ± 0.00 | 0.00 ± 0.00 | 0.7 ± 0.5 | 1.64 ± 0.01 | +3.83 pp, p = 0.000 | +812 ms, p = 0.000 |  |
| g1: averaged expected total load | σ=0.67 | 5.54 ± 0.23 | 1.22 ± 0.02 | 1.24 ± 0.94 | 2.3 ± 0.8 | 1.63 ± 0.01 | +4.11 pp, p = 0.000 | +834 ms, p = 0.000 |  |
| g1: averaged expected total load | switch | 7.97 ± 0.44 | 1.47 ± 0.19 | 5.79 ± 0.94 | 29.3 ± 2.9 | 3.54 ± 0.21 | -1.24 pp, p = 0.006 | -25729 ms, p = 0.000 |  |
| g1: averaged expected total load | drop | 23.25 ± 1.37 | 33.99 ± 0.27 | 36.98 ± 0.61 | 278.5 ± 4.9 | 12.33 ± 0.63 | -38.85 pp, p = 0.000 | -27606 ms, p = 0.000 | – [0/10] |
| g2: averaged capacity estimate (expected load / ρ̂, ρ̂ > 1 allowed) | σ=0 | 5.29 ± 0.11 | 1.19 ± 0.01 | 0.14 ± 0.21 | 0.7 ± 0.3 | 1.64 ± 0.01 | +3.86 pp, p = 0.000 | +808 ms, p = 0.000 |  |
| g2: averaged capacity estimate (expected load / ρ̂, ρ̂ > 1 allowed) | σ=0.67 | 6.59 ± 2.55 | 1.23 ± 0.03 | 0.37 ± 0.77 | 0.7 ± 0.6 | 1.63 ± 0.04 | +5.16 pp, p = 0.001 | +843 ms, p = 0.000 |  |
| g2: averaged capacity estimate (expected load / ρ̂, ρ̂ > 1 allowed) | switch | 8.94 ± 2.55 | 4.55 ± 2.97 | 4.35 ± 0.94 | 26.5 ± 2.7 | 3.59 ± 0.31 | -0.27 pp, p = 0.829 | -22647 ms, p = 0.000 |  |
| g2: averaged capacity estimate (expected load / ρ̂, ρ̂ > 1 allowed) | drop | 18.63 ± 11.29 | 61.60 ± 0.00 | 76.01 ± 1.02 | 271.2 ± 5.1 | 3.35 ± 0.28 | -43.47 pp, p = 0.000 | +0 ms, p = 1.000 | 21.80 ± 4.83 [10/10] |
| FlashFlow, own guards | σ=0 | 1.43 ± 0.02 | 0.39 ± 0.00 | 0.12 ± 0.11 | 11.8 ± 1.8 | 1.43 ± 0.02 |  |  |  |
| FlashFlow, own guards | σ=0.67 | 1.43 ± 0.02 | 0.39 ± 0.00 | 0.12 ± 0.11 | 11.8 ± 1.8 | 1.43 ± 0.02 |  |  |  |
| FlashFlow, own guards | switch | 9.21 ± 0.66 | 27.20 ± 6.91 | 11.41 ± 1.11 | 69.1 ± 6.2 | 8.55 ± 0.64 |  |  |  |
| FlashFlow, own guards | drop | 62.10 ± 0.89 | 61.60 ± 0.00 | 57.69 ± 0.31 | 173.7 ± 7.0 | 47.56 ± 0.48 |  |  | – [0/10] |

## Reading (written after the run)

**Static, σ = 0.67: g1 and g2 remove the backlog but do not match FlashFlow.**

| | RTT > 25 s | overloaded relays / seed | joint excess | p90 RTT |
|---|---|---|---|---|
| current rule | 12.2 % | 14.7 | 3.4 % | 25 s |
| g1 | 1.2 % | 2.3 | 5.5 % | 1.2 s |
| g2 | 0.4 % | 0.7 | 6.6 % | 1.2 s |
| FlashFlow (own guards) | 0.1 % | — | 1.4 % | 0.39 s |

- g1 and g2 move guard load off the relays that were overloaded, so few relays are backlogged.
- But the guard weights are still not capacity-proportional, so many relays run near the ρ cap.
- Even at σ = 0, g1 and g2 sit at 5.3 % joint excess; the current rule is at 1.7 %.

**Drop and hourly switching** (rerun because g2 met the pre-set criterion):
- **For Ours, the tail is dominated by guard traffic locked onto relays whose capacity changed.** Ours' guards are drawn once and never expire in these runs, and no position-learning rule can move guard load.
- **FlashFlow's tail has a different cause.** With own guards it re-draws every client's guard whenever its weights update, but its weights lag the capacity change by hours (its own measurement schedule).
- **Drop**, RTT > 25 s: 35 % (current rule), 37 % (g1), 76 % (g2), 58 % (FlashFlow).
- **Recovery after the drop:** g1 never recovers (0/10 seeds); g2 recovers in 22 min (10/10).
- **The joint-optimum excess** is about 19–26 % for Ours and 62 % for FlashFlow. The joint optimum moves guards instantly; Ours cannot move them at all, and FlashFlow only at its next measurement.

**Metric caveat.** FlashFlow shows 11.8 "overloaded relays" per seed at σ = 0 with only 0.1 % of circuits above 25 s. Its relays hover at ρ ≈ 1 with short queues. The overloaded-relay count (ρ > 1 in ≥ 25 % of rounds) is therefore not a tail measure by itself; read it with the RTT columns.

**Conclusion.** Neither candidate is a drop-in fix.
- g2 meets the pre-set backlog criterion, at about +3 to +5 pp of joint excess and a p90 near 1.2 s.
- The open problem is a guard weight that tracks capacity, not spare capacity or load.
- With guards that never rotate, capacity changes leave Ours with overloaded guard relays. A realistic test needs guard rotation, which D4 measures.
