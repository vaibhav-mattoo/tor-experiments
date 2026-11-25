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

## Phase A — PENDING
## Phase B — PENDING
## Phase C — PENDING
