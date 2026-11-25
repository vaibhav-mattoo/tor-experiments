
## Code changes (branch `paper-experiments`)

- `regretor/schemes/paper.py` (new): the paper's scheme; `PAPER_DEFAULTS` and the `regretor_paper` entry in
  `regretor/schemes/__init__.py`.
- `regretor/band.py`: new `weighted_median_reference` (seat-weighted median; equals `median_reference` for equal weights).
- `regretor/env.py`: RNG purposes `probe` and `committee` (new streams; existing streams unchanged).
- `regretor/sim.py`: opt-in adversary kinds `drop_fraction` (φ = `adversary.phi`) and `selective_dos`, which remove the
  killed circuits' load and log the failed fraction (`out["failed"]`).
- `regretor/tests/test_paper.py`: budget (Lemma 5.4), committee median = full median, unbiased probe estimates,
  projection onto an asymmetric box.
- `regretor/experiments/paper.py`, `paper_c.py`, `paper_mix.py`, `paper_report.py`: drivers, the mixnet subclass for C2,
  and the report generator.
- `regretor/env.py`: opt-in `capacity.step_honest_only` and `capacity.step_end_round` (the flood strategy of B3).
- Non-regression: four fixed-seed configs (v2 with switches, audits and buffering; v2 with consensus-as-capacity; the
  original with a step; vanilla with Byzantine choosers and leakage) are bit-for-bit identical to the previous commit;
  `make test`: 28 passed.

## Wall time

- Phase 0 (implementation, tests, tuning): tuning 65 runs in 25 s.
- Phase A: 330 + 45 runs, 108 s + 23 s of simulation on 11 workers; diagnostics ≈ 3 min.
- Phase B: scale tuning 65 runs (~1.5 min) + 583 runs in 782 s on 11 workers; analysis ≈ 3 min.
- Phase C: C1 18 runs of 12 h (654 relays) + C2 24 mixnet runs, 153 s in total. C3 (Shadow) not run here: no `sbatch`; instructions in `shadow/DELTA_AGENT_PROMPT_3.md`.
