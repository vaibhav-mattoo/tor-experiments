## Contradictions and surprises

1. **Efficiency is far from the preliminary 1.8 %.** With realistic consensus error (σ = 0.67, 300 relays) the paper
   scheme is at ≈ 11 % excess (A1), against 1.8 % for v2 (self-reported fullness) and 73 % for vanilla; median latency
   1.4 s vs 0.30 s for v2. None of the five ablations moves it by more than a few points (A5), and neither does η × 16.
   Diagnosis (tuning seeds, `diag_*.csv`, targeted runs in the log): the learners hardly leave the prior within 2 h at the
   stable step. With constant-step Hedge on delays capped at X_max = 10 s, moderate queueing differences (10–100 ms) are
   ≈ 0.1–1 % of the loss range and barely move lists at η = 0.3, while multi-second backlog readings make larger η overshoot.
   Removing either effect alone does not help (queueing-only loss 11.5 %; probing every relay 12.1 %; a cap of 0.1–1 s with
   full delay 10–33 %; no band 12.0 %). Together — probe every relay, queueing-only loss, X_max = 1 s, η = 3, θ₁ = 0.5 — the
   excess falls to 4.1 %. So the gap comes from the loss's dynamic range under one constant step, not from the band,
   budget, probes or committee. The paper's Theorem 5.2 part 1 term ν(Ā_p − Ā) (learning on delay rather than marginal
   delay) is not the main cause here: removing propagation from the loss changes nothing at the default cap.
2. **Stability bound.** Prop. 5.5's η_max with D′ = the largest delay slope in the pool is ≈ 5·10⁻⁵ (300 relays) because
   one tiny relay near saturation sets D′. Under it the scheme does not learn (67 % excess an hour after a step). The
   potential Φ (with the delay the readings measure) never rose for η ≤ 0.3 (6 000× the bound) and rose in 30–48 % of
   windows for η ≥ 1, with visible oscillation in recovery (A2). The bound is valid but loose by ~4 orders of magnitude;
   the observed stability threshold lies between 0.3 and 1. At 654 relays the strict bound is ≈ 5·10⁻⁶, below every grid value, so the
   "η_bound" arm uses the smallest grid value (10⁻⁴; 69 % excess an hour after the step); the best η is again 0.3
   (13.4 %), where Φ rose in 4 % of windows, against 51–69 % for η ≥ 1.
3. **Recovery estimate.** The paper's ln F/θ estimate (32 min middle, 16 min exit) cannot be checked against "within 5 %
   excess" because the scheme's steady state is ≈ 11 %; it returns within 5 pp of its own pre-step level after ≈ 32 min
   (A2), consistent with the estimate. v2 reaches ≤ 5 % in ≈ 32 min.
4. **Interval regret (Lemma 5.3).** Empirical regret is 15–100× below the bound, but for τ ≥ 12 windows at the middle
   position (θ₁ = 0.25) no fixed list stays within the moving limits for the whole interval, so the lemma is vacuous there.
5. **Guard discovery is real, within the bound.** At 654 relays an adversary that knows every published list and
   links n circuits of a client names its guard (top-1) in 25 % of cases after 200 circuits and 90 % after 1 000,
   against 3.4 % for vanilla's prior. Realised KL is 0.012 nats/circuit (worst case 0.031). Queueing-only loss leaks
   the same, so the leakage comes from per-guard differences in lists (probe noise), not from propagation delay.
   The paper's statement that "the real leakage is smaller" holds against the worst-case bound, but the absolute
   leakage at n ≈ 1 000 is large.
6. **Compromise unchanged.** Circuits with both ends adversarial: 0.97 % vs 0.94 % for vanilla at β = 0.1 (within CI).
7. **Budget hardly matters for capture.** With witness enforcement, colluders stay at their capacity share (≈ 10 %) at
   β = 10–30 % with or without the budget (A3); without enforcement they reach 16–23 %. Theorem 6.4's bound was never
   violated (measured/bound ≤ 0.36), with or without the budget.
8. **Probes and fake readings: confirmed.** Internal buffering attracts 84 % of selections under self-report and ≈ 5.7 %
   (its capacity share) under probes; dropping and selective DoS are penalised (exit share 0.2 % under selective DoS vs
   39 % for v2, which also loses 37 % of circuits).
9. **Long runs (C1, 12 h): attraction keeps growing slowly, within the bound.** With hourly switches and 20 %
   Byzantine choosers, colluders' share rises from 10.0 % (h 0–3) to 11.6 % (h 9–12), and the cumulative excess load on
   A grows ≈ 3× faster per hour in the second 6 h than in the first, while staying below Theorem 6.4's bound in every
   seed. Excess itself rises from 17 % to 28 % over 12 h, but v2 drifts the same way (4 % → 8 %) and the attack adds
   only ≈ 0.5 pp, so the drift comes from the long capacity-switching process (multipliers redraw every hour within
   [0.15, 4]); not diagnosed further.
10. **Negative excess under killed circuits.** Under selective DoS and heavy dropping, v2's excess is negative: the
   killed circuits' load is not carried, so the realised cost is below the optimum computed for all offered circuits.
   Compare failed circuits (36.7 % for v2 vs 0.2 % for probes under selective DoS), not excess, in those rows.
11. **Simulator latency tails.** p90/p99 latencies of 20–60 s come from the simulator's backlog model (overloaded relays
   carry up to 3 rounds of backlog, 10 s each); they are a property of the model, not of Tor.
