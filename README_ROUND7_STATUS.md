# Round 7: status bundle (blocked on Shadow cell-level data)

Date: 2026-11-29. Branch `paper-eval-v2`, commit 1f0f341 or later.
Round 6 context: `AGENT_HANDOFF.md` "ROUND 6" and `results/data/r6/` (both included).

## TL;DR

- The Round 7 code is written, smoke-tested and pushed. All keys are opt-in.
- Every decision rule is pre-registered in `results/data/r7/choices.json`.
- D0 non-regression passes: the round-3 set plus 6 round-6 configs are **all bit-for-bit identical**.
- The R2 delay-optimum validation passes on the central test curve (max relative difference 3.7e-7).
- **R1–R7 have not run.** They all depend on the smooth queue curve from R1, and R1 needs **Shadow cell-level data that does not exist yet**.
  - `shadow/results/s1/` has only aggregate tables (q1_classifier, q2_load, q2_oracle, q2_pivot, q3_scheduler, d0_fit).
  - `shadow/results/w_fit.json` has 11 isotonic points only.
- The user chose to **wait for the cell file**, not to fall back to the isotonic points.
- Once the file lands, the full chain is one command, about 4–4.5 h:
  - fit → R1 → R2 → R3 → R4 → R5 → R6 → R7run → R7report.
  - It commits and pushes per item.

## What is needed from you / the Shadow side: the cell file

Put **one CSV** at `shadow/results/s1/q2_cells.csv`. Any name containing `cell` under `shadow/results/s1/` is found.

**Rows:** one per (relay, 150-s window) cell. Use the same cells that produced `w_fit.json`: S1 runs L0/L2/L3 × networks 1–2, about 1,087 cells. More cells are fine.

**Required columns** (names matched case-insensitively; the first match wins):

| meaning | accepted names | units |
|---|---|---|
| utilisation ρ of the relay in that window | `util`, `utilisation`, `utilization`, `rho`, `util_mean` | fraction of capacity; values > 1 are allowed and clipped to 1 |
| oracle per-cell queueing delay (the quantity `q_s` in w_fit.json was fitted to) | `oracle`, `oracle_s`, `oracle_mean_s`, `q`, `q_s`, `qdelay`, `qdelay_s`, `oracle_mean` | seconds or ms. The column is read as ms if its median is > 1 and converted to s |
| relay identifier | `relay`, `fp`, `fingerprint`, `relay_id`, `u` | any; used for the bootstrap and CV grouping |

Optional, kept but unused: `run`, `level`, `network`, `window`.

Without a relay column, the bootstrap falls back to resampling cells. That is weaker; please include it.

### What happens to the file (pre-registered rule "fit")

1. **Central curve.** A strictly increasing curve is fitted by monotone penalised least squares on a 0.02 grid of ρ ∈ [0, 1] (Δ ≥ 1e-6 s). The second-difference penalty λ is chosen by 5-fold CV over relays.
2. **Band.** There are 1,000 relay-bootstrap refits. The low-slope and high-slope curves are the refits at the 5th and 95th percentile of w(0.9) − w(0.1).
3. **Reference.** A parametric fit a + b·ρ/(1−ρ)^γ, for reference only.
4. **Output.** All four curves go to `results/data/r7/w_curves.json`: isotonic (the round-6 w_fit.json), central, low and high.

## Round 7 plan, with the rules as registered

The full rule text is in `choices.json`. Summary:

- **R1. Queue-curve robustness (report only).**
  - Run on the round-6 final version: static σ = 0.67 and a 25 % drop, under all four curves.
  - Report joint, delay and old excess, plus tails and recovery.
  - All later items use the central curve.
- **R2. Delay metric.**
  - Excess is D/D* − 1, where D = Σ y·w(ρ), with w extended linearly above 1 and backlog waits excluded.
  - D* is taken at the equal-ρ water-fill and validated by an LP over the convex-envelope supporting lines of ρ·w(ρ).
  - It is reported beside the quadratic joint excess (which comes first), with mean and p90 RTT, for every scheme in F1/F2.
- **R3. Oracle ladder (report only).** Rungs: exact ρ → exact queueing delay through w⁻¹ → k = 8 → k = 32. Reported as the share of the gap to FlashFlow explained by each step.
- **R4. Tuning.**
  - Grid: η ∈ {0.3, 0.5, 1} × k ∈ {8, 16} × loss ∈ {logutil, logdelay}.
  - Pick the lowest static joint excess among arms that recover in all seeds and whose switching excess is ≤ the current version + 1 pp.
  - Report probe cost per k.
