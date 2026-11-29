# Design of Ours, round 5 (recalibrated to real tor via Shadow, 2026-11-28)

This is the design the final simulation campaign evaluates (`results/data/final2/`).

- Exact simulator options: `FINAL_VERSION.md`.
- Code: `regretor/schemes/paper.py`, scheme `ours_c1` with these options.
- Every parameter below gives its value and how it was chosen. "Tuning" means tuning seeds 1000–1002 under a rule fixed before the run, recorded in `choices.json` of the round named.

The design has three parts.

## Part 1 — No-regret population learning

**What is learned.**
- For each position there is one shared distribution, the reference π̄: the guard position chooses middles, the middle position chooses exits.
- Clients sample the middle from the guard-position reference and the exit from the middle-position reference.
- There are no per-client or per-relay lists in routing.

**The update.**
- Each period of 2.5 min, every committee member proposes π̃ = π̄·exp(−η·L), with L(u) = ln(ρ̂(u)/ρ̄) (Part 2).
- This is one multiplicative-weights (proportional-response) step from the shared reference, with η = 1.
- There is no per-member memory across periods.

**Step limit (band).**
- Each proposal is KL-projected into [e^{−θ_p} π̄, e^{θ_p} π̄], with θ_p = 0.25.

**Validity rule.**
- The new reference is clipped (KL projection) to within e^{±θ_p} of the previous one.
- This bounds any single update, including one with a dishonest majority among the readers.

**Guard position.**
- Guard weight = the long-run average of the middle reference, restricted to Guard-flag relays. The design's average runs over 30 days.
- Clients re-draw their guard from the current guard weights at Tor's guard rotation.
- In the simulator, a 6-h warm-up with hourly re-draws stands in for the 30-day average and rotation; guards are then fixed for the measurement.

| Parameter | Value | How chosen |
|---|---|---|
| step η | 1 | N2 (tuning: logutil η ∈ {0.5, 1}); P4 (η = 0.5 not at least as good on static and drop; kept 1) |
| band θ_p | 0.25 | N1 (tuning grid θ_p ∈ {0.25, 0.5}) |
| reference period | 2.5 min (one window) | N1 (tuning: 2.5 vs 5 min) |
| validity rule | on | P3 (adopted: no cost on static or drop; removes the β = 0.3 blow-ups) |
| guard rule (unchanged) | averaged middle reference | P1 (the learner (ρ̄/ρ̂)^η_g failed at σ = 0.67; pre-registered fallback) |
| guard averaging | 30 days (simulator: 6-h warm-up, hourly re-draws) | design; emulation fixed in the final round |

## Part 2 — Cost estimates (changed in round 5)

**What changed and why.**

Shadow (real tor 0.4.8) found three problems:
1. Queueing below saturation is 3–5× smaller than the simulator's d₀/(1 − ρ).
2. The coordinate-predicted residual (σ = 0.3) has Spearman ≈ 0 with utilisation.
3. Individual probes are recognisable (AUC 0.97–0.98).

So the simulator now uses a Shadow-fitted queue model, and the reading uses a per-path running minimum instead of coordinates.

**Probes.**
- Committee members open probe circuits through the relays they assess.
- Members send k = 8 slots per (member, relay) per period. Each slot is taken with probability q(u) = min(1, max(B_c·π̄(u), q_min)).
- Probes are **not** indistinguishable from client circuits in real tor (Shadow: AUC 0.97–0.98). See "favour probes" below.

**Lifetime timing.**
- A probe circuit is held for U(60, 600) s, and its echo is timed at a uniform point of that lifetime.

