# Final design of Ours (frozen 2026-11-28, after checks C1–C7)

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
| guard rule | averaged middle reference | P1 (the learner (ρ̄/ρ̂)^η_g failed at σ = 0.67; pre-registered fallback) |
| guard averaging | 30 days (simulator: 6-h warm-up, hourly re-draws) | design; emulation fixed in the final round |

## Part 2 — Unforgeable cost estimates

**Probes.**
- Committee members open probe circuits through the relays they assess. Each probe is an ordinary circuit, indistinguishable by construction from a client circuit.
- Members send k slots per (member, relay) per period. Each slot is taken with probability q(u) = min(1, max(B_c·π̄(u), q_min)).

**Lifetime timing.**
- A probe circuit is held for U(60, 600) s, and its echo is timed at a uniform point of that lifetime.
- So a relay cannot serve "the probe" quickly and users slowly: the probe looks like a user's circuit in the middle of its life.

**Geo-correction.**
- The member subtracts the round trip it predicts from the relays' public coordinates. The prediction has a persistent per-pair multiplicative error, LN(0.3) in the simulator.
- The residual q̂ estimates the relay's queueing delay.

**Median-of-means.**
- The member averages the raw residuals of its k readings of a relay, then forms ρ̂ = clip(1 − d₀/max(q̂, d₀), floor, 1) and the log loss.
- Averaging *before* the log is what removes the favour-new bias. Below the log, a fraction f of fast echoes is unbiased in the mean of the delays.
- Across members, the committee takes a median (Part 3).
- A failed probe counts as a residual of X_max.

| Parameter | Value | How chosen |
|---|---|---|
| probe timing | lifetime, U(60, 600) s | fix round A1 (closes favour-new for f ≤ 0.5 at no cost) |
| geo-correction | on, per-pair LN(0.3) error | design; GeoIP accuracy assumption (C7) |
| k slots | 8 | D2b (probes at the real network's share); **user decision** over the pre-registered 0.2 pp rule's k = 2, because only k = 8 holds favour-new at f = 0.8 |
| ρ̂ floor | 0.02 | D2 (0.02 / 0.1 / 0.2 make no difference) |
| B_c | 1000 | N1 (tuning: 250 / 1000 / all); D3 showed that scaling with the pool is unnecessary |
| q_min | 0.002 | inherited (paper default) |
| X_max | 1.5 s | inherited |
| d₀ | base service time | N2 (robust to ±50 %) |
| loss | log-utilisation ln(ρ̂/ρ̄) | N2 (tuning: delay / util / logutil) |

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
