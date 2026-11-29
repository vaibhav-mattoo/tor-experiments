# Handoff: evaluation round for the location-aware load-balancing paper

## ROUND 6 (2026-11-29): leg-only adopted, cap rejected, Shadow's queue fit

All results are in `results/data/r6/`:
- `CAMPAIGN_REPORT.md`: F1, F2, F4, F5, F7, F8, F9, bounds, A1, A4, C7, followed by the Q1, Q2, Q3 and Q0 reports.
- `DESIGN.md`, `PAPER_OUTLINE.md`.
- `paper_tables.tex`: 75 macros, 15 tables.
- `choices.json`.

Figures are in `results/figures/r6/`: 10 figures, overlap check clean.

**Process.**
- Every rule was pre-registered in `choices.json` before its run.
  - Q0b was added when Shadow's `w_fit.json` arrived, after Q1–Q3 and the Q4 runs and before Q0 ran.
- D0: all 15 re-run configs are bit-for-bit identical.
- Committed per item and pushed to `paper-eval-v2`. `main.tex` is untouched. No seeds were cut.

### Decisions

| Item | Rule outcome |
|---|---|
| Q0 w(ρ) source | Shadow's fit moves the headline (tuning seeds): static joint **+4.37 pp**, drop joint +1.81 pp. So **F1 and F2 were rerun with Shadow's fit** (Ours and the baselines' latency); every other item stays on the r5 fit. |
| Q1 leg-only | **Adopted.** Fresh seeds 3010–3019: recovery 10/10 in 14.5 min vs 0/10; static 3.12 vs 3.37 % (r5 fit). |
| Q2 favour-probes threshold | **a\* = 0.85** at false-alarm rates 0.01 and 0.1. The exit share crosses 2× fair share first. |
| Q3 speed-test cap | **Not adopted.** No variant passed; all failed switching ≤ no cap + 1 pp. |

### Headline table

All columns are joint excess unless stated, on report seeds. F1 and F2 use Shadow's w(ρ) fit.

| | Ours | FlashFlow 24 h | FlashFlow hourly | PeerFlow | sbws (5-day) | Tor fixed weights |
|---|---|---|---|---|---|---|
| Static, σ = 0 | 5.93 % | 1.43 % | 1.40 % | 1.10 % | 7.16 % | 2.88 % |
| Static, σ = 0.67 | 8.08 % | 1.43 % | 1.40 % | 4.37 % | 33.2 % | 58.4 % |
| RTT > 25 s, static σ = 0.67 | 0.00 % | 0.12 % | 0.07 % | 0.19 % | 64 % | 81 % |
| p90 RTT, static σ = 0.67 | 0.324 s | 0.293 s | 0.294 s | 0.303 s | – | – |
| Aligned switching | **14.4 %** | 23.8 % | 20.7 % | 67 % | 83 % | 89 % |
| Drop, 30–60 min (old metric) | **2.66 %** | 47.6 % | 35.5 % | 58.6 % | 34.8 % | 46.1 % |
| Recovery, old metric [seeds] | **9.6 min [10/10]** | – [0/10] | – [0/10] | 35 min [10/10] | 23 min [10/10] | 23 min [10/10] |
| Recovery, joint metric [seeds] | 59 min [2/10] | – [0/10] | – [0/10] | 46 min [4/10] | 53 min [10/10] | 23 min [7/10] |

Attacks and robustness (r5 fit):
- **Capture:** accomplices hold 10.2 / 10.3 / 10.8 % (persistent, extreme β = 0.2, extreme β = 0.3) against 9.94 % of capacity.
- **MirageFlow (n = 20):** Ours 4.7 %, against FlashFlow 50.5 % and sbws 46.2 %.
- **Per-update movement bound:** 0 of 61,440 updates exceed it.

### Probe recognition (Q2, report seeds 3000–3004; attacker shares, fair share 4.8 / 5.0 %)

| Catch rate a | 0.80 | 0.85 | 0.90 | 0.95 | 0.99 |
|---|---|---|---|---|---|
| Middle / exit, false-alarm rate 0.1 | 6.0 / 5.0 | 7.0 / **14.6** | 12.3 / 43.4 | 40.6 / 44.4 | 59.7 / 51.5 |
| Joint excess | 4 % | 37 % | 253 % | 470 % | 851 % |

A false-alarm rate of 0.01 gives the same picture.

### Capacity cap (Q3, tuning seeds; r5 fit)

| Arm | Static | Switching | Recovery | Favour probes a = 0.99, middle / exit | MirageFlow | MirageFlow + favour probes a = 0.95 |
|---|---|---|---|---|---|---|
| No cap | 3.10 % | 10.1 % | 15 min | 60 / 53 % | 4.8 % | 40 / 53 % |
| θ_cap = 0.25 | 3.00 % | 15.0 % | 28 min | **6.9 / 6.4 %** | **38.7 %** | 48 / 49 % |
| θ_cap = 0.7 | 3.08 % | 11.7 % | 15 min | 10.9 / 10.1 % | 6.3 % | 42 / 49 % |
| θ_cap = 0.25, initial reference = measured capacity | 3.24 % | 15.2 % | 23 min | 6.9 / 6.4 % | 38.7 % | 49 / 47 % |

- **The cap swaps one attack for another.** It stops probe recognition but hands MirageFlow the scanner's weakness, and slows adaptation.
- **Speed-test traffic on the real network:** 4.7 TB/day, which is 0.07 % of carried bytes. This assumes one 30-s test per relay per day.
- **Cap bound:** 0 violations in 2,304 updates per variant.

### Theory

- Theorem 6.4 and the drift lemma are **dropped**. The reason (readers-only median, renormalisation and share floor move relays outside the lemma's envelope even in honest runs) is in `DESIGN.md`.
- The **per-update movement bound** of the validity rule holds by construction: 0 violations.
- The **regret lemma** holds in every interval, but its bias term dominates (A1).

### Every remaining weakness

1. **Probe recognition.** a\* = 0.85, while Shadow measures AUC 0.97–0.98. No tested mitigation also survives MirageFlow.
2. **Static efficiency.** Under Shadow's queue model Ours is 4.5–6.7 pp behind FlashFlow, and worse than Tor's fixed weights at σ = 0.
   - Hypothesis, untested: Shadow's w(ρ) is nearly flat for ρ between 0.3 and 0.8 (10.6–13.7 ms), so w⁻¹ amplifies reading noise.
3. **Mixed queue models.** F4, F7, F8, F9, A1 (capture rows) and Q1–Q3 use the r5 fit, so they are not comparable to F1/F2. They should be rerun under Shadow's fit.
4. **Joint-metric recovery after a drop:** only 2/10 seeds, with fixed guards (R5).
5. **Tails under change:** 8.7 % of circuits above 25 s under switching and 26 % after a drop. That is better than every baseline, but not small.
6. **Simulator and Shadow disagree on coordinates:** in the F9 ablation, the coordinate reading does as well as the path minimum.
7. **Theory:** only the movement bound and a loose regret lemma remain.

### Final reading spec for Shadow

```
reading = "pathmin", leg-only
for each probe of successor u by member v (k = 8 slots per (v, u) per 150-s period, lifetime timing U(60, 600) s):
  path   = v → u for BOTH positions (guard members time only the leg to the middle: an extend echo; the exit's queue is excluded)
  X      = measured round trip of the echo on that path
  pred   = coordinate-predicted RTT of v → u
  b      = min( running minimum of v's earlier readings on v → u over the last E = 6 h (hourly buckets; kept across terms),
                pred × e^0.6 )
  if the path has < 8 earlier readings in the window: no reading
  q̂      = max(0, X − b); a failed probe reads X_max = 1.5 s and does not update the minimum
  update the path minimum with X (successful probes only)
per member and successor, at the end of the period:
  q̄ = mean of the q̂ that arrived during the member's term (median-of-means)
  ρ̂ = clip( w⁻¹(q̄), 0.02, 1 ), w = shadow/results/w_fit.json:
        ρ = 0, 0.1, …, 1.0 → 1.36, 5.05, 5.55, 10.58, 10.58, 10.59, 13.20, 13.33, 13.70, 20.68, 68.47 ms
  loss L(u) = ln(ρ̂(u)/ρ̄), ρ̄ reference-weighted; proposal π̄·exp(−L), η = 1, KL-projected into e^{±0.25} π̄
aggregation: 100 seats per position by sortition, coverage r = 15, readers-only seat-weighted median (≥ 8 readers or keep),
  share floor e^{−0.25} × last well-read share, validity rule (new reference within e^{±0.25} of the old)
guards: average of the middle reference (Guard-flag relays); no capacity cap
```

## ROUND 5 (2026-11-28 night): recalibrated to real tor (Shadow), path-minimum reading

All results are in `results/data/r5/`:
- `CAMPAIGN_REPORT.md`: every table, plus the R3–R5, diagnostic and supplementary reports.
- `DESIGN.md`, `PAPER_OUTLINE.md`.
- `paper_tables.tex`: 78 macros, 17 tables.
- `w_fit.json`, `choices.json`.

Figures are in `results/figures/r5/`: 9 figures plus `fig_queue_model`, overlap check clean.

**Process.** Every rule was pre-registered in `choices.json` before its run. Commits were made per item and pushed to `paper-eval-v2`; `main.tex` is untouched. Estimate 3.2 h, under the 4.5-h cap, so **no seeds or items were cut**. CAR, PredicTor and CLAPS were dropped as instructed.

### The chosen reading and why

- **R3 (tuning seeds):** neither pathmin arm met all five pre-registered conditions. Both failed (i), within 1 pp of FlashFlow (3.28 / 3.36 % vs 1.39 %), and (ii), recovery in every seed (0/3).
- Both passed capture (iii), cold start (iv) and baseline inflation (v).
- **The fallback chose E = 6 h** (3/5 conditions, lower joint excess).
- **The coordinate cap is essential:** without it, static joint excess is 370 %.

**Diagnostics (tuning seeds; not pre-registered, not adopted):**
- Inverting with the low-load floor added back, w⁻¹(q̂ + w(0)), helps statically (3.28 → 2.91 %) but not recovery.
- **Timing only the member → middle leg fixes recovery:** 15 min, 3/3 seeds.
- Supplementary on report seeds: recovery 10/10 in 14.8 min; 30–60 min old metric 1.6 % vs 16.6 %; static 3.14 vs 3.53 %.
- The whole-path reading of a middle includes the fixed exit's queue, which swamps the middle's signal after a drop.
- **Recommendation: adopt the leg-only timing.** It needs your decision, because it was not the pre-registered choice.

### Headline table

Report seeds (F1, F2: 10).
- "Joint" = excess over the optimum with guard, middle and exit loads all optimised.
- Guards are fixed in the measurement phase in F2.
- Baseline excess numbers are reused from cache (check R1: identical under the new queue model); their latency comes from reruns.

| Metric | **Ours (spec, E = 6 h)** | **Ours, leg-only (suppl.)** | FlashFlow 24 h | FlashFlow hourly | PeerFlow | Tor (sbws, 5-day) | Tor (fixed weights) |
|---|---|---|---|---|---|---|---|
| Static σ = 0 / 0.67, joint (%) | 3.32 / 3.53 | 3.14 / 3.14 | 1.43 / 1.43 | 1.40 / 1.40 | **1.10** / 4.37 | 7.16 / 33.2 | 2.88 / 58.4 |
| RTT > 25 s, σ = 0.67 (%) | **0.00** | 0.00 | 0.12 | 0.07 | 0.19 | 64.4 | 81.0 |
| p90 RTT, σ = 0.67 (s) | 0.311 | – | **0.302** | 0.302 | 0.309 | 59.5 | 60.3 |
| Aligned switching, joint / old (%) | 8.6 / 6.8 | **8.1 / 6.3** | 23.8 / 21.6 | 20.7 / 18.5 | 67.3 / 50.0 | 82.5 / 63.5 | 88.7 / 68.0 |
| 30–60 min after drop, joint / old (%) | 27.2 / 16.6 | **11.3 / 1.6** | 62.1 / 47.6 | 48.9 / 35.5 | 91.3 / 58.6 | 62.5 / 34.8 | 76.7 / 46.1 |
| Recovery, old metric (min) [seeds] | never [0/10] | **14.8 [10/10]** | never | never ¹ | 35 [10/10] ² | 23 [10/10] ² | 23 [10/10] ² |
| 12 h from first switch, joint (%) (5 seeds) | **15.1** | – | 47.6 | – | 53.5 | – | – |
| Capture, extreme β = 0.2 (%; cap. 9.94) | 10.1 | 10.3 | n/a | n/a | n/a | n/a | n/a |
| MirageFlow n = 20 (%; cap. 4.9) | **4.6** | – | 50.5 | – | – | 46.2 | – |

Notes:
1. With guards fixed. With hourly re-draws it recovers in 143 min (R5).
2. Their first hourly weight update; they return to within 1.5× an already high pre-drop level.

### What changed versus the frozen campaign

- **Queue model:** w(ρ) fitted to Shadow (5.4 / 11.1 / 13.5 / 47.2 ms at ρ = 0.13 / 0.48 / 0.75 / 1.0) instead of 10 ms/(1 − ρ). The request's summary bands (8–10 ms, 30–35 ms) do not match the file's pooled rows; the fit uses the file.
- **Ours' static efficiency fell** from 1.42 % to 3.3–3.5 % joint. The flatter real-tor curve gives a weaker load signal. With the coordinate reading it also falls, to 2.95 % (tuning).
- **The reading** is a per-path running minimum with a coordinate cap.
- **Recovery:**
  - lost with the specified whole-path reading;
  - restored by leg-only timing (supplementary).
- **Theory:**
  - Theorem 6.4 is violated (10/10 seeds at β = 0.2).
  - The drift lemma is violated at every step, in every run, including honest runs and with the floor term.
  - The regret lemma bound holds but is dominated by the bias term (about 2.6 per update at the middle position).
  - The implied-loss bias is about 0.44, against 0.04 in the frozen campaign.
- **Guard fairness (R5):**
  - With fixed guards no scheme recovers on the joint metric after a drop.
  - Hourly re-draws help only schemes whose weights move within the run: FlashFlow hourly recovers in 143 min.
  - Ours does not recover either way under the specified reading.

### Favour-probes and baseline-inflation results (F7, 5 seeds; attacker capacity 4.9 %)

- **Favour probes, a = 0.8:** middle 4.8 %, exit 6.3 %. Roughly fair share.
- **Favour probes, a = 0.95: middle 39.9 %, exit 46.1 %, joint excess 580 %.**
  - Shadow measures probe recognisability at AUC 0.97–0.98, so this is the realistic regime.
  - **This breaks the design.**
- **Baseline inflation (+150 ms for the first 2 h):** 3.8 % middle over hours 2–8, at or below fair share.
- **Leg-only:**
  - inflation 2.9 %;
  - favour probes 6.0 % (a = 0.8) and 40.6 % (a = 0.95).

### Every remaining weakness

1. **Probe recognition:** a ≥ 0.95 captures about 40 % of traffic. Probes must become indistinguishable from client circuits, or readings must come from client traffic.
2. **Static efficiency** is about 1.7–2.1 pp worse than FlashFlow, and PeerFlow is better at low σ.
3. **No recovery** with the specified reading; this needs the leg-only change.
4. **Theorem 6.4 and the drift lemma fail** with this reading's noise.
5. **The 12-h drift** remains: 7.3 → 11.4 % old metric.
6. **Probe size matters:** ×10 raises static excess 3.3 → 7.1 % (R4).
7. **The simulator disagrees with Shadow** on the coordinate residual. In F9 the coordinate reading does better in the simulator (3.00 %, recovers), so the switch to the path minimum rests on Shadow alone.
8. **Small committee members identifiable by probe volume** (A4: ratio 2.8 for the smallest decile).
9. **p90 RTT** is 9.7 ms worse than FlashFlow (p = 0.004).

### Reading spec for the Shadow prompt (as run; leg-only recommended)

```
reading = "pathmin"
for each probe of successor u by member v (k = 8 slots per (v, u) per 150-s period, lifetime timing U(60, 600) s):
  path   = v → u → e for guard members, with e fixed per (v, u) (drawn once from the exit reference); v → u for exit-position members
  X      = measured round trip of the echo on that path
           RECOMMENDED (supplementary): for guard members, time only v → u (extend echo), i.e. exclude the exit leg
  pred   = coordinate-predicted RTT of the same path
  b      = min( running minimum of v's earlier readings on this path over the last E = 6 h (hourly buckets; kept across terms),
                pred × e^0.6 )
  if the path has < 8 earlier readings in the window: no reading
  q̂      = max(0, X − b); a failed probe reads X_max = 1.5 s and does not update the minimum
  update the path minimum with X (successful probes only)
per member and successor, at the end of the period:
  q̄ = mean of the q̂ that arrived during the member's term (median-of-means)
  ρ̂ = clip( w⁻¹(q̄), 0.02, 1 )   with w(ρ) the Shadow fit: ρ = 0, 0.126, 0.475, 0.749, 1.0 → 5.41, 5.41, 11.07, 13.52, 47.15 ms
  loss L(u) = ln(ρ̂(u)/ρ̄), ρ̄ reference-weighted; proposal π̄·exp(−L), η = 1, KL-projected into e^{±0.25} π̄
everything else as in §7 of shadow/DELTA_AGENT_PROMPT_4.md (committee, coverage r = 15, readers-only median,
validity rule, share floor, guard rule)
```

## FINAL CHECKS C1–C7 (2026-11-28, 19:40): campaign frozen

Reports are in `results/data/final2/checks/` (`C1_REPORT.md` … `C7_REPORT.md`, `C1b_REPORT.md`, `C5_FIX_REPORT.md`). Each rule was pre-registered in `choices.json` (`check_rules`) before its run. `CAMPAIGN_REPORT.md`, `paper_tables.tex` (83 macros, 15 tables), the figures (overlap check clean, plus `fig_coldstart`), `DESIGN.md`, `PAPER_OUTLINE.md` and Shadow §7 are all regenerated.

### Which checks passed

| Check | Result |
|---|---|
| **C1** joint optimum | **Failed once, then fixed.** cvxpy agrees to 4e-13. F*_joint ≤ F*_conditional in all 828,000 rounds. One round in 223,200 ended at the 60-iteration cap (F* off by 4.4e-7). Cap raised to 1000. **C1b: PASS.** All 681,120 rounds behind the reported runs recomputed: 3 changed, none at the new cap. Caveat: the snapshots have only 6 distinct optima, because seeds share capacities on the scaled network. |
| **C2** switching alignment | **Fixed.** The baselines' first switch was 1 h later than Ours', so their windows included 46 unswitched minutes; this favoured the baselines. All schemes now switch at 97 + 360 j from the start of their measurement phase. |
| **C3** FlashFlow sensitivity | **Done.** Staggered per-relay re-measurement every 1 / 4 / 24 h. Hourly: static 1.40 %, switching 20.1 %, full recovery after a drop in 83 min (C3b, 4-h runs). 4 h and 24 h: no recovery within 4 h. |
| **C4** recovery | **Done.** Both metrics, 30-min pre-drop window. The slower recovery than round 3 (47 vs 23 min) comes from the guard emulation (+14 min) and coverage (+10 min); the validity rule adds nothing. |
| **C5** regret diagnosis | **Underused relays explain the regret**: the best relay in hindsight is below half its optimal share in 50 % of intervals, although about 25 members read it. The lemma bound holds: middle 0.25 ≤ 0.54, exit 0.12 ≤ 0.40. Delay regret is 14 / 11 ms per circuit. **Share floor ADOPTED:** regret 0.196 → 0.167; the drift change 2.87 → 2.81 pp is within noise; no cost. |
| **C6** committee eligibility | **REJECTED.** The smallest-decile probe:client ratio fell 19 → 5.1, not below 1 (excess slightly better). |
| **C7** cold start | **Done.** From consensus weights, within 1 pp of the final level after 2.2 h (σ = 0) and 3.1 h (σ = 0.67) (`fig_coldstart`). |

### What changed

1. **The design gained the share floor (C5).** F1, F2, F4 and A1 were rerun with it on report seeds. F3 and F7–F10 keep the pre-check version, as specified.
2. **Joint numbers come from the fixed solver** (C1b).
3. **Switching is measured on aligned windows** (C2), and recovery uses the 30-min definition on both metrics (C4).
4. **New contradiction: the share floor breaks the per-step drift lemma as stated.** F4 shows step violations in 2/10 seeds at β = 0.2 and 10/10 at β = 0.3, with the cumulative ratio up to 1.65. Capture shares and Theorem 6.4 (0/10) are unchanged. The lemma must be restated with the floor term.

### Final headline table

Report seeds 3000–3009 (12 h: 10 seeds).
- "Joint" = excess over the optimum with guard, middle and exit loads all optimised; "old" = over the optimum given each scheme's guard load.
- FlashFlow and PeerFlow use their own guards; Tor fixed weights uses consensus guards.

| Metric | **Ours** | FlashFlow (24 h, all at once) | FlashFlow (hourly, staggered; C3) | PeerFlow | Tor (fixed weights) |
|---|---|---|---|---|---|
| Static σ = 0, joint (%) | 1.39 ± 0.01 | 1.43 ± 0.02 | – | **1.10 ± 0.01** | 2.88 |
| Static σ = 0.67, joint (%) | 1.42 ± 0.01 | 1.43 ± 0.02 | **1.40 ± 0.02** | 4.37 ± 0.30 | 58.4 |
| RTT > 25 s, σ = 0.67 (%) | **0.00** | 0.12 | 0.07 | 0.19 | 81.0 |
| p90 RTT, σ = 0.67 (s) | **0.36** | 0.39 | – | 0.42 | 62.9 |
| Hourly switching (aligned), joint / old (%) | **5.5 / 3.7** | 23.8 / 21.6 | 20.1 / 18.2 | 58.7 / 49.0 | 88.7 / 68.0 |
| 30–60 min after the drop, joint / old (%) | **12.0 / 2.4** | 62.1 / 47.6 | 46.6 / 36.0 | 77.4 / 59.7 | 76.7 / 46.1 |
| Recovery, joint / old (min) [seeds] | never / 46.6 [10/10] | never / never | **83 / 83 [10/10]** ¹ | 30 [8/10] / 23 [9/10] ² | 23 / 23 ² |
| 12 h, first switch to end, joint / old (%) | **10.5 / 5.6** | 47.7 / 40.8 | – | 53.2 / 45.2 | – |
| MirageFlow n = 20, attacker share (%; cap. 4.9) | **4.9** | 50.5 | – | – | – |
| Probe / measurement load, real network | 0.19 % | scanner | scanner | reports | scanner |

Notes:
1. Measured in 4-h drop runs (C3b).
2. Their hourly weight update; they recover to 1.5× an already high pre-drop level.

**Ours only:**
- Capture by β = 0.2 dishonest choosers: 10.4 (persistent) / 11.2 (bait-and-switch) / 10.7 % (extreme), against 9.94 % capacity. At β = 0.3: 11.1 %, honest-majority failures in 0.43 % of updates.
- Favour-new held to f = 0.8; geo spoof 1.26× fair share.
- Guard guessing equals Tor's.
- Agreement about 41 KB/s per member.

### Remaining weaknesses

- **Geo spoofing:** 1.26× fair share.
- **12-h drift:** 3.8 → 6.8 % old metric under hourly switching.
- **No recovery on the joint metric after a drop:** guards stay on relays that lost capacity until rotation. FlashFlow with hourly staggered re-measurement *does* recover fully (83 min).
- **Recovery takes 47 min on the old metric.**
- **The guard rule depends on rotation.**
- **Small committee members are identifiable by probe volume:** real-network ratio 2.8 for the smallest decile; eligibility rejected.
- **The drift lemma must be restated for the share floor.**
- **Strict no-regret is not shown;** the lemma bound holds empirically.
- **PeerFlow is better statically at σ ≤ 0.25.**
- **Model limits:** simulator abstraction; idealised baselines; analytic agreement cost; probe indistinguishability untested (Shadow).

### The campaign is complete and frozen

Phase 1, Phase 2 and the checks C1–C7 are done. Next: Shadow (`shadow/DELTA_AGENT_PROMPT_4.md` §7, which now includes the share floor) and writing.

## FINAL SIMULATION ROUND (2026-11-28 evening; superseded where the checks above changed numbers)

Everything is in `results/data/final2/` and `results/figures/final2/`:
- `FINAL_VERSION.md`: exact options.
- `DESIGN.md`: the three-part design, every parameter and how it was chosen, and the delta to `main.tex`.
- `PAPER_OUTLINE.md`: claims mapped to numbers, unsupported claims, limitations.
- `CAMPAIGN_REPORT.md`: every F and A table.
- `paper_tables.tex`: 82 macros, 15 tables.
- 10 figures at 3.15 × 1.25 in, each with its CSV; the overlap check passes.

Every rule was pre-registered in `choices.json` before its run. Commits were made per item and pushed to `vaibhav-mattoo/tor-experiments`, branch `paper-eval-v2`. `main.tex` is untouched.

### Final version

c-cp median + median-of-means (k = 8) + guard rule with hourly re-draws + readers-only median with coverage (r = 15) + validity rule.
- Committee: 100 seats per position, B_c = 1000.
- Update: θ_p = 0.25, logutil η = 1, ρ̂ floor 0.02.
- Timing: lifetime probe timing.
- Probes in the simulator at the real network's share.

### Phase-1 rules

| Item | Outcome |
|---|---|
| **P1** guard learner | **Failed** at σ = 0.67 (2.89 % joint vs FlashFlow 1.39 %). The fallback kept the current rule, the averaged middle reference, which with hourly re-draws has **no tail**. The capacity-proportional "oracle" was worse (5.1 %) because it lacks Tor's position balancing. |
| **P2** coverage | **Neither r met both conditions** → fallback r = 15. It halves the starved relays (59 → 28) and cuts hours 9–12 excess from 10.1 to 7.8 %, but the drift remains. |
| **P3** validity rule | **Passed** (adopted). No cost; at β = 0.3 the seeds with excess > 10 % fall from 3 to 0. |
| **P4** η = 0.5 | **Not better** → kept η = 1 (η = 0.5: drop 6.3 %, 0/3 recovered). |

### Ours vs FlashFlow, PeerFlow and Tor

Report seeds 3000–3009 (gaming and MirageFlow 5 seeds, scaling 3).
- "Joint" = excess over the optimum with guard, middle and exit loads all optimised; "old" = over the optimum given each scheme's guard load.
- Guards: FlashFlow, PeerFlow and sbws use their own weights; Tor (fixed weights) uses consensus guards.
- Ours is measured after the 6-h guard warm-up.

| Metric | **Ours** | FlashFlow | PeerFlow | Tor (sbws, 5-day avg.) | Tor (fixed weights) |
|---|---|---|---|---|---|
| Static σ = 0, joint (%) | 1.39 ± 0.01 | 1.43 ± 0.02 | **1.10 ± 0.01** | 7.16 | 2.88 |
| Static σ = 0.67, joint (%) | **1.42 ± 0.01** | 1.43 ± 0.02 | 4.37 ± 0.30 | 33.2 | 58.4 |
| p90 RTT σ = 0.67 (s) | **0.362** | 0.386 | 0.42 | 61.6 | 62.9 |
| RTT > 25 s σ = 0.67 (%) | **0.00** | 0.12 | 0.19 | 64.5 | 81.0 |
| Static σ = 0.67, old (%) | **1.41** | 1.43 | 4.37 | 29.9 | 50.3 |
| Hourly switching, joint / RTT > 25 s (%) | **5.0 / 8.1** | 9.2 / 11.4 | 33.6 / 41.3 | 78.1 / 86.1 | 72.7 / 81.5 |
| 30–60 min after drop, joint / old (%) | **11.9 / 2.4** | 62.1 / 47.6 | 77.4 / 59.7 | 78.0 / 67.4 | 76.7 / 46.1 |
| Recovery after drop (min) [seeds] | 46.8 [10/10] | never [0/10] | 23 [9/10] ¹ | 23 [6/10] ¹ | 23 [10/10] ¹ |
| 12 h switching, hours 9–12, joint / old (%) | **13.7 / 6.8** | 56.7 / 47.4 | 56.0 / 47.1 | – | – |
| MirageFlow n = 20, attacker share (%; cap. 4.9) | **4.9** | 50.5 | – | 46.2 | – |
| Guard guessed @1000 circuits (%) | 3.60 | Tor's | Tor's | Tor's | 3.64 |
| Probe / measurement load, real network | 0.19 % | scanner (not modelled) | reports | scanner | scanner |

Notes:
1. "Recovered" means within 1.5× the pre-drop level. These schemes start from a much higher level.

**Ours only:**
- Capture by β = 0.2 dishonest choosers: 10.4 (persistent) / 11.1 (bait-and-switch) / 10.7 % (extreme), against 9.94 % capacity. At β = 0.3: 11.2 %.
- Theorem 6.4 is violated in 0/10 seeds everywhere; the drift lemma has no step violations.
- Gaming:
  - favour-new f = 0.2 / 0.5 / 0.8 gives 4.8 / 4.9 / 5.8 % (capacity 4.9);
  - geo spoof +50 ms gives 6.2 %;
  - dropping φ = 0.2 is punished (1.4 %);
  - selective DoS gives 5.5 % middle, 0 % exit.
- Scaling: 1.34 / 1.23 % joint static at 1,500 / 3,000 relays; drop recovered 3/3.
- Agreement cost (analytic): about 41 KB/s per member, 4.9 s per 150-s period.

### No-regret evidence (A1)

1. **Equilibrium gap.** After the warm-up, Ψ − Ψ* is 0.09 % of |Ψ*| on a static network; utilisation CV 0.09.
2. **Interval regret vs the best relay with ≥ 0.01 % of capacity.**
   - About 0.21 per update static (middle) and 0.13 (exit).
   - Under hourly switching it falls with the interval: 1.29 (1 h) → 1.04 (3 h) → 0.77 (12 h). It does not vanish, and it is about 2.5 under extreme capture.
3. **So:** strong evidence of convergence near the optimum, but not of no-regret in the strict sense. A proof is open.

### Every remaining weakness

- **Geo spoofing:** 1.26× fair share at +50 ms.
- **12-h drift under hourly capacity switching:** old metric 3.8 → 6.8 %; joint 5.8 → 13.7 %. Coverage halves the starved relays but does not remove the drift.
- **After a capacity drop:**
  - joint excess stays at 11.9 %, because guards stay on relays that lost capacity until rotation;
  - recovery takes 47 min, slower than round 3's 23 min. The ablation shows coverage (38 min without) and median-of-means (52 min with k = 1) both slow it.
- **The guard rule's good tail depends on guard rotation** (hourly re-draws in the emulation). Drawn once from a consensus-guard warm-up, it gave a 12 % tail (round 3). The learner failed.
- **Probe volume can identify small committee members.** For the smallest seat-decile members, probes are 2.8× their client bytes per (member, relay) pair on the real network (median member 0.024).
- **Probe cost.** k = 8 costs 0.19 % of real traffic. Without median-of-means (k = 1) static joint excess is lower (1.09 %), but favour-new at f = 0.8 is open.
- **Strict no-regret is not shown** (above). `thm:probes` for median-of-means is empirical only.
- **Extreme capture at β = 0.3:** honest-majority failures in 0.36 % of updates; the drift-lemma cumulative ratio reaches 1.28 (>1).
- **PeerFlow beats Ours at σ ≤ 0.25 statically** (1.10 vs 1.39 %).
- **Model limits:**
  - the simulator is abstract, and FlashFlow is idealised (all relays re-measured every 24 h at once);
  - agreement cost is analytic only;
  - probe indistinguishability is untested (Shadow priority 1);
  - k = 8 was a user decision over the pre-registered rule.

### Confirmation

**The simulation campaign is complete for the paper.** Phase 1 (P1–P4) and Phase 2 (F1–F10, A1–A4) have all run, and O1–O6 are delivered. Next steps are Shadow (the prompt is in `shadow/DELTA_AGENT_PROMPT_4.md` §7) and writing.

## Round-3 summary (2026-11-28 afternoon: D0–D7, G, W1–W3)

### What ran

- **D0:** non-regression, 11 of 11 earlier configs bit-identical, checked twice.
- **D1:** latency-tail diagnosis.
- **D2:** median-of-means grid.
  - D2b chose k with probes scaled to the real network's share.
  - D2c (grouped median-of-means) was skipped, because k = 8 costs ≤ 0.5 pp.
- **G:** guard-weight fixes g1 and g2 (user request), kept out of D6.
- **D3:** scaling to 1,500 and 3,000 relays.
- **D4 + D4x:** 24-h drift diagnosis.
- **D5:** theory checks, plus the implied-loss addition.
- **D6:** full suite for the final version.
- **D7:** users' circuits as feedback (exploratory).
- **W1–W3:** done.

Each item is committed; nothing is pushed; `main.tex` is untouched. Reports are in `results/data/r3/` (`D1_REPORT.md` … `D7_REPORT.md`, `G_REPORT.md`, `DESIGN_DELTA.md`), and choices and deviations are in `results/data/r3/choices.json`.

**Changes of method this round (user instructions):**
- Every efficiency table now leads with excess against a **joint optimum**, in which guard, middle and exit loads are all optimised. The tail metrics follow, and the old metric (optimum *given* the scheme's guard load) comes last.
- k was chosen with probes scaled to the real network's probe share.
- **k = 8 is a user decision, a deviation from the pre-registered rule.** The rule's 0.2 pp cost limit would have given k = 2, which leaves favour-new at f = 0.8 open.

### Final version (D6)

c-cp median + median-of-means with k = 8 probe slots per member and relay (raw residuals averaged before ρ̂), ρ̂ floor 0.02, B_c = 1000, 100 seats, median, θ_p = 0.25, logutil η = 1, lifetime timing.
- **Guards:** the averaged middle reference, emulation (iii), the last 4 h of a 12-h warm-up (pre-registered headline).
- **Probe size:** the simulator uses the real network's probe share.

### Comparison

Report seeds 3000–3009, 654 relays, mean ± 95 % CI.
- **Notation:** "joint" = excess over the joint optimum; "cur." = the old metric.
- **Guards:** every scheme uses its own guards unless noted.
- **Missing joint values:** for (a)/(b)/(c), and for c-cp median outside G, joint numbers were not rerun, so only the old metric is available (–).

| Metric | **Final (D6)** | c-cp median (N3b; joint from G) | (a) | (b) | (c) | FlashFlow |
|---|---|---|---|---|---|---|
| Static σ = 0, joint / cur. (%) | 1.49 / 1.35 | 1.70 / 1.56 | – / 3.41 | – / 3.36 | – / 3.24 | **1.43 / 1.43** |
| Static σ = 0.67, joint / cur. (%) | 3.07 / 1.28 | 3.38 / 1.50 | – / 3.52 | – / 3.50 | – / 3.48 | **1.43 / 1.43** |
| RTT > 25 s, hours 3–4, σ = 0.67 (%) | 11.8 | 12.2 | (2.8 ¹) | (4.1 ¹) | (4.6 ¹) | **0.1** |
| p90 RTT, hours 3–4, σ = 0.67 (s) | 22.4 | 25.5 | (0.43 ¹) | (0.49 ¹) | (1.03 ¹) | **0.39** |
| Hourly switching, joint / cur. (%) | **5.9 / 2.2** | 6.6 / 2.7 | – / 7.7 | – / 8.1 | – / 10.2 | 9.2 / 8.6 |
| 30–60 min after drop, joint / cur. (%) | **25.1 / 1.2** | 25.5 / 1.3 | – / 8.4 | – / 15.7 | – / 17.1 | 62.1 / 47.6 |
| Recovery after drop (min) [seeds] | 23.1 [10/10] | 13.7 [10/10] | 28.7 [9/10] | 32.0 [3/10] | 63.8 [4/10] | never [0/10] |
| 12 h, hours 9–12, consensus guards (%) | **5.7** | 7.7 | 18.6 | 15.4 | 12.6 | 48.3 ² |
| Capture, β = 0.2 worst strategy (%; capacity 9.94) | **11.1** | 11.4 | 11.5 | 11.6 | 12.3 | n/a |
| Capture, extreme β = 0.3 (%) | 15.9 ± 8.5 | (12.5, tuning) | – | – | – | n/a |
| Theorem 6.4 / lemma-corrected bound violated | **0/10 / 0/10** | 0/10 / 0/10 | 2/10 / 0/10 | 6/10 / 0/10 | 10/10 / 0/10 | n/a |
| Favour-new middle share f = 0.2 / 0.5 / 0.8 (%; cap. 5.0) | **4.9 / 5.0 / 5.7** | 4.6 / 27.4 / – | – / 4.6 / – | – / 5.1 / – | – / 5.1 / – | n/a |
| Geo spoof +50 ms, middle share (%) | 7.8 | 8.0 | 7.9 | 10.0 | 9.6 | n/a |
| MirageFlow n = 20 (%) | 3.0 | 3.0 | 3.1 | 3.0 | 2.9 | 51.0 ³ |
| Guard guessed @1000 circuits (%; Tor 3.64) | 3.6 | 3.6 | 92.8 | 3.6 | 3.6 | Tor's |
| Probe share, real network (analytic) | 0.19 % | **0.024 %** | 0.44 % | 0.44 % | 0.44 % | 0 |

Notes:
1. From C8, whole-run histogram; not comparable to the hours 3–4 column.
2. 24-h run (N6).
3. Consensus guards.

PeerFlow (own guards) is better than everyone at σ ≤ 0.25 (1.10 % joint at σ = 0) but collapses under change: 33.6 % switching, 77.4 % after the drop. Full table: `results/data/r3/D6_REPORT.md`.

### Weaknesses closed this round

- **Favour-new up to f = 0.8 (D2/D6).** Median-of-means averages raw residuals before the log. k = 1 already closes f = 0.5; k = 8 closes f = 0.8. D5: the committee's implied loss for the attacker's relays is biased by only −0.05, against −0.14 without it.
- **Recovery no longer degrades with size (D3).** 30–60 min after the drop: 1.3 % at 1,500 relays and 1.5 % at 3,000, recovered 3/3 at a fixed B_c = 1000 (N5 had 31 %). Making B_c proportional to pool size is unnecessary; it would cost 0.74 % instead of 0.19 % of real traffic.
- **Theorem 6.4 and the drift lemma hold for the final version:** 0/10 violations for every strategy, maximum cumulative ratio 0.94.

### Weaknesses that remain

1. **The guard-weight rule causes the latency tail (D1, G).**
   - Guard weight = averaged middle reference tracks *spare* capacity, not capacity.
   - About 15 relays per seed get 3–4.5× their fair guard load and are overloaded by guard traffic alone.
   - 12 % of circuits wait over 25 s at σ = 0.67, against 0.1 % for FlashFlow.
   - Later and longer averaging makes it worse.
   - The old excess metric hides it (1.28 %, better than FlashFlow); the joint metric shows it (3.07 % vs 1.43 %).
   - g1 and g2 remove the static backlog but cost 3–5 pp of joint excess, with p90 ≈ 1.2 s.
   - The open problem is a capacity-tracking guard weight.
2. **Starvation trap under capacity changes (D4, D4x).**
   - The 24-h drift (5.5 → 10.5 %) needs capacity switching, sits at the middle position, and is not caused by stale guards: rotation every 1 h or 4 h does not help.
   - A relay pushed to a tiny share is read by too few members for the median to raise it again.
   - At hour 24, 113 relays holding 15 % of the optimal traffic are starved; a 10× higher q_min halves that.
3. **Geo spoofing:** about 1.6× fair share, unchanged.
4. **Extreme capture at β = 0.3:** the honest seat majority fails in 0.7 % of updates, giving 15.9 ± 8.5 % with seed blow-ups.
5. **Probe cost.** k = 8 is 0.19 % of real traffic, 8× c-cp median. In the simulator at the unscaled probe size it costs 3 pp (4.4 % vs 1.3 %).
6. **Theory (D5).**
   - Ψ = Σ c(ρ ln ρ − ρ) does not decrease at every update: it rises in 39–49 % of updates at the fixed point (noise), and in 17–31 % while tracking change.
   - A no-regret or stability replacement must be an in-expectation, away-from-equilibrium statement.
   - The converged reference is within TV 0.02–0.03 of the optimum given guard load.

### D4 / D5 findings in one line each

- **D4:** the drift is a middle-position starvation trap under capacity changes: not the guards, and not an instability.
- **D5:** no per-step Ψ descent; close to the conditional optimum; drift lemma holds; median-of-means halves the gap between the implied and the true loss (0.17 → 0.08 middle) and removes the favour-new bias.

### Agent work

- **W1:** `paper_tables.tex` regenerated: 352 macros, 14 tables, adding `tab:final-eff`, `-capture`, `-gaming` and `-scaling` and the `\Final…` macros. Not compiled.
- **W2:** `results/data/r3/DESIGN_DELTA.md`. The overnight one is marked superseded.
- **W3:** `shadow/DELTA_AGENT_PROMPT_4.md` §5 and §6.
  - §5: a real relay cannot passively time its clients' circuits; it sees only build exchanges, which favour-new defeats, so D7 stays exploratory.
  - §6: committee probing with median-of-means.

## Morning summary (2026-11-28, overnight queue)

**What finished.**
- **Everything in the queue finished.** N0–N7 and W1–W3 are done, plus the C6/C8 report before them. Each item has its own commit, and nothing was pushed. `main.tex` is untouched.
- **Order deviation:** N5 ran after N6 and N7, because it needed a timing run per network size first.
- **N5 tested the rule-based N3 version (trimmed mean).**
- **Added beyond the spec:**
  - a tuning-seed check of the median aggregate (`tab_n3x_median_vs_trimmed.csv`);
  - the full report-seed suite for that median variant (`results/data/overnight/n3b/N3_REPORT.md`).

  These are labelled supplementary. They did not change the rule-based N3 choice, which was made on tuning seeds.
- **Total compute:** about 2.2 h, against an estimate of 2.1 h.

**Best version.** I recommend "c-cp median": committee-only probing on (c) with these settings:

| Setting | Value |
|---|---|
| Per-member budget B_c | 1000 |
| Committee | 100 seats per position |
| Aggregate | seat-weighted median |
| Reference period | 2.5 min |
| Proposal band θ_p | 0.25 |
| Loss | `logutil`, η = 1 |
| Probe timing | lifetime |

- **Why the median and not the rule-based N3 version (trimmed mean):** the trimmed mean failed the capture constraint on report seeds. It reached 14 % under bait-and-switch and extreme lists, and 48 % with extreme lists at β = 0.3.
- **The median restores capture robustness, Theorem 6.4 and the drift lemma.** It costs about 0.1 pp of static excess.

**Comparison.** Report seeds 3000–3009, 654 relays, mean ± 95 % CI unless noted. All Ours rows use lifetime probe timing. The (a)/(b)/(c) and c-cp rows choose guards from their own averaged middle reference; FlashFlow chooses guards from its own weights.

| Metric | c-cp median (best) | (a) per-guard | (b) shared middle | (c) all shared | FlashFlow, own guards |
|---|---|---|---|---|---|
| Static excess σ = 0 (%) | 1.56 ± 0.01 | 3.41 ± 0.03 | 3.36 ± 0.02 | 3.24 ± 0.02 | **1.43 ± 0.02** |
| Static excess σ = 0.67 (%) | 1.50 ± 0.03 | 3.52 ± 0.07 | 3.50 ± 0.11 | 3.48 ± 0.17 | **1.43 ± 0.02** |
| Hourly switching (%) | **2.82 ± 0.18** | 7.65 ± 0.53 | 8.13 ± 0.57 | 10.20 ± 2.05 | 8.55 ± 0.64 |
| 30–60 min after drop (%) | **1.32 ± 0.06** | 8.41 ± 1.80 | 15.68 ± 4.67 | 17.14 ± 3.03 | 47.56 ± 0.48 |
| Recovery (min) [seeds] | **13.7 ± 0.7 [10/10]** | 28.7 ± 15.5 [9/10] | 32.0 ± 2.5 [3/10] | 63.8 ± 31.3 [4/10] | never [0/10] |
| 12 h, hours 9–12 (%) ¹ | **7.65 ± 0.71** | 18.61 ± 0.94 | 15.37 ± 0.99 | 12.57 ± 0.84 | 48.27 ± 2.94 ² |
| Worst capture, 20 % dishonest (%; capacity 9.94) | 11.41 ± 0.42 | 11.48 ± 0.39 | 11.58 ± 0.42 | 12.26 ± 0.49 | n/a |
| Theorem 6.4 violated (worst strategy) | **0/10** | 2/10 | 6/10 | 10/10 | n/a |
| Lemma-corrected bound violated | 0/10 | 0/10 | 0/10 | 0/10 | n/a |
| Favour-new f = 0.5, middle share (%; capacity 4.97) | 27.4 ± 3.7 ✗ | **4.58 ± 0.39** | 5.08 ± 0.51 | 5.06 ± 0.55 | n/a |
| Geo spoof +50 ms, middle share (%) | 8.01 ± 0.88 | 7.90 ± 1.19 | 9.99 ± 1.59 | 9.63 ± 1.46 | n/a |
| MirageFlow n = 20, attacker share (%) | 3.02 ± 0.36 | 3.14 ± 0.35 | 2.99 ± 0.37 | 2.94 ± 0.44 | 51.0 ³ |
| Guard guessed after 1000 linked circuits (%; Tor 3.64) | **3.6** | 92.8 | 3.6 | 3.6 | 3.64 (Tor's guards) |
| Probe share, real network (analytic) | **0.024 %** | 0.44 % | 0.44 % | 0.44 % | 0 (scanner) |
| Median / p90 RTT at σ = 0.67 (s) | 0.28 / 10.2 ± 9.4 | 0.27 / 0.43 ⁴ | 0.27 / 0.49 ⁴ | 0.27 / 1.03 ⁴ | **0.25 / 0.39** |
| Circuits through an overloaded relay at σ = 0.67 (%) | 8.5 ± 1.8 | 2.8 ⁴ | 4.1 ⁴ | 4.6 ⁴ | **0.11** |

Notes:
1. Consensus guards.
2. From the 24-h run (N6), seeds 3000–3004.
3. Consensus guards, final campaign.
4. From C8; (b) and (c) also use the 0.44 % probe load.
5. Rows from capture through guard guessing use consensus guards (Stage C for (a), (b) and (c); N3b for c-cp median).

**Three most important findings.**
1. **Committee-only probing matches FlashFlow on a static network and beats it decisively under change.**
   - The change is that only about 100 committee members probe each period, and they propose one step from the reference using a log-utilisation loss.
   - On a static network: 1.5 % against 1.4 %. Under hourly switching: 2.8 % against 8.6 %. After a capacity drop: 1.3 % against 48 %.
   - It needs 1/18 of the probe traffic of all-chooser probing (0.024 % of real carried traffic), and gives Tor-level guard privacy.
   - With a median aggregate it also keeps capture at or below every earlier version, and makes Theorem 6.4 hold in every seed.
2. **Earlier efficiency claims rested on handicapped baselines.**
   - Every arm drew guards from the noisy consensus, and excess is measured against the optimum *given* guard load.
   - With guards drawn from their own weights, FlashFlow is at 1.43 % at every σ, which beats (a), (b) and (c) (3.2–3.5 %).
   - The paper's "52 % → 12 %" headline compares against Tor's consensus guards, not against a fair central baseline.
3. **Open weaknesses of the best version.** These are contradictions to report, not results to tune away.
   - **Favour-new at f = 0.5 is not closed.** The middle share is 27 % (one-step proposals from single readings, and the log loss is not unbiased). (a), (b) and (c) hold at 5 %.
   - **Geo spoofing** gives about 1.6× the fair share at every attacker size.
   - **The latency tail is heavy at σ = 0.67:** p90 10 s against 0.39 s, and 8.5 % of circuits cross an overloaded relay against 0.1 %. The excess cost is the same.
   - **Recovery after a drop degrades with network size:** 31 % at 3000 relays. A member reads a shrinking fraction of relays per term, so B_c or the committee's coverage must scale with n.
   - **Excess still drifts over 24 h:** 5.9 → 10.1 %.

**Where to look.**
- `results/data/overnight/N3_REPORT.md` and `n3b/N3_REPORT.md`
- `results/data/overnight/DESIGN_DELTA.md`: what the version removes or changes relative to `main.tex`
- `results/data/overnight/choices.json`: every automatic choice and its reason
- `results/data/fix/TABLES.md` and `TABLES_C6_C8.md`
- `results/data/final/paper_tables.tex`: macros and tables, regenerated by `python -m regretor.experiments.paper_tables`
- `shadow/DELTA_AGENT_PROMPT_4.md` and the new Shadow probe mode (`shadow/sidecar/probe_mode.py`, list-host committee options). These are untested against real tor.
- `EXPERIMENT_SETUP.md` §§10–11.

---

Repo: `optimal-locaware-loadbalancing`, branch **`paper-eval-v2`** (cut from `paper-experiments`). Last commit when this was written: `5237aa2`.
The paper source is `main.tex` at the repo root. It is untracked and the user edits it.

## Ground rules from the user (do not break these)
- **Do not push.** Commit only.
- **Leave existing defaults, CLI flags and scheme behaviour unchanged.** New behaviour goes behind opt-in config keys. After any change, check that default runs still match the old cache bit-for-bit.
- **Use a fresh cache directory** for new campaigns (`results/cache_eval`).
- **Keep report seeds (3000–3009) separate from tuning seeds (1000–1002).**
- **Do not tune toward the paper's claims.** Report contradictions.
- **Keep internal names out of the paper.** It must not mention "v2", "RegreTor"/"regretor", or other internal names. In text and figures the method is just **"Ours"**. Baselines use their literature names.
- **Use the authors' own code where possible.** The CLAPS `bandwidth_weights.py`, the sbws Torflow scaling and the OptiMix/LARMix/LAMP routing code are already ported.
- **Run Python with `.venv/bin/python` and `PYTHONPATH=.`.** Set `OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1`; without this, the parallel jobs oversubscribe the CPU.

## What the scheme is ("Ours", key `ours` in `regretor/schemes/__init__.py`)
- **Simulator:** Tor-like, with Δ = 10 s rounds. The metric is excess = F/F* − 1, where F = Σ y²/c.
- **How clients pick relays:**
  - Clients probe relays. Each guard runs a constant-step Hedge over middles, and each middle runs one over exits.
  - Lists are KL-projected into a band around a committee-median reference: θ₁ for guards' lists, θ₂ for middles' lists, with an earned-share budget.
- **Tuned settings:**
  - control-variate estimator: ℓ̂ = [b + 1{probed}(X − b)/q] / X_max, with ηℓ̂ clipped at −1
  - geo-corrected loss: the reading minus the round trip predicted from relay coordinates, with per-pair log-normal error σ = 0.3
  - X_max = 1.5 s, η = 10, window w = 15 rounds (2.5 min), reference renewed every 5 min
- **Key finding behind the loss choice:**
  - With full RTT as the loss, the equilibrium is biased towards nearby relays: ≥ 8% excess even with exact losses.
  - Using "RTT − min RTT" (CAR style) is catastrophic (76–650% excess). A relay overloaded at its first readings looks uncongested forever, and the loss can be gamed by padding. That loss was removed.

## Baselines (`regretor/schemes/measured.py`, plus existing ones)
| Name in paper | Key | Model |
|---|---|---|
| Tor (sbws) | `sbws` | Torflow scaling from sbws `v3bwfile.py`: measured × descriptor bandwidth / mean, capped at 5% |
| FlashFlow | `flashflow` | capacity × LN(σ = 0.056), re-measured every 24 h |
| PeerFlow | `peerflow` | Fig. 2/3 update rules, ε = 0.25; given a favourable 1 h period |
| CAR | `car` | Wang et al. FC'12: 10 candidates, P ∝ 1/(α + t_c); given favourably pooled estimates |
| PredicTor | `predictor` | HistGradientBoosting classifier on 9 features, retrained hourly |
| also | `vanilla`, `claps_cr`, `thesis` (ε-EXP3), `oracle` | |

- **Central-weight baselines and Tor's balance equations:** if the balance equations fail (`BALANCE_EG_ERROR`), these baselines keep the last valid Wxx constants (commit `12cfdae`).
- **MirageFlow adversary** (`adversary.kind = "mirageflow"`, `cluster_n`): multiplies the scanner weights of adversarial relays.

## Drivers and outputs
- **`regretor/experiments/eval.py`:** 654 relays ("scaled"), report seeds 3000–3009. Run with `--only E1 E4 E3 ABL E8 E5 E11 TH1`.
  - Writes figures to `results/figures/eval/` (PDF and PNG) and data to `results/data/eval/` (CSV).
  - Figures: `fig_efficiency`, `fig_latency_convergence`, `fig_dynamics` (capacity drop), `fig_mirageflow`, `tab_gaming` (drop / selective DoS), `fig_capture`, `fig_guard_discovery`, `fig_ablation`, `tab_eta`, `fig_long_runs` (12 h), `fig_theta1`.
- **`regretor/experiments/eval_mix.py`:** mixnet comparison (Ours vs LAMP, LARMix, OptiMix, Uniform). Outputs `fig_mixnet` and `tab_mixnet_tuning`.
- **Tests:** `regretor/tests/test_eval_baselines.py`, 9 tests, all passing.
- **Setup notes:** `EXPERIMENT_SETUP.md` §8.

## Results so far
- **Efficiency (654 relays, σ = 0.67, tuning seeds):**
  - Ours ≈ 2.7% excess
  - Optimal 0.75%
  - Tor today (vanilla) 59%
- **Smoke test, 300 relays, 2nd hour (excess):**

  | Scheme | Excess |
  |---|---|
  | vanilla | 50.7% |
  | sbws | 30.4% |
  | PredicTor | 27.9% |
  | PeerFlow | 16.4% |
  | CAR | 12.4% |
  | FlashFlow | 8.6% |
  | **Ours** | **2.96%** |
  | oracle | 1.38% |

- **θ₁ sweep (TH1, 654 relays, 10 seeds; `results/data/eval/fig_theta1.csv`).** Accomplices hold 9.9% of capacity.

  | θ₁ | Excess, static | Excess after capacity drop | Guard guessed @200 / @1000 circuits | Accomplices' share |
  |---|---|---|---|---|
  | 0.25 (current) | 2.7% | 7.4% | 39% / 98.5% | 11.3% |
  | 0.1 | 4.6% | 12.2% | 12% / 55% | 11.1% |
  | 0.05 | 9.6% | 24.9% | 5.6% / 14% | 10.5% |
  | 0 | 31.9% | 60.1% | 3.6% / 3.6% | 10.1% |
  | 0, reference from guards' proposals (`ref_theta_guard = 0.25`) | 2.9% | 12.0% | 3.6% / 3.6% | 11.8% |

  - **Plain θ₁ = 0 freezes the reference**, because it is the median of pinned lists.
  - **The shared-reference variant** removes guard leakage (guessing falls to Tor's baseline) for +0.26 pp excess, slower recovery and +0.5 pp capture. It is not yet in the paper's design. Adopting it needs a description of how proposals are committed and certified.
  - **The tuned learner leaks more than the old scheme:** 98.5% vs 90.4% guard-guess success at n = 1000. This is a contradiction to report, not hide.

## Full campaign (finished 2026-11-27 15:29, 10 seeds; CSVs in `results/data/eval/`)
- **Background on the earlier crashes.** `common.run_all` caches a failed run as a pickle with an `"error"` key and re-raises it on every later run. If an error survives a code fix, delete the error pickles from `results/cache_eval`.
- **Excess cost by consensus-weight error σ (`e1_efficiency.csv`)**:

  | Scheme | σ = 0 | σ = 0.25 | σ = 0.5 | σ = 0.67 |
  |---|---|---|---|---|
  | Ours | 1.9 | 2.0 | 2.3 | 2.7 |
  | FlashFlow | 1.8 | 3.0 | 5.8 | 7.6 |
  | PeerFlow | **1.65** | 3.4 | 9.5 | 14.9 |
  | CAR | 7.9 | 10.0 | 13.8 | 33 |
  | PredicTor | 11.7 | 12.2 | 17.4 | 25.9 |
  | Tor (sbws) | 22 | 31 | 37 | 37 |
  | Optimal | 0.8 | 0.8 | 0.8 | 0.8 |

  At σ = 0, PeerFlow and FlashFlow match or slightly beat Ours. Report this honestly.
- **Gaming (`tab_gaming.csv`)**: a relay that drops φ = 0.5 of circuits falls to 0.3% share (fair share 5%). Selective DoS on exits drives its exit share to about 0. Drop rates up to 0.2 gain nothing.
- **η table (`tab_eta.csv`)**: flat for η between 1 and 20, worse at 40 and above.
- **Long runs (12 h, hourly capacity changes, `fig_long_runs`)**: Ours **drifts up** from about 6% to about 18% excess over 12 h, while sbws sits around 100% and FlashFlow around 45%. This drift is unexplained and needs investigating before claiming long-run stability. Accomplices' share stays between 10.5% and 12% (capacity 10%).
- **Figure issues to fix**:
  - `fig_guard_discovery`: the "Tor (guess the largest guard)" label overlaps the n = 10 points.
  - `fig_dynamics`: the drop annotation overlaps the PredicTor line.
  - `fig_long_runs`: the left legend overlaps the sbws line.
  - `fig_latency_convergence`: the CDF has a jump at about 31 s, the overload latency sentinel. Explain it in the caption or clip the x-axis.
  - `fig_ablation`: the "free lists" bar reaches about 30,000% and stretches the log axis.

## Open problems and next steps
1. **Look into the 12 h drift and fix the figure issues listed above.**
2. **The mixnet results look suspect and should not go in the paper yet** (`results/data/eval/fig_mixnet.csv`):
   - LAMP, OptiMix and several heterogeneous-capacity arms show ~30,903 ms median latency. That is a saturation or cap value, not a real measurement.
   - η tuning picked 0.3, which is the edge of the grid. Extend the grid downwards.
   - Check the load / ρ̄ setting and the latency cap before trusting the results.
3. **Rewrite the Evaluation section of `main.tex`** from the new CSVs, with ten seeds and mean ± CI. Use `figure*` for wide figures.
   - State that the baselines got favourable settings (PeerFlow 1 h updates, CAR pooled estimates).
   - Also fix stale numbers: the dropping sentence ("a few percent at X_max = 10 s") should use the `tab_gaming` numbers at X_max = 1.5 s, and the recovery text ("38 minutes") should come from `fig_dynamics`.
   - The Design, Lemma 5.3, appendix proof, parameter table and Related Work sections are already updated for the new estimator and loss.
4. **Update `EXPERIMENT_SETUP.md` with the final results and commit** (do not push).

## Status at pause (2026-11-27 ~18:30)
- **Stage 2 (`regretor/experiments/final.py`, cache `results/cache_final`) paused.**
  - TH1 and CAP are done with B = 100 (`results/data/final/tab_theta1.csv`, `tab_capture.csv`).
  - Rerunning with the chosen B means new configs; the B = 100 runs stay cached.
  - Resume with `python -m regretor.experiments.final --jobs 11` after setting B in `FINAL_PROBES` (`regretor/schemes/__init__.py`).
  - Disk was full once. Runs are now slimmed in the worker (about 1 MB each), and about 3.9 GB is free.
- **Theorem 6.4 violations in (a), 6 of 10 seeds: the assumption fails; this is not a units error.** From a decomposition with the opt-in `capture_log`, seeds 3001/3006/3007:
  - **Dishonest steering is within its term of the bound** (0.81–0.92×).
  - **The excess is honest traffic.** Honest guards send 12.4–14.8% of their circuits to accomplices, against 8.8–10.8% in all-honest runs, in 87–95% of windows.
  - **Mechanism:** dishonest committee seats raise ref(A) from about 0.09 to about 0.13. The band floor e^(−θ₁)·ref then forces honest lists to keep about 0.10 or more on A, so honest traffic cannot be at equilibrium.
- **(c) is bimodal without dishonest choosers** (7 of 10 seeds stuck at about 14%). With η = 10, one-step proposals saturate the band edges, so the coordinate-wise median jumps to an edge (TV to the honest mean 8–11%).
  - At B = 250 all 3 tuning seeds converge (3.1–3.3%). At B = 250 and η = 3, TV is 0.3–0.4%.
  - The (b) and (c) versions also converge slowly (3–4 h), so 2-hour static numbers understate them.
- **Retune at 654 relays** (`results/data/final/tab_retune_654.csv`, tuning seeds, 4 h): **B = 250 is best**, and B = 100 is unstable (1 seed in 3 goes bad).

  | Version | Excess, hours 3–4 |
  |---|---|
  | (a) | 3.51% |
  | (b) | 3.31% |
  | (b), median over all guards | 3.18% |
  | (b), η = 3 | 3.3% |

- **Next:**
  1. Set B = 250 (possibly η = 3 and an all-guard median for (b)/(c)).
  2. Rerun Stage 2.
  3. Stage 3 report (see the user's spec in the conversation).

## Final campaign done (2026-11-27 ~21:00) — supersedes "Status at pause"
- **Settings:** B = 250 and η = 10 (chosen on tuning seeds, `tab_eta_check.csv`). The campaign has versions (a) `ours_a` and (b) `ours_b`, plus all baselines. (c) `ours_c1` appears only in the θ₁ figure. The 100-seat committee is kept.
- **Read first:** `results/data/final/STAGE3_REPORT.md`. It has:
  - all tables
  - contradictions with `main.tex`
  - per-version replacement sentences
  - the Thm 6.4 decomposition
  - what (c) would make unnecessary

  The raw tables are in `results/data/final/TABLES.md`; `EXPERIMENT_SETUP.md` §9 has the setup.
- **`main.tex` has NOT been edited.** The user said not to edit the Evaluation section or the design sections; the replacements are proposals.
- **Biggest new findings:**
  1. **"Favours new circuits"** (probes see no queue at A) lets a 5 % attacker take 62–86 % of middles. The band does not stop the reference ratchet.
  2. **Theorem 6.4 fails** in 4/10 (a) and 7/10 (b) seeds because honest traffic is pulled in through the poisoned reference. Dishonest steering itself stays at 0.18–0.30 of its bound. The Prop. 6.3-envelope correction holds but is vacuous (10³–10⁶× slack). The bound plus the measured poisoning term holds with 0.52–0.94 ratio. A non-compounding bound on reference drift is still needed.
  3. **12-h drift persists** (budget-caused).
  4. **At σ = 0, Ours is worse than Tor and the measured baselines.**
  5. **Geo spoofing gives 1.6–2× the fair share.**
- **Open, needs a user decision:**
  - sbws needs the 5-day measurement averaging before its 4-h and 12-h numbers can be cited.
  - Whether to address the favours-new-circuits attack in the design.
  - The 12-h drift fix (γ is kept at 0.05 by the user).
- **Fixes this round:**
  - The `measured.py` dir-spec fallback also catches the CLAPS file's `UnboundLocalError`; one sbws 12-h seed was rerun.
  - Figure fixes: (b) and (c) have their own colours, the drop-figure label is shortened, and the ablation labels are offset.
- **Disk:** about 3 GB free. The old `cache_eval` (7 GB) and `cache_paper` (5.6 GB) could be removed with the user's OK.