**Reading: per-path minimum (`reading = "pathmin"`, chosen in R3).**
- For a guard member probing middle u, the exit is fixed per (member, u). The path is member → u → exit; for exit-position members it is member → u.
- X is the probe's measured round trip.
- Baseline: b = min(the member's running minimum of earlier readings on that path, kept across its terms and expiring after **E = 6 h**; the coordinate-predicted RTT × e^{0.6}).
- Residual: q̂ = max(0, X − b). Paths with fewer than 8 earlier readings give no reading. A failed probe reads X_max.
- **Median-of-means:** the member averages the raw q̂ of its readings of u, then ρ̂ = w⁻¹(q̂) clipped to [0.02, 1], where w is the Shadow queue model below. The log loss ln(ρ̂/ρ̄) is unchanged.
- Across members, the committee takes a median (Part 3).

**Known problem with this reading (supplementary diagnostic).**
- The whole-path round trip of a middle probe includes the fixed exit's queue. After a capacity drop that exit backlog swamps the middle's signal, and the reference does not recover (0/10 seeds).
- Timing only the member → u leg (an extend echo in tor) recovers in 15 min on tuning seeds; see `SUPPLEMENTARY_LEG_ONLY.md` for report seeds.
- The leg-only variant is **not** the pre-registered choice; it is the recommended change.

**Queue model (simulator, `queue_model = "shadow"`).**
- w(ρ) is monotone piecewise linear, fitted to Shadow's `q2_oracle.csv`: 5.4 ms up to ρ = 0.13, 11.1 ms at 0.48, 13.5 ms at 0.75, 47.2 ms at 1.0.
- Above saturation the backlog wait is unchanged.
- The fit is in `results/data/r5/w_fit.json`.

| Parameter | Value | How chosen |
|---|---|---|
| probe timing | lifetime, U(60, 600) s | fix round A1 |
| reading | per-path running minimum, cap = predicted RTT × e^{0.6}, ≥ 8 earlier readings | R2 (spec); the cap is essential (no cap: 370 % static excess, R3) |
| E (minimum expiry) | 6 h | R3 (neither 6 h nor 24 h met all five conditions; 6 h met 3/5 with lower excess) |
| ρ̂ from q̂ | w⁻¹(q̂), clipped [0.02, 1] | R2 (spec); adding back w(0) helps statically (3.28 → 2.91 %, tuning) but not recovery (diagnostic R3x) |
| k slots | 8 | frozen (D2b, user decision) |
| B_c, q_min, X_max | 1000, 0.002, 1.5 s | frozen |
| probe size | real network's share (×1) | R4: ×10 raises static joint excess 3.3 → 7.1 % (tuning); to be set from Shadow's measured probe byte share |
| loss | log-utilisation ln(ρ̂/ρ̄) | frozen |

## Part 3 — Decentralised robust aggregation

**Secret sortition committee.**
- Each period, 100 seats per position are drawn with replacement from a public seed:
  - guard position: in proportion to guard weight;
  - middle position: in proportion to the middle reference.
- The committee for the next period is drawn when the reference is set. Only members probe.

**Coverage.**
- Each period every relay is assigned to r members by the public seed. They probe it with q = 1.
- The other probabilities are scaled down so that the expected probes per member are unchanged.

**Readers-only median.**
- Per relay, the new share is the seat-weighted median of the proposals of the members that *read* that relay this period:
  - honest members with an arrived reading;
  - dishonest members whenever they were scheduled for it.
- A relay read by fewer than ⌈r/2⌉ members keeps its previous share. The vector is then renormalised and clipped by the validity rule.

**Share floor (added by check C5).**
- No relay's share falls below e^{−θ_p} times its share at the last update in which at least ⌈r/2⌉ members read it.
- The vector is then renormalised.
- This keeps relays that the readers stop reading from being starved.
- It breaks the per-step drift lemma as stated (F4: step violations in 2/10 seeds at β = 0.2 and 10/10 at β = 0.3). The lemma's envelope needs the floor term max(π̄^t, e^{θ} d^t, e^{−θ}·last well-read share).

**Agreement.**
- The members of each position agree on the vector of proposals by interactive consistency: each member reliably broadcasts its proposal, and every honest member takes the median locally. Costs are in A4.

| Parameter | Value | How chosen |
|---|---|---|
| seats per position | 100 | N1 (tuning: 100 / 200 / 400); N7 (100 best) |
| aggregate | seat-weighted median | N3b (the trimmed mean failed capture on report seeds) |
| coverage r | 15 | P2 (pre-registered fallback: neither r met both conditions; 15 had the lower hours 9–12 excess) |
| readers threshold | ⌈r/2⌉ = 8 | design (P2) |
| share floor | e^{−θ_p} × last well-read share | check C5 (adopted: interval regret 0.196 → 0.167, 12-h drift 2.87 → 2.81 pp, no cost on static or drop) |
| committee eligibility | not used | check C6 (rejected: the smallest-decile probe:client ratio fell 19 → 5.1, not below 1) |

## What this removes, adds or changes in `main.tex`

| `main.tex` | Status |
|---|---|
| Design › Committed Lists and the Reference: *Commitments*, *Witnesses* (n_w, t_w) | **Removed.** Clients sample the reference; proposals are committee inputs. |
| Design › Circuit Construction › *Sampling a Hop* (per-guard leaves, k = 3 points, proofs) | **Removed.** |
| Design › Learning Algorithm › *Earned-Share Budget*, `lem:budget`, γ, Γ | **Removed.** |
| Design › Learning Algorithm › *Reference Prior and Band* (θ₁, θ₂ for client lists) | **Replaced** by one proposal band θ_p = 0.25 plus the validity rule on the reference. |
| Algorithm `alg:chooser` (per-chooser Hedge, η = 10, cumulative losses) | **Replaced** by the one-step population update of Part 1 (η = 1). |
| Design › Learning Algorithm › *Full-Information Cost-to-Go*, *Probe Allocation*, control variate, importance weighting, clipping of ηℓ̂ | **Replaced** by the next-hop log-utilisation loss from median-of-means readings. |
| Design › Learning Algorithm › *Stable Step Size* (`prop:stable`) | **Does not apply.** Replaced by the step limit θ_p and the P4 check that η ∈ [0.5, 1] gives the same static result. |
| Design › Probes › *Scope and Cost* (every relay probes, B = 250, 0.44 %) | **Replaced** by committee-only probing: about 97 members per position, k = 8, about 0.19 % of real traffic (A4). |
| Design › Probes › *Timing* (first exchange) | **Replaced** by lifetime timing. |
| Design › Committed Lists › *Reference Committee* | **Changed**: per-period sortition with coverage and the readers-only median; agreement by interactive consistency. |
| Circuit Construction › *Guard Selection* | **Kept in spirit** (averaged middle reference); the rotation-based emulation is new. |
| Performance Guarantees: `thm:netregret`, `thm:efficiency`, `lem:regret` | **Restate** for the population update: interval regret and the equilibrium gap are reported empirically (A1); a proof would need a bounded-step proportional-response argument. |
| Security › `thm:probes` | **Restate** for median-of-means under a fraction f of skipped readings (F7, A2). |
| Security › `thm:guarddisc`; Evaluation › Guard Discovery | **Unnecessary.** The hop choice does not depend on the client's guard (F6). |
| Bounded Influence: `prop:selection` | **Changes meaning**: it bounds a proposal. |
| Bounded Influence: `prop:reference`, `thm:cumulative`, `lem:noherding` | **Restate** for the readers-only median with the validity rule; checked empirically (F4 drift lemma, Theorem 6.4). |
| Parameters table `tab:params` | **Replace** with the three tables above. |
