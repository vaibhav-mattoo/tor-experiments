# Paper outline, round 5 (Shadow-calibrated simulator; no prose)

All numbers are from `results/data/r5/` (report seeds from 3000; mean ± 95 % CI).
- **Version:** the frozen final version + the per-path-minimum reading (E = 6 h) + the Shadow-fitted queue model.
- **Supplementary:** a leg-only reading.
- **Baselines:** FlashFlow (24 h; hourly staggered), PeerFlow, Tor (sbws, 5-day averaging), Tor (fixed weights). CAR, PredicTor and CLAPS are not part of this round.
- **Guard sources:** FlashFlow, PeerFlow and sbws use their own guard weights; Tor (fixed weights) uses consensus guards.

## Claims and their support

| Claim | Evidence (round 5) | Status |
|---|---|---|
| Matches a central scanner on a static network | Ours 3.32–3.53 % joint vs FlashFlow 1.40–1.43 % (F1); leg-only 3.14 % | **NOT supported** under the Shadow-calibrated queue model (+1.7 to +2.1 pp, p < 0.001) |
| No latency tail | RTT > 25 s 0.00 % vs FlashFlow 0.12 %; p90 0.311 vs 0.302 s (+9.7 ms, p = 0.004) (F5) | Supported (tail); p90 slightly worse |
| Beats every scheme under change | Aligned switching 8.6 % joint vs FlashFlow 23.8 / 20.7 % (24 h / hourly), PeerFlow 67 %, Tor 89 % (F2); 12 h 15.1 vs 47.6 % (F3) | Supported |
| Recovers from a capacity drop | Specified reading: 0/10 seeds (old metric 16.6 % at 30–60 min). Leg-only: 10/10 in 14.8 min, 1.6 % (supplementary) | **Only with the leg-only reading** |
| Bounded capture | Accomplices' share 10.0–11.8 % vs 9.94 % capacity (F4) | Supported (share) |
| Theorem 6.4 / drift lemma | Thm 6.4 violated 10/10 (persistent, extreme β = 0.2), 5/5 (β = 0.3); drift-lemma step violations in every seed, even honest, with or without the floor term (F4) | **NOT supported** with the path-minimum reading |
| Robust to measurement attacks | Dropping and favour-new punished; selective DoS 5.4 % middle / 0 % exit; geo spoof 5.6 % (fair share); baseline inflation 3.8 %; MirageFlow 4.6 % vs 50.5 % FlashFlow (F7, F8) | Supported |
| Robust to probe recognition | Favour probes: a = 0.8 → 4.8 % (fair); **a = 0.95 → 39.9 % middle, 580 % joint excess** (F7). Shadow measures AUC 0.97–0.98 | **NOT supported**: the decisive open problem |
| Interval regret within the lemma bound | Regret ≤ bound in every interval, but the bias term dominates (≈ 2.6 per update, middle) (A1) | Bound holds trivially; the regret is large |
| Near-optimal equilibrium | Equilibrium gap 0.85–0.89 % static (frozen campaign: 0.09 %) (A1) | Weaker |
| Guard discovery = Tor | 3.60 vs 3.64 % (F6) | Supported |
| Cold start | Within 1 pp after 2.1 h; no relay stuck idle-looking (C7) | Supported |
| Scaling | 1,500 / 3,000 relays: 3.20 / 3.46 % vs FlashFlow 1.42 / 1.40 % (F10, 2 seeds) | Same static gap |

## Section outline

1. **Introduction.** The claims above that remain supported: dynamics, attack robustness, no tail. The static parity with FlashFlow claimed before no longer holds.
2. **Background.**
3. **Threat model.** Add probe recognition (favour probes) and baseline inflation.
4. **Design.**
   - 4.1 Population learning (unchanged).
   - 4.2 Cost estimates: per-path minimum with a coordinate cap, leg-only timing of middles, median-of-means, w⁻¹. Cite the Shadow findings for why coordinates were dropped.
   - 4.3 Aggregation (unchanged).
5. **Analysis.**
   - Theorem 6.4 and the drift lemma need assumptions the noisy reading violates; restate them or present them as conditional.
   - The bias term of the regret lemma dominates.
6. **Evaluation.**
   - 6.1 Method, including the Shadow calibration of the queue model (`fig_queue_model`).
   - 6.2 F1. 6.3 F5. 6.4 F2/F3.
   - 6.5 Supplementary leg-only drop.
   - 6.6 F4. 6.7 F7/F8. 6.8 F9. 6.9 F10. 6.10 A4. 6.11 C7.
7. **Discussion.** Probe recognition; Shadow vs simulator disagreements.

## Unsupported or contradicted claims

1. **Static parity with FlashFlow.**
2. **Recovery with the specified (whole-path) reading.**
3. **Theorem 6.4 and the drift lemma.**
4. **Robustness to an attacker who recognises 95 % of probes.**
5. **The simulator does not reproduce Shadow's finding that coordinate residuals are uninformative.**
   - F9: the coordinate reading does better in the simulator, 3.00 % static, recovering in 18 min.
   - So the simulator cannot justify the switch to the path minimum; that rests on Shadow.

## Known limitations

- **Favour probes (a ≥ 0.95)** capture about 40 % of traffic.
- **The static efficiency gap to FlashFlow** is about 2 pp.
- **Theory.** Drift lemma and Theorem 6.4 violated; regret dominated by bias.
- **Probe size.** It matters: ×10 raises static excess 3.3 → 7.1 % (R4, tuning seeds).
- **12-h drift:** 7.3 → 11.4 % old metric.
- **Guards.** Fixed guards prevent recovery on the joint metric for every scheme (R5). Only hourly re-draws plus moving weights (hourly FlashFlow) recover, after 143 min.
- **Simulator vs Shadow** disagree on the coordinate residual. The queue model was fitted to pooled bands that differ from the request's summary: 47 ms at saturation, not 30–35.
