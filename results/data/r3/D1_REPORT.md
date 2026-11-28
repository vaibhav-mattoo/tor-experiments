# D1: latency-tail diagnosis (σ = 0.67, own guards, seeds 3000–3009)

Overloaded = share of circuits whose RTT exceeds 25 s (backlogged). 'whole' = the whole 4-h run, as in N3; 'h3-4' = hours 3–4 (the headline window). Paired t-tests against FlashFlow (own guards).

| guard weights / variant | excess σ=0.67 (%) | p50 whole (s) | p90 whole (s) | overloaded whole (%) | p50 h3-4 (s) | p90 h3-4 (s) | overloaded h3-4 (%) | p90 whole vs FlashFlow | overloaded whole vs FlashFlow | p90 h3-4 vs FlashFlow | overloaded h3-4 vs FlashFlow |
|---|---|---|---|---|---|---|---|---|---|---|---|
| (i) whole 4-h warm-up average | 1.50 ± 0.03 | 0.28 ± 0.00 | 10.19 ± 9.35 | 8.50 ± 1.79 | 0.27 ± 0.00 | 3.76 ± 6.99 | 5.82 ± 1.82 | +9801 ms, p = 0.042 | +8.39 pp, p = 0.000 | +3377 ms, p = 0.303 | +5.71 pp, p = 0.000 |
| (ii) last hour of the 4-h warm-up | 1.50 ± 0.03 | 0.29 ± 0.01 | 31.57 ± 0.00 | 14.33 ± 1.64 | 0.28 ± 0.00 | 22.61 ± 10.33 | 11.80 ± 1.81 | +31186 ms, p = 0.000 | +14.21 pp, p = 0.000 | +22223 ms, p = 0.001 | +11.69 pp, p = 0.000 |
| (iii) last 4 h of a 12-h warm-up | 1.50 ± 0.03 | 0.29 ± 0.01 | 31.46 ± 0.25 | 14.69 ± 2.05 | 0.28 ± 0.00 | 25.50 ± 9.16 | 12.20 ± 2.23 | +31077 ms, p = 0.000 | +14.58 pp, p = 0.000 | +25114 ms, p = 0.000 | +12.08 pp, p = 0.000 |
| (i) + ρ̂>1, T=10 s | 1.50 ± 0.03 | 0.28 ± 0.00 | 7.91 ± 9.06 | 7.85 ± 1.83 | 0.27 ± 0.00 | 5.33 ± 7.60 | 5.49 ± 1.85 | +7522 ms, p = 0.093 | +7.74 pp, p = 0.000 | +4946 ms, p = 0.175 | +5.38 pp, p = 0.000 |
| (i) + ρ̂>1, T=150 s | 1.50 ± 0.03 | 0.28 ± 0.00 | 12.16 ± 10.60 | 8.59 ± 2.23 | 0.27 ± 0.00 | 3.78 ± 6.99 | 6.05 ± 2.34 | +11773 ms, p = 0.033 | +8.48 pp, p = 0.000 | +3392 ms, p = 0.301 | +5.94 pp, p = 0.000 |
| (iii) + ρ̂>1, T=10 s | 1.50 ± 0.03 | 0.29 ± 0.01 | 31.46 ± 0.25 | 14.38 ± 1.80 | 0.28 ± 0.00 | 25.51 ± 9.15 | 12.15 ± 2.04 | +31077 ms, p = 0.000 | +14.27 pp, p = 0.000 | +25121 ms, p = 0.000 | +12.03 pp, p = 0.000 |
| (iii) + ρ̂>1, T=150 s | 1.50 ± 0.03 | 0.29 ± 0.01 | 31.26 ± 0.72 | 14.48 ± 1.98 | 0.28 ± 0.00 | 25.45 ± 9.23 | 11.90 ± 2.17 | +30870 ms, p = 0.000 | +14.37 pp, p = 0.000 | +25063 ms, p = 0.000 | +11.78 pp, p = 0.000 |
| FlashFlow, own guards | 1.43 ± 0.02 | 0.25 ± 0.00 | 0.39 ± 0.00 | 0.11 ± 0.10 | 0.25 ± 0.00 | 0.39 ± 0.00 | 0.12 ± 0.11 | nan | nan | nan | nan |


## Relays with ρ > 1 in ≥ 25 % of the rounds of hours 3–4, mean load split by position (per capacity)

| guard weights | overloaded_relays_per_seed | guard_load_over_c | middle_load_over_c | exit_load_over_c | background_over_c | probes_over_c | guard_share_of_load | guard_weight_over_capacity_share | middle_ref_over_capacity_share |
|---|---|---|---|---|---|---|---|---|---|
| (i) whole 4-h warm-up average | 8.4 | 1.063 | 0.0 | 0.008 | 0.0 | 0.0 | 0.988 | 4.126 | 0.0 |
| (ii) last hour of the 4-h warm-up | 14.7 | 1.1 | 0.0 | 0.0 | 0.0 | 0.0 | 1.0 | 4.335 | 0.0 |
| (iii) last 4 h of a 12-h warm-up | 14.7 | 1.106 | 0.0 | 0.0 | 0.0 | 0.0 | 1.0 | 4.404 | 0.0 |

## Diagnosis (written after the run)

**The hypothesis is wrong in direction.** Averaging over a later or longer window makes the tail worse, not better. Overloaded share in hours 3–4: (i) 5.8 %, (ii) 11.8 %, (iii) 12.2 %. Overloaded relays per seed: 8.4 / 14.7 / 14.7.

**Every overloaded relay is overloaded by guard traffic alone.** One relay in 84 is the exception. On the rest, hours 3–4 look like this:
- **Load:** guard load is 1.05–1.10 × capacity; middle and exit load are 0. The middle reference has already moved them to zero share.
- **Guard weight:** 3.2–4.5 × the relay's capacity share. These weights are the warm-up's averaged middle reference.

**Mechanism.** The middle reference does not track capacity. It tracks *spare* capacity after guard load: it water-fills the middle traffic.
1. In the warm-up, guards come from the consensus weights. Relays that carry little guard load there get middle shares well above their capacity share.
2. Copying that reference into guard weights sends those relays about 4 × their fair guard load. Guard traffic is about a third of all traffic and the network runs near 0.8 utilisation, so 4 × 0.27 ≈ 1.07 × capacity from guard load alone.
3. Better-converged references, (ii) and (iii), concentrate more sharply on spare capacity, so they overload more relays.

The fixed point of "guard weight = average middle reference" is not capacity-proportional. On a 30-day cycle it would oscillate: the overloaded relays lose middle share, then guard weight in the next average, and the error moves elsewhere.

**Why excess does not show it.** F* is the optimum *given* the guard load, so guard-load overload is in F* as well as F. Excess stays at 1.50 % in every arm while the RTT tail explodes. The own-guard excess numbers therefore flatter Ours whenever its guard weights are bad. FlashFlow's own guards are capacity-proportional, which is why its tail is 0.1 %.

**ρ̂ > 1 does not help.** No significant change at either T. Those relays already get zero middle and exit share, so the learner has nothing left to remove. The fix has to be in the guard weights.

**Candidate fixes (not run; listed for the next round):**
- guard weight ∝ the relay's averaged *total* load share under the reference (guard + middle + exit), which water-filling makes ∝ capacity × fill level;
- or ∝ the committee's capacity estimate (π̄(u) plus u's current guard load share).

**Headline emulation for D6** stays (iii), as pre-registered: it is the most faithful steady-state model of the rule as designed, and the worse one.
