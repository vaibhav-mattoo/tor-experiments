# Design of Ours, round 6 (2026-11-29)

This is the design the round-6 campaign evaluates (`results/data/r6/`).

- Code: `regretor/schemes/paper.py`, scheme `ours_c1`, with the options in the "Version" line of `CAMPAIGN_REPORT.md`.
- Every parameter gives its value and how it was chosen. "Tuning" means tuning seeds 1000–1002 under a rule fixed before the run, recorded in `choices.json` of the round named.

## Round-6 decisions (all pre-registered in `results/data/r6/choices.json`)

| Item | Decision | Evidence |
|---|---|---|
| Q1 reading timing | **Leg-only adopted** (`pm_leg_only`: guard members time only member → middle, an extend echo) | Fresh seeds 3010–3019: recovery (old metric) 10/10 in 14.5 min vs 0/10; static joint 3.12 vs 3.37 % (r5 queue fit) |
| Q2 probe recognition | Report only: **a\* = 0.85** at false-alarm 0.01 and 0.1 | Exit share 14.6 % (> 2 × 4.97 %) at a = 0.85; 60 / 52 % middle / exit at a = 0.99 |
| Q3 speed-test cap | **Not adopted** (no variant passed; all fail (iv) switching ≤ no cap + 1 pp) | θ_cap = 0.25 stops favour probes (a = 0.99: 6.9 % vs 60 %) but MirageFlow alone rises 4.8 → 38.7 % and switching 10.1 → 15.0 % |
| Q0 queue model | **Shadow's isotonic fit** (`shadow/results/w_fit.json`, 0.1 steps) for F1 and F2; the change exceeded 0.2 pp | Static joint +4.37 pp, drop joint +1.81 pp (tuning seeds, final version) |

**Mixed queue models in the campaign (important).** Shadow's fit arrived after Q1–Q3 and the Q4 runs. By the pre-registered Q0 rule only F1 and F2 (Ours and the baselines' latency reruns) were rerun with it. F4, F7, F8, F9, A1 (capture, gaming, MirageFlow, ablation, the regret rows using F4) and Q1–Q3 use the r5 fit. Numbers from the two fits are not comparable: e.g. the F9 "final" row (r5 fit) reads 3.16 % static where F1 (Shadow fit) reads 8.08 %.

## Theory: what is checked now, and why Theorem 6.4 and the drift lemma were dropped

