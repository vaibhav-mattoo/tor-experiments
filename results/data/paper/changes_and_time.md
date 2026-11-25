
## Code changes (branch `paper-experiments`)

- `regretor/schemes/paper.py` (new): the paper's scheme; `PAPER_DEFAULTS` and the `regretor_paper` entry in
  `regretor/schemes/__init__.py`.
- `regretor/band.py`: new `weighted_median_reference` (seat-weighted median; equals `median_reference` for equal weights).
- `regretor/env.py`: RNG purposes `probe` and `committee` (new streams; existing streams unchanged).
- `regretor/sim.py`: opt-in adversary kinds `drop_fraction` (φ = `adversary.phi`) and `selective_dos`, which remove the
  killed circuits' load and log the failed fraction (`out["failed"]`).
- `regretor/tests/test_paper.py`: budget (Lemma 5.4), committee median = full median, unbiased probe estimates,
  projection onto an asymmetric box.
- `regretor/experiments/paper.py`, `regretor/experiments/paper_report.py`: drivers and report generator.
- Non-regression: four fixed-seed configs (v2 with switches, audits and buffering; v2 with consensus-as-capacity; the
  original with a step; vanilla with Byzantine choosers and leakage) are bit-for-bit identical to the previous commit;
  `make test`: 28 passed.

## Wall time

- Phase 0 (implementation, tests, tuning): tuning 65 runs in 25 s.
- Phase A: 330 + 45 runs, 108 s + 23 s of simulation on 11 workers; diagnostics ≈ 3 min.
