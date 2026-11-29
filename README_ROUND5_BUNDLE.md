# Round 5 bundle: read this first

You are reviewing the evaluation of a Tor load-balancing scheme called **Ours**: relays are weighted from a committee's latency probes using online learning, instead of from bandwidth measurements. This round recalibrated the simulator to real tor and switched the load reading. **Your job is to make the decisions in §3**, using the evidence in this bundle. Report contradictions; do not tune toward the paper's claims.

## 1. What to read, in order

1. `AGENT_HANDOFF.md`: the top section, "ROUND 5", is the summary. It has the headline table, what changed, the attacks, the weaknesses, and the exact reading spec.
2. `results/data/r5/CAMPAIGN_REPORT.md`: every table, with the R3, R4, R5, diagnostic and supplementary reports appended.
3. `results/data/r5/R3_REPORT.md`, `R3X_DIAGNOSTIC.md`, `SUPPLEMENTARY_LEG_ONLY.md`: the reading decision and why it failed.
4. `results/data/r5/choices.json`: every pre-registered rule, written before its run, with the result.
5. `results/data/r5/DESIGN.md` and `PAPER_OUTLINE.md`: the current design and paper plan.
6. `results/figures/r5/*.png`: the figures. Each has a `.csv` of the plotted data.
7. For context:
   - `results/data/final2/`: the previous round under the old queue model (Ours 1.42 % vs FlashFlow 1.43 %).
   - `shadow/`: the Shadow (real-tor) findings that motivated this round. `DELTA_AGENT_PROMPT_4.md` is the current Shadow brief.
   - `shadow/results/s1/`: Shadow's raw fit and classifier data.
8. Code, only if you need to check a claim:
   - `regretor/schemes/paper.py`: `_pathmin` is the reading; the `pm_*` keys are its options.
   - `regretor/sim.py`: the Shadow queue model.
   - `regretor/experiments/r6.py`: the round-5 driver.
   - `regretor/schemes/measured.py`: the baselines.

## 2. The facts

Simulator: 654 relays, 10-s rounds. **Joint excess** is the gap to the joint guard/middle/exit optimum, and it is the primary metric. Report seeds are 3000+ (10 seeds); tuning seeds are 1000–1002.

The queue model is now fitted to Shadow: piecewise-linear w(ρ) = 5.4 / 11.1 / 13.5 / 47 ms at ρ = 0.13 / 0.48 / 0.75 / 1.0, plus backlog. FlashFlow's excess is bit-identical under it (R1), so cached baseline numbers were reused.

**The new reading, "pathmin":**
- the member keeps a per-path running minimum RTT in hourly buckets, which expire after E h;
- that minimum is capped at the predicted RTT × e^0.6;
- the queue estimate is q̂ = max(0, X − min);
- ρ̂ = w⁻¹(q̂).

| | Ours (spec, whole path) | Ours, leg-only (supplementary) | FlashFlow 24 h | FlashFlow hourly | Tor fixed weights |
|---|---|---|---|---|---|
| Static joint excess, σ = 0.67 | 3.53 % | 3.14 % | 1.43 % | 1.40 % | 58.4 % |
| Circuits with RTT > 25 s | 0 % | 0 % | 0.12 % | 0.07 % | 81 % |
| Hourly switching | 8.6 % | 8.1 % | 23.8 % | 20.7 % | 88.7 % |
| 30–60 min after the drop (old metric) | 16.6 % | 1.6 % | 47.6 % | 35.5 % | 46.1 % |
| Recovery after the drop | never (0/10) | 14.8 min (10/10) | never | never | – |
| Attacker middle share, favour-probes a = 0.95 (fair share 4.8 %) | 39.9 % | 40.6 % | – | – | – |
| Attacker middle share, favour-probes a = 0.8 | 4.8 % | 6.0 % | – | – | – |

**Results of each item:**
- **R3:** neither E arm passed the pre-registered rule. Both failed the 1 pp gap to FlashFlow and failed recovery, so the fallback chose E = 6 h. Removing the coordinate cap gives 370 % excess.
- **R3x diagnostic:** a middle's whole-path reading includes the fixed exit's queue, which swamps the middle's signal after a drop. Timing only the member→middle leg (an extend echo in tor) fixes recovery. This was not pre-registered, so it was run only as a supplementary on report seeds.
- **R4:** probes 10× larger raise static excess from 3.3 % to 7.1 %.
- **R5:** with guards fixed, no scheme recovers on the joint metric. Hourly guard re-draws let hourly FlashFlow recover in 143 min.
- **Theory:**
  - Theorem 6.4 is violated in all seeds under capture.
  - The drift lemma fails even in honest runs.
  - The regret bound holds, but its bias term dominates.
- **Contradiction with Shadow:** in the simulator's ablation the old coordinate reading does well (3.0 %, recovers in 18 min). Shadow found that coordinates carry no load signal in real tor. The simulator's geo-error model is more favourable than reality here.
- **Shadow measured probe recognisability at AUC 0.97–0.98,** so the a = 0.95 attack is the realistic case.

## 3. Decisions to make (give a recommendation and the evidence for each)

1. **Adopt leg-only timing (`pm_leg_only`) as the reading?** It was not pre-registered, but it fixes recovery and improves static excess. Is the evidence (10/10 report seeds) enough? Is an extend-echo leg timing implementable and unforgeable in real tor?
2. **Probe recognition (a = 0.95 → 40 % capture).** Is this fatal for the paper as framed? Candidate responses:
   - cover traffic, or probes indistinguishable by construction;
   - capping any relay's weight relative to its capacity estimate;
   - reframing the threat model;
   - telling Shadow to measure what recognisability looks like with mitigations.
   Choose the one to test next.
3. **The static gap to FlashFlow (about 2 pp).** Accept it and argue on switching, tails and recovery, or try to close it? If you would try, how?
4. **Theory.** Fix, weaken or drop Theorem 6.4 and the drift lemma, given the violations?
5. **What should the next Shadow run test, and what the next simulation round?** Write both as concrete items, each with a pre-registered decision rule.
6. **Does the paper's claim survive?** If not, what is the defensible claim?

## 4. Ground rules for any follow-up you propose

- opt-in keys only, defaults bit-for-bit unchanged;
- a fresh cache per round;
- every decision rule pre-registered in `choices.json` before its run;
- tuning seeds 1000–1002, report seeds 3000+;
- joint excess first, then tails, then the old metric;
- the method is called "Ours";
- `main.tex` is not to be edited;
- baselines: FlashFlow (24 h and hourly staggered), PeerFlow, sbws (5-day), and Tor fixed weights.
