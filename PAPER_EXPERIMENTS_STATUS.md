# Paper experiments: status

Branch `paper-experiments` (from `regretor-sim`). Driver: `python -m regretor.experiments.paper --phase {0,A,B,C} [--only ...]`.
Paper source: `main.tex` in the repo root (the brief referred to `paper/main.tex`; there is no `paper/` directory).

## Phase 0: implementation of `regretor_paper` — DONE (2026-11-25)
- `regretor/schemes/paper.py` (new scheme), `PAPER_DEFAULTS` in `regretor/schemes/__init__.py`.
- Opt-in additions to shared code: `band.weighted_median_reference`; RNG purposes `probe`, `committee`;
  simulator adversary kinds `drop_fraction` and `selective_dos`.
- Bit-for-bit check vs the previous commit (v2 with switches+audits+buffering, v2 consensus-as-capacity,
  original with a step, vanilla with Byzantine choosers and MI): IDENTICAL. `make test`: 28 passed (4 new).
- Timing: 0.006 s/round at 300 relays, 0.019 s/round at 654 relays.
- η tuning (tuning seeds 1000–1004, 300 relays, excess 50–70 min after a step): strict η_max (Prop. 5.5) ≈ 5e-5;
  tuned under it = 1e-4 (67 % excess, learners barely move). Best overall η = 0.3 (9.0 %), at which the
  potential never increased; Φ increases in 30–48 % of windows for η ≥ 1. Experiments use η = 0.3 and report
  the constrained value separately (see RESULTS_PAPER.md, "Contradictions").

## Phase A: first usable results — DONE (2026-11-25)
300 relays / 5 000 clients, 2 h, seeds 3000–3002. 375 runs, ≈ 2.5 min of simulation on 11 workers, plus ≈ 3 min of
diagnostics on tuning seeds. A1–A8 all produced (figures `results/figures/paper/pA*`, CSVs `results/data/paper/pA*`);
`RESULTS_PAPER.md` v1 and `paper_numbers.tex` v1 written. Main findings: probes defeat fake readings, dropping and
selective DoS; enforcement keeps colluders at their capacity share; the identity of Theorem 5.1 holds to 6e-14;
but the scheme's efficiency is ≈ 11 % excess at σ = 0.67 (v2: 1.8 %), diagnosed in RESULTS_PAPER.md.
## Phase B: full-scale numbers — DONE (2026-11-25)
654 relays / 20 000 clients, seeds 3000–3004 (B7, B8: 3000–3002). Scale tuning (65 runs) + 583 runs in 13 min of
simulation; B6 analysis re-run after a fix (guard weights not initialised in the analysis). B1–B8 figures and CSVs in
`results/figures/paper/pB*`, `results/data/paper/pB*`; CLAPS-CR included in B1 with 5 seeds.
Headline: paper scheme 11.6 % excess at σ = 0.67 (vanilla 52 %, CLAPS-CR 47 %, v2 1.1 %, oracle 0.75 %).
## Phase C — DONE locally (2026-11-25)
- C1: 12 h runs at 654 relays, 3 seeds (`pC1_long_runs`).
- C2: mixnet check on Nym, 3 seeds (`pC2_mixnet`).
- C3 (Shadow): NOT RUN — this machine has no `sbatch`. Exact instructions for a Delta session are in
  `shadow/DELTA_AGENT_PROMPT_3.md` (probe mode for `s_relay.py`, committee reference in `listdir.py`, a third arm,
  Run 1: 15 jobs at scale 0.005 for 30 sim-min; Run 2: 6 jobs at scale 0.01 for 60 sim-min; optional E7 classifier).

## Remaining
- C3 on Delta (blocked here; ≈ 45 + 50 node-hours estimated).
- E7 (probe indistinguishability) depends on C3.
- Nothing else pending. Total compute here ≈ 25 min of simulation on 11 workers plus diagnostics.
