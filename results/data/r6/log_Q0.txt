# Q0: w(ρ) source — BLOCKED

`shadow/results/w_fit.json` (Shadow's isotonic fit at 0.1 steps) does not exist: not in this checkout, not on `paper-eval-v2`, not on `shadow-delta`. The only Shadow load–delay data available are the five 0.3-wide bands of `shadow/results/s1/q2_oracle.csv`, which the r5 fit (`results/data/r5/w_fit.json`) already uses (isotonic over those bands). Nothing finer can be derived without the per-cell data, so no fit was invented. Q1–Q4 use the r5 fit. When the file exists: `python -m regretor.experiments.r7 --item Q0`.

