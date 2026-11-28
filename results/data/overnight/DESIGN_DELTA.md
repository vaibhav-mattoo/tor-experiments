# Design delta: the N3 version against `main.tex`

> Superseded by `results/data/r3/DESIGN_DELTA.md` (round-3 final version).

The N3 version is chosen on tuning seeds by the rule in `overnight.py`.

- **Code:** scheme `ours_c1` with the following options.

  ```
  probe_timing = lifetime, committee_probe = True, cp_budget = 1000, committee_size = 100,
  ref_theta_guard = ref_theta_middle = 0.25, aggregate_rule = trimmed_mean (trim 0.25), ref_period = 15 rounds (2.5 min),
  loss = logutil, eta = 1.0
  ```

- **Paths that implement it:**
  - `regretor/schemes/paper.py`, `_cp_step` and `_cp_draw`;
  - `_util_readings`;
  - `PaperPool.probe_q`, its committee branch;
  - `_committee` with `seats=`.

- **Guards** come from the middle reference averaged over a 4-hour warm-up (`guard_weights`), only in the "own guards" rows of the N3 report.

This file describes what the code does, not what a paper could add.

## 1. What the version does

1. **Routing.**
   - Clients draw the middle *and* the exit from the shared reference at each position (`aggregate`).
   - Guards are drawn in proportion to the long-run average of the middle reference ("Guard Selection", unchanged in spirit).
   - There are no per-chooser lists that clients sample.
2. **Committee.**
   - For each reference period (2.5 min) and each position, 100 seats are drawn with replacement:
     - guard position: in proportion to guard weight;
     - exit position: in proportion to the current middle reference.
   - The seats for the next period are drawn when the current period's reference is set.
   - Only seated, honest choosers probe. Non-members send no probes.
3. **Probing.**
   - A member probes successor u with probability q(u) = min(1, max(1000·π̄(u), 0.002)) per window.
   - Probe timing is "lifetime": the probe circuit lives U(60, 600) s, and its echo is timed at a uniform point in that life.
   - A reading arrives when the echo returns, often after the member's term. Only readings that arrive during the term are used: about 55 % in the smoke test.
4. **Reading → utilisation.**
   - Per probed hop, the geo-corrected queueing residual q̂ = queueing delay + (true − predicted) leg propagation gives ρ̂ = clip(1 − d₀/max(q̂, d₀), 0, 1), with d₀ the base service time.
   - Only the chooser's own next hop counts.
   - A failed probe reads ρ̂ = 1.
5. **Proposal.**
   - Each member keeps its last ρ̂ per successor and computes L(u) = ln(ρ̂(u)/ρ̄), where:
     - ρ̂ is clipped to [0.02, 1];
     - ρ̄ is the reference-weighted mean;
     - a successor not yet read gets a neutral loss.
   - At the end of the period it proposes π̄·exp(−η·L) with η = 1, projected by KL into [e^{−0.25} π̄, e^{0.25} π̄].
   - A one-step update from the reference, with no memory across periods: there is no Hedge and the lists do not accumulate.
   - Under these settings the loss uses **no importance weighting, no control variate and no clipping of ηℓ̂**; q(u) only decides which relays a member reads.
6. **Aggregate.**
   - The new reference is the seat-weighted coordinate-wise mean of members' proposals with 25 % of the seat weight trimmed at each end, renormalised.
   - Dishonest members propose a skewed list:
     - projected into the band ("persistent");
     - or unprojected ("extreme" / "bait-and-switch").

## 2. What it makes unnecessary, relative to `main.tex`