- **Dropped: Theorem 6.4 and the per-step drift lemma.** Both were stated for a reference equal to the median of band-projected proposals, with envelope max(π̄, e^θ d). The design no longer has that form: the reference is a *readers-only* median per relay (relays with too few readers keep their share), then renormalised, floored (share floor, C5) and clipped (validity rule). Renormalisation and the floor move relays that no proposal moved, so the envelope does not contain the next reference even in honest runs. Round 5 measured violations in every seed, honest included, with or without a floor term. The statements test a design that no longer exists, so the checks were removed rather than patched.
- **Kept: the per-update movement bound.** The validity rule KL-projects each new reference into [e^{−θ_p} π̄, e^{θ_p} π̄], so |log(π̄'/π̄)| ≤ θ_p = 0.25 for every relay and every update, whatever the committee does. It holds by construction: **0 violations in 61,440 logged updates** (F1, F2, F4, F7, F8; `tab_t_bounds.csv`). This is the bounded-influence statement the paper should make: any coalition moves any relay's share by at most a factor e^{0.25} per 2.5-min period. The empirical capture result (F4) is the long-run complement.
- **Kept: the regret-of-the-reference lemma**, with its terms (KL, constant-step, bias). It holds in every interval, but the bias term (≈ 2.6 per update, middle) dominates, so it says little (A1).
- **Cap bound** (only with the speed-test cap): 0 violations in 2,304 updates per variant (Q3); the cap is applied after the validity rule, so with the cap the movement bound would no longer hold by construction. It is not part of the final version.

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


## Part 2 — Cost estimates

**Probes.**
- Committee members open probe circuits through the relays they assess: k = 8 slots per (member, relay) per period, each taken with probability q(u) = min(1, max(B_c·π̄(u), q_min)).
- Probes are **not** indistinguishable from client circuits in real tor (Shadow: AUC 0.97–0.98). Q2: an attacker who recognises ≥ 85 % of probes and serves them first exceeds twice its fair share; at 99 % it carries 60 % of middle traffic.

**Lifetime timing.** A probe circuit is held for U(60, 600) s and its echo is timed at a uniform point of that lifetime.

**Reading: per-path minimum, leg-only (`reading = "pathmin"`, `pm_E = 6`, `pm_leg_only = True`).**
- The timed path is member → u for both positions: guard members time only the leg to the middle (an extend echo), never the exit's queue. (Q1: the whole-path reading did not recover after a drop because the fixed exit's backlog swamped the middle's signal.)
- X = measured round trip; baseline b = min(the member's running minimum of earlier readings on that path, hourly buckets, expiring after E = 6 h; the coordinate-predicted RTT × e^{0.6}).
- q̂ = max(0, X − b); paths with fewer than 8 earlier readings give no reading; a failed probe reads X_max.
- Median-of-means per member and relay, then ρ̂ = w⁻¹(q̂) clipped to [0.02, 1]; loss ln(ρ̂/ρ̄).

**Queue model.** w(ρ) = Shadow's isotonic fit at ρ = 0, 0.1, …, 1.0: 1.36, 5.05, 5.55, 10.58, 10.58, 10.59, 13.20, 13.33, 13.70, 20.68, 68.47 ms (`shadow/results/w_fit.json`), used both for the simulator's queueing delay and for w⁻¹. Backlog wait above saturation unchanged. The r5 fit (5.4 / 11.1 / 13.5 / 47 ms at 0.13 / 0.48 / 0.75 / 1.0) is used by every item except F1/F2 (see above). `fig_queue_model` shows both.

**Why the Shadow fit costs 4–5 pp (hypothesis, not tested).** Shadow's w is nearly flat from ρ = 0.3 to 0.8 (10.6 → 13.7 ms), so w⁻¹ maps a few ms of reading noise to large jumps in ρ̂ across most of the operating range; the r5 fit spread the same rise more evenly. A diagnostic would compare ρ̂ to true ρ per band under both fits.

| Parameter | Value | How chosen |
|---|---|---|
| probe timing | lifetime, U(60, 600) s | fix round A1 |
| reading | per-path running minimum, cap = predicted RTT × e^{0.6}, ≥ 8 earlier readings | R2 (spec); the cap is essential (R3) |
| timed path | member → u only (leg-only) | **Q1** (pre-registered: recovery 10/10, static ≤ spec + 0.2 pp) |
| E (minimum expiry) | 6 h | R3 (fallback rule) |
| ρ̂ from q̂ | w⁻¹(q̂), clipped [0.02, 1], w = Shadow fit | R2 (spec); Q0 (source of w) |
| k slots | 8 | frozen (D2b) |
| B_c, q_min, X_max | 1000, 0.002, 1.5 s | frozen |
| probe size | real network's share (×1) | R4 (×10 raises static excess 3.3 → 7.1 %) |
| loss | log-utilisation ln(ρ̂/ρ̄) | frozen |
| capacity cap | not used | **Q3** (no variant passed) |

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
- It breaks the per-step drift lemma as stated; the drift lemma is no longer checked (see "Theory" below).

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
| Bounded Influence: `prop:reference`, `thm:cumulative`, `lem:noherding` | **Replace** by the per-update movement bound of the validity rule (holds by construction; 0 violations in 61,440 logged updates, round 6) and the empirical capture bound (F4). Theorem 6.4 and the drift lemma are dropped (see "Theory"). |
| Parameters table `tab:params` | **Replace** with the three tables above. |

