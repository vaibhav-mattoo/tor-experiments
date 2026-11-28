# Design delta: the round-3 final version (D6) against `main.tex`

This file supersedes `results/data/overnight/DESIGN_DELTA.md`, which described the trimmed-mean N3 version. It describes what the code does, not what a paper could add. Section and label names refer to `main.tex`; `main.tex` itself is unchanged.

## 0. The version

- **Scheme `ours_c1` with these options:**

  ```
  probe_timing = lifetime, committee_probe = True, committee_size = 100, cp_budget = 1000,
  ref_theta_guard = ref_theta_middle = 0.25, aggregate_rule = median, ref_period = 15 rounds (2.5 min),
  loss = logutil, eta = 1.0, mom_k = 8, rho_floor = 0.02
  ```

  Simulator runs use `probe_size = 0.0034` (the real network's probe share; see §3).
- **Choice of k = 8 (median-of-means slots).** This was the user's decision after D2b. It deviates from the pre-registered 0.2 pp cost rule, whose fallback was k = 2. k = 8 is the only setting that holds favour-new at f = 0.8.
- **B_c.** D3's "B_c ∝ pool size" rule is not needed. With median-of-means, recovery holds at 3,000 relays with B_c = 1000 (D3). At 654 relays the rule gives 1000 anyway.
- **Guards (evaluation only).** Guards are drawn from the middle reference averaged over the last 4 h of a 12-h warm-up, emulation (iii), which stands in for the 30-day average. D1 and G show this rule is a weakness (§4).
- **Code paths:**
  - `regretor/schemes/paper.py`: `_schedule` (binomial slots), `_util_readings` and `_rho_hat` (raw residuals), `_cp_step` (averaging, floor, log loss, banded proposal), `_cp_draw`, `_committee(seats=)`;
  - `regretor/band.py`: `weighted_median_reference`.

## 1. What the version does

1. **Routing.**
   - Clients draw the middle and the exit from the shared reference at each position.
   - Guards are drawn from the long-run average of the middle reference, restricted to Guard-flag relays. This is `main.tex` › Circuit Construction › *Guard Selection*, unchanged in spirit.
   - There are no per-chooser lists.
2. **Committee.**
   - Each 2.5-min period and position, 100 seats are drawn with replacement:
     - guard position: in proportion to guard weight;
     - exit position: in proportion to the middle reference.
   - Only seated honest choosers probe.
3. **Probing.**
   - Each member has k = 8 independent slots per successor u per period. Each slot is taken with probability q(u) = min(1, max(1000·π̄(u), 0.002)).
   - Each slot is a separate probe circuit with lifetime U(60, 600) s; its echo is timed at a uniform point of that lifetime.
   - Only echoes that return during the member's term count.
4. **Reading.**
   - A reading is the geo-corrected queueing residual q̂ of u's hop. A failed probe counts as q̂ = X_max = 1.5 s.
   - **Median-of-means:** the member averages the raw q̂ of its readings of u, then forms ρ̂ = clip(1 − d₀/max(q̂_avg, d₀), 0.02, 1).
5. **Proposal.**
   - The loss is L(u) = ln(ρ̂(u)/ρ̄), where ρ̄ is the reference-weighted mean. Unread relays get a neutral loss.
   - The member proposes π̄·exp(−L) (η = 1), projected by KL into [e^{−0.25} π̄, e^{0.25} π̄].
   - The update is one step from the reference, with no memory across periods.
6. **Aggregate.**
   - The new reference is the seat-weighted coordinate-wise median of the proposals, renormalised.
   - Dishonest members propose a skewed list: projected ("persistent") or unprojected ("extreme", "bait-and-switch").

## 2. What it removes or makes unnecessary in `main.tex`

| `main.tex` item | Status |
|---|---|
| Design › Committed Lists and the Reference: *Commitments*, *Witnesses* (per-chooser committed lists, cosigning, n_w = 32, t_w = 22) | **Removed.** No list is ever sampled by a client. Proposals are committee inputs only. |
| Design › Circuit Construction › *Sampling a Hop* with per-guard leaves and k = 3 points / proofs at the exit hop | **Removed.** Clients sample the reference at both positions. |
| Design › Learning Algorithm › *Earned-Share Budget*; Lemma `lem:budget`; γ, Γ | **Removed** (no persistent lists at a band edge). |
| Design › Learning Algorithm › *Reference Prior and Band*: θ₁ = 0.25 and θ₂ = 0.5 for client lists | **Replaced** by one proposal band θ_p = 0.25 at both positions. Clients see θ = 0, the reference itself. |
| Algorithm `alg:chooser` (Hedge with cumulative losses, η = 10) | **Replaced** by the one-step proportional update of §1.5, η = 1. |
| Design › Learning Algorithm › *Full-Information Cost-to-Go* (loss = probe round trip through the rest of the path) | **Replaced** by the chooser's own next hop only, as a log-utilisation ratio. |
| Design › Learning Algorithm › *Probe Allocation*; control variate b; importance weighting X/(X_max q); clipping ηℓ̂ ≥ −1 | **Removed.** q(u) only decides which relays a member reads. No unbiased-estimator construction. |
| Design › Learning Algorithm › *Stable Step Size* (`prop:stable`) | **Does not apply.** It is a bound for Hedge on the delay loss. |
| Design › Probes › *Scope and Cost*: every guard and relay probes, B = 250, about 10 KB/s per guard, 0.44 % of real traffic | **Replaced** by about 97 distinct members per position per period, 8 slots each: about 300 KB/s per member, 9.5 KB/s received per relay on average, **0.19 %** of real traffic (analytic, 2026-10-02 consensus). |
| Design › Probes › *Timing* (first exchange) | **Replaced** by lifetime timing. |
| Design › Committed Lists › *Seeds and Stalls* | **Partly unnecessary.** The stall mechanism for lists is moot; committee seeds remain. |
| Performance Guarantees: `thm:netregret`, `thm:efficiency`, `lem:regret` (no-regret) | **No longer apply as stated.** The update is a proportional response from the reference, not a no-regret learner. Candidate replacement, D5: Ψ = Σ c(ρ ln ρ − ρ) does **not** fall at every update. It rises in about 39–49 % of updates at the fixed point (noise) but in only 17–31 % while tracking change. Only descent away from the fixed point, in expectation, is plausible. The converged reference is within TV 0.02–0.03 of the water-filling optimum given guard load. |
| Security › Integrity of Probes: `thm:probes` (readings unbiased for the first exchange's cost-to-go) | **Changed.** The loss is non-linear in the reading. Median-of-means restores robustness empirically. Attacker middle share under favour-new: 4.9 / 5.0 / 5.7 % at f = 0.2 / 0.5 / 0.8, against 5.0 % capacity (D6, report seeds). The committee's implied loss for the attacker's relays is biased by only −0.05, against −0.14 without median-of-means (D5). The theorem would need to bound the bias of ln ρ̂(mean of k readings) under a fraction f of skipped readings. |
| Security › Guard Discovery: `thm:guarddisc`; Evaluation › Guard Discovery | **Unnecessary.** Hop choice does not depend on the guard; the guessing rate equals Tor's. |
| Bounded Influence: `prop:selection` (a list redirects at most tanh(θ/2)) | **Changes meaning.** It bounds a member's proposal, not a client's choice. |
| Bounded Influence: `prop:reference` (committee median within e^{2θ}) | **Holds with θ_p**, median aggregate, while honest members hold more than half of the seats. At β = 0.3 the minimum honest seat fraction reaches 0.50 and majority failures occur in 0.7 % of updates. Capture is then 15.9 ± 8.5 % with seed blow-ups (D6). |
| Bounded Influence: `thm:cumulative` (Theorem 6.4) and `lem:noherding` | **Assumptions change**, but both bounds hold empirically: Theorem 6.4 and the drift-lemma-corrected bound are violated in 0/10 seeds for every strategy, including extreme β = 0.3. The drift lemma has no per-step violation in any run; the maximum cumulative ratio is 0.94 (D6). |
| Parameters table (`tab:params`) rows θ₁, θ₂, γ/Γ, B, η, b, n_w/t_w, k points | **Replaced** by θ_p = 0.25, B_c = 1000, k = 8 slots, ρ̂ floor 0.02, η = 1, period 2.5 min, n_c = 100. Unchanged: X_max = 1.5 s, n_c, probation, guard averaging 30 days. |

## 3. What it adds or changes

| Added / changed | Where | Parameters |
|---|---|---|
| Committee-only probing; members drawn per period | `_cp_draw`, `_cp_step`, `_schedule` | 100 seats per position, 2.5-min period |
| k probe slots per (member, successor), each Bernoulli(q) | `_schedule` (`mom_k`) | k = 8, B_c = 1000, q_min = 0.002 |
| Median-of-means: average raw residuals, then ρ̂ | `_util_readings`, `_cp_step` | ρ̂ floor 0.02 |
| Lifetime probe timing | `dummy_load`, deferred readings | U(60, 600) s |
| Log-utilisation loss, one-step update | `_cp_step` | η = 1, θ_p = 0.25 |
| Seat-weighted coordinate-wise median | `_committee`, `band.weighted_median_reference` | — |
| Probe size in the simulator | config `probe_size` | 0.0366 × 0.093, so probes are the real network's share of simulated traffic |

## 4. Open problems this version leaves

1. **Guard weights (D1, G).**
   - The design's guard weight, the long-run average of the middle reference, tracks *spare* capacity after guard load, not capacity.
   - In steady state it gives about 15 relays per seed 3–4.5× their fair guard load. That alone overloads them, so about 12 % of circuits wait over 25 s at σ = 0.67, against 0.1 % for FlashFlow.
   - The current excess metric hides this; the joint-optimum metric shows it.
   - Two candidates were tested:
     - **g1**, expected total load;
     - **g2**, capacity estimate expected load / ρ̂.

     Both remove the static backlog, but cost 3–5 pp of joint excess, with p90 ≈ 1.2 s. Neither is in this version.
   - The open problem is a guard weight that tracks capacity.
2. **Starvation trap under capacity changes (D4, D4x).**
   - A relay pushed to a tiny share is read by too few members for the median to raise it again.
   - Under hourly capacity switching, stranded capacity accumulates: excess grows from 5.5 % to 10.5 % over 24 h.
   - It needs an exploration set read by a majority of members, or an upward prior for unread relays far below their long-run share.
3. **Geo spoofing** stays at about 1.6× fair share: 7.8 % (+50 ms) and 8.2 % (+100 ms) middle share, against 5.0 % capacity. Median-of-means does not change it.
4. **Extreme capture at β = 0.3.** The median loses its honest majority in some periods, so capture reaches 15.9 ± 8.5 %, and excess blows up in some seeds.
5. **Theory.** Convergence of the proportional update (Ψ descent, D5), the bias of the median-of-means log loss under favour-new, and Theorem 6.4 for the median aggregate.
