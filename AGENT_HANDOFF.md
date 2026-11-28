# Handoff: evaluation round for the location-aware load-balancing paper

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
