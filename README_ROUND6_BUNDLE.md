# Round 6 bundle: read this first

This bundle updates the evaluation of a Tor load-balancing scheme called **Ours**. In it, relays are weighted from a committee's latency probes using online learning, not from bandwidth measurements. It follows `campaign_handoff_round5.zip`. Report contradictions; don't tune toward the paper's claims.

## Read in this order

1. **`AGENT_HANDOFF.md`, top section "ROUND 6".** The summary: decisions, headline table, the probe-recognition threshold, cap results, remaining weaknesses, and the final reading spec for Shadow.
2. **`results/data/r6/CAMPAIGN_REPORT.md`.** Every table, followed by the Q1, Q2, Q3 and Q0 reports.
3. **`results/data/r6/choices.json`.** Every pre-registered rule and its outcome. Q0b was added when Shadow's w(ρ) fit arrived, before Q0 ran.
4. **`results/data/r6/DESIGN.md` and `PAPER_OUTLINE.md`.**
   - DESIGN.md is the current design. It records why Theorem 6.4 and the drift lemma were dropped.
   - PAPER_OUTLINE.md has the defensible claim, claim-by-claim support, and limitations.
5. **`results/figures/r6/*.png`.** Each figure has a `.csv` of its plotted data.
6. **`shadow/results/w_fit.json`.** Shadow's isotonic queue-delay fit, now used by F1/F2. `results/data/r5/w_fit.json` is the older fit used by every other item.
7. **Code, only to verify a claim:**
   - `regretor/schemes/paper.py`: `_pathmin` (the reading, with `pm_leg_only`); `_apply_cap`, `_speedtest` and `_cap_weights` (the opt-in speed-test cap).
   - `regretor/experiments/r7.py`: the round-6 driver.
   - `r6.py`: round-5 helpers.
   - `regretor/sim.py`: the queue model.

## Round 6 in five lines

- **Q1:** leg-only timing adopted. Recovery after a drop in 10/10 fresh seeds, against 0/10 for the whole-path reading.
- **Q2:** probe recognition. An attacker who recognises ≥ 85 % of probes more than doubles its share; at 99 % it carries 60 % of middle traffic. Shadow measures recognisability at AUC 0.97–0.98.
- **Q3:** a speed-test capacity cap stops probe recognition but makes MirageFlow work (4.8 % → 38.7 %) and slows switching. Not adopted.
- **Q0:** under Shadow's w(ρ) fit, static excess rises about 4.4 pp. F1/F2 were rerun:
  - Ours: 5.9–8.1 % joint, against FlashFlow's 1.4 %.
  - Under change Ours is still best: switching 14.4 % vs 20.7–23.8 %; recovery in 9.6 min (old metric) while scanners never recover.
- **Caveat:** F4, F7, F8, F9 and Q1–Q3 still use the older r5 fit. They are not comparable to F1/F2.

## Open decisions (give a recommendation and the evidence for each)

1. **Probe recognition.** Is it fatal as framed? Which mitigation should be tested next, given that the cap trades it for MirageFlow?
2. **Static efficiency under Shadow's fit.**
   - Is the hypothesis right (w is flat from ρ = 0.3 to 0.8, so w⁻¹ amplifies noise)?
   - What diagnostic or design change could close the gap?
3. **Mixed fits.** Rerun F4, F7, F8, F9 and Q1–Q3 under Shadow's fit (about 1.5 h)?
4. **The paper's claim.** Does the defensible claim in `PAPER_OUTLINE.md` hold up? Propose wording.
5. **Next rounds.** The next Shadow run and the next simulation round, as concrete items, each with a pre-registered decision rule.

## Ground rules for proposed follow-ups

- Opt-in keys only; defaults bit-for-bit unchanged (D0).
- A fresh cache per round.
- Every rule pre-registered in `choices.json` before its run.
- Tuning seeds 1000–1002; report seeds 3000 and up.
- Joint excess first, then tails, then the old metric.
- The method is called "Ours".
- Don't edit `main.tex`.
- Baselines: FlashFlow (24 h; hourly staggered), PeerFlow, sbws (5-day), and Tor fixed weights.