- **R5. Synchronised speed-test cap (cap_sync).**
  - Variants: θ ∈ {0.7, 1.0} × tests daily (30 s, error LN 0.056) or every 2.5 min (0.15 s, error LN 0.79, 1-h average). Test traffic is ≤ 0.2 %.
  - Adopt a variant only if all of these hold:
    - favour probes at a = 0.99, and the combined MirageFlow + favour-probes attack, are each ≤ 2.5× the passive share;
    - MirageFlow alone is ≤ 2×;
    - switching is ≤ no cap + 1.5 pp;
    - recovery happens in all seeds.
- **R6. Spare-capacity reading.** Exploratory only, never adopted.
- **R7. Final campaign on the central curve.**
  - Items: F1, F2, F4, F5, F7, F8, F9, A1, C7 (seeds 3000–3009; F7/F8 use 5 seeds, F9 3).
  - Sensitivity under the isotonic, low and high curves on seeds 3000–3004. The cut from 10 seeds was pre-registered for the time budget.
  - Then regenerate paper_tables.tex, the figures, DESIGN.md, PAPER_OUTLINE.md and the handoff.

## Evidence so far

### D0 (`results/data/r7/tab_d0_nonregression.csv`)

All 21 configs are identical. The new code (`delay_opt`, `oracle_reading`, `logdelay`, `cap_sync`, `reading="spare"`, `mirage_n`) does not touch defaults.

### R2 pilot (`results/data/r7/r2_pilot_validation.md`)

| curve | max \|D*_wf / D*_LP − 1\| | verdict |
|---|---|---|
| central (test curve) | 3.7e-7 | PASS |
| isotonic (round 6) | 2.9e-2 on 8/10 snapshots | expected: its plateaus make ρ·w(ρ) non-convex, so the water-fill is not globally delay-optimal there |

A related point from the smoke test, on the isotonic curve:

- delay excess: Ours ≈ 24 % vs FlashFlow ≈ 7.4 %;
- quadratic joint excess: 7.1 % vs 1.4 %.

The delay metric is therefore *less* favourable to Ours than the quadratic one. This is a smoke number, not a result.

## Code added this round (all opt-in)

- **`regretor/schemes/paper.py`:**
  - `oracle_reading="rho"|"qdelay"`;
  - `logdelay=True`;
  - `reading="spare"` (with `spare_mode`);
  - `cap_sync=True` (with `cap_period_rounds`, `cap_avg_n`).
- **`regretor/env.py`:** the adversary key `mirage_n`, for the combined attack.
- **`regretor/sim.py`:** `metrics.delay_opt`, which outputs `D`, `Dstar` and `excess_delay`.
- **`regretor/experiments/r8.py`:** the round-7 driver. Items: rules, fit, D0, R1–R6, R7run, R7report.

## Decisions an outside reviewer could weigh in on

1. **Whether to keep waiting.** The alternative is to fit the "central" curve to the 11 isotonic points, with a band from a ± per-point CI. This needs the user's approval, because it changes the pre-registered fit rule. It must be recorded in choices.json before any run.
2. **The R2 finding to expect.** If the central curve is close to the isotonic one, the water-fill optimum is not delay-optimal for the isotonic curve (2.9 % gap). The paper should say the quadratic joint optimum is the reference and that D* is a convex-envelope bound.
3. **Carried-over open problems from round 6.** None of these is addressed by R1–R6 except via R3/R4 (efficiency) and R5 (probe recognition):
   - probe recognition (a* = 0.85 vs measured AUC 0.97–0.98);
   - a static gap of +4.5–6.7 pp to FlashFlow under Shadow's curve;
   - joint-metric recovery in only 2/10 seeds.

## Files in this bundle

- `README_ROUND7_STATUS.md` (this file) and `AGENT_HANDOFF.md`.
- `results/data/r7/`: choices.json, the D0 table and log, and the R2 pilot.
- `results/data/r6/`: all round-6 reports, tables, DESIGN.md, PAPER_OUTLINE.md and paper_tables.tex.
- `results/figures/r6/`.
- `shadow/results/w_fit.json` and `shadow/results/s1/*` (the aggregates that exist).
- `shadow/STATUS.md` and `shadow/DELTA_AGENT_PROMPT_4.md`.
- Code: `regretor/schemes/paper.py`, `regretor/env.py`, `regretor/sim.py`, `regretor/waterfill.py`, and `regretor/experiments/r6.py`, `r7.py`, `r8.py`.