| Item in `main.tex` | Status in the N3 version |
|---|---|
| Per-chooser committed lists sampled by clients (Design › "Committed Lists and the Reference", "Circuit Construction" leaves with paths, cosigning / witnesses) | **Unnecessary.** Clients sample the reference only; members' proposals are committee inputs, not routing lists. |
| Earned-share budget (Design › Learning Algorithm credit paragraph; Lemma `lem:budget`; γ, Γ) | **Unnecessary** (no persistent lists to hold at a band edge). |
| Guards' band θ₁ and middles' band θ₂ | **Replaced** by one proposal band θ_p = 0.25 at both positions. |
| Hedge with cumulative losses (Algorithm 1), step η = 10 | **Replaced** by a one-step multiplicative update from the reference, η = 1. |
| Control-variate estimator, importance weighting, clipping of ηℓ̂ at −1, X_max scaling of the loss | **Unnecessary.** The loss is a log-utilisation ratio; X_max only caps the raw reading. |
| Every guard and every relay probes (B = 250 per chooser per window; 0.44 % of real traffic) | **Replaced** by ~100 members per position per period with B_c = 1000: 0.024 % of carried traffic, 38 KB/s sent per member, 1.2 KB/s received per relay on average (analytic, 2026-10-02 consensus). |
| Guard-discovery theorem (`thm:guarddisc`) and Evaluation › Guard Discovery | **Unnecessary.** Hop choice does not depend on the guard; the guessing rate equals Tor's (3.6 %). |
| Prop. `prop:selection` (a list redirects at most tanh(θ/2) of circuits) | **Changes meaning:** it bounds a member's proposal, not any client's choice. |
| No-regret guarantees (`thm:netregret`, `thm:efficiency`, `lem:regret`) | **No longer apply as stated.** The update is a one-step proportional response from the reference, not a no-regret learner; a fixed-point / convergence argument for the reference dynamics would be needed. |
| Stability (`prop:stable`, step-size bound) | **No longer apply as stated** (different update). The simulator shows no oscillation at η = 1 (N2). |
| Probes theorem (`thm:probes`: readings unbiased for the first exchange's cost-to-go) | **Weakened.** The log loss is not linear in the reading (Jensen), so a reading that skips the queue with probability f is no longer unbiased. Favour-new at f = 0.5 reaches 33 % of middles (N3). |
| Theorem 6.4 (`thm:cumulative`) and Lemma `lem:noherding` | **Assumptions change.** Theorem 6.4 is violated (8–10 of 10 seeds for bait-and-switch / extreme); the drift-lemma-corrected bound holds (0 of 10). The drift lemma itself is about a median and **fails per step for the trimmed mean** (N3 drift table). |
| Prop. `prop:reference` (committee median within e^{2θ}) | **Needs restating** for the trimmed mean; dishonest seat fractions above 25 % (seen: up to 38 %) leave the trimmed window. |

## 3. What it adds or changes

| Added / changed | Where | Parameters |
|---|---|---|
| Committee-only probing (members drawn per period; only they probe; next committee drawn at period end) | `_cp_draw`, `_cp_step`, `_schedule` | committee size 100 seats per position; period 2.5 min |
| Per-member probe allocation q = min(1, max(B_c·π̄, q_min)) | `PaperPool.probe_q` | B_c = 1000, q_min = 0.002 |
| Lifetime probe timing (echo at a random point of a held circuit) | `dummy_load`, deferred readings | lifetime U(60, 600) s |
| Utilisation estimate from the geo-corrected residual | `_util_readings` | d₀ = base service time (robust to ±50 %: static 1.37 / 1.45 % vs 1.38 %) |
| Log-ratio loss and one-step proportional update | `_cp_step` (`logutil`) | η = 1, ρ̂ clip [0.02, 1] |
| Seat-weighted 25 % trimmed-mean aggregate | `band.weighted_trimmed_mean_reference` | trim 0.25 |
| Guard weights from the averaged middle reference (evaluation of steady state) | `guard_weights` | 4-h average (stands in for 30 days) |

## 4. Open problems this version leaves (from N3)

- **Robust aggregation.** The trimmed mean lets bait-and-switch and extreme lists reach 14 % capture and blow up excess in some seeds, while the median configs in N1 (delay loss, tuning seeds) stayed at 11.7–12.0 % worst-case capture. A median (or a trim matched to the dishonest seat fraction) is the obvious next test.
- **Favour-new at high f.** A one-step update from single readings is vulnerable when many readings skip the queue. Averaging several readings per relay per member before the log, or giving members memory across periods, would address it; neither is implemented.
- **Theory.** No-regret, stability and the median drift lemma do not cover this update and aggregate. A convergence argument for the reference dynamics, and a drift bound for the trimmed mean, are both needed.
