# Paper outline, round 6 (no prose)

All numbers are from `results/data/r6/` (report seeds 3000–3009 unless stated; mean ± 95 % CI).

- **Version:** leg-only path-minimum reading (Q1), no capacity cap (Q3), everything else as round 5.
- **Queue model:**
  - F1 and F2 use Shadow's isotonic w(ρ) fit (Q0 rule).
  - Every other item uses the r5 fit.
  - **The two are not comparable** (`DESIGN.md`).
- **Baselines:**
  - FlashFlow (24 h; hourly staggered), PeerFlow, Tor (sbws, 5-day averaging) and Tor (fixed weights).
  - Their excess numbers are from cached runs, which don't depend on w; their latency is rerun with the Shadow fit.

## The defensible claim

> Ours gives up static efficiency (about 4.5–6.7 pp joint excess behind a central scanner, under Shadow's queue model) in exchange for:
> - fast adaptation: lower excess under hourly capacity switching (14.4 % vs 20.7–23.8 % for FlashFlow), and recovery from a 25 % capacity drop in about 10 min on the old metric, where no scanner recovers within 4 h;
> - no latency tail on a static network;
> - resistance to measurement inflation (MirageFlow 4.7 % vs 50.5 %);
> - a hard per-update bound on any coalition's influence (e^{0.25} per 2.5 min).
>
> It is **not** robust to relays that recognise probe circuits. A middle that recognises ≥ 85 % of probes more than doubles its share, and Shadow measures recognisability well above that (AUC 0.97–0.98). Unless probes are made indistinguishable, this is a precondition for deployment, not a corner case.

## Claims and their support

| Claim | Evidence (round 6) | Status |
|---|---|---|
| Matches a central scanner on a static network | Ours 5.93 / 6.15 / 8.08 % joint at σ = 0 / 0.25 / 0.67 vs FlashFlow 1.43 %, PeerFlow 1.10–4.37 % (F1, Shadow fit). At σ = 0, Tor fixed weights reach 2.88 % | **Contradicted.** The gap is +4.5 to +6.7 pp (p < 0.001); Ours beats Tor's weights only at σ ≥ 0.25 and sbws everywhere |
| No latency tail on a static network | RTT > 25 s: 0.00 % vs FlashFlow 0.12 % (p = 0.04); p90 0.324 vs 0.293 s (+30 ms, p < 0.001) at σ = 0.67 (F5) | Tail supported; median and p90 worse |
| Better under change | Aligned switching: 14.4 % joint vs FlashFlow 23.8 / 20.7 %, PeerFlow 67 %, sbws 83 %, Tor 89 % (F2) | Supported. Tail under switching: 8.7 % of circuits > 25 s, vs FlashFlow 31.8 % |
| Recovers from a capacity drop | Old metric: 9.6 min, 10/10 seeds, 2.7 % at 30–60 min; FlashFlow 0/10 (47.6 %). Joint metric: 2/10 seeds (13.4 %) (F2) | **Supported on the old metric only**; with fixed guards no scheme recovers on the joint metric (R5) |
| Bounded capture | Accomplices 10.2 / 10.3 / 10.8 % vs 9.94 % capacity (persistent, extreme β = 0.2 / 0.3) (F4, r5 fit) | Supported |
| Per-update influence bound | 0 of 61,440 logged updates move a relay by more than e^{±0.25} (tab_t_bounds) | Supported (by construction) |
| Robust to measurement attacks | Dropping and favour-new punished; selective DoS 5.7 % middle / 0 % exit; geo spoof 5.1 %; baseline inflation 2.9 % (F7, r5 fit); MirageFlow 4.7 % vs FlashFlow 50.5 %, sbws 46.2 % (F8) | Supported |
| Robust to probe recognition | a\* = 0.85 (Q2). a = 0.95: 40.6 / 44.4 % middle / exit, 470 % joint excess; a = 0.99: 60 / 52 % (F7, Q2) | **Contradicted** |
| A speed-test cap fixes probe recognition | θ_cap = 0.25: a = 0.99 → 6.9 %. But MirageFlow 4.8 → 38.7 %, MirageFlow + favour probes ≈ 48 %, switching 10 → 15 %, recovery 15 → 28 min (Q3) | **Not adopted**; trades one attack for another |
| Interval regret within the lemma bound | Holds in every interval; the bias term dominates (≈ 2.6 per update) (A1) | Holds trivially |
| Cold start | Within 1 pp after 1.1–1.3 h; 4 / 38 stuck idle-looking relay-hours at σ = 0 / 0.67 (C7, Shadow fit) | Supported, with a few stuck relays at σ = 0.67 |
| Theorem 6.4 / drift lemma | Dropped (`DESIGN.md`) | Removed from the paper |

## Section outline

1. **Introduction.** The claim above: adaptivity, tail and inflation resistance, at a static cost. Probe recognition is stated up front as the open requirement.
2. **Background.** Scanners (sbws, FlashFlow), PeerFlow, MirageFlow.
3. **Threat model.**
   - Capture of committee seats.
   - Measurement inflation (MirageFlow).
   - Probe recognition (favour probes) **as an explicit assumption**: probes are indistinguishable, or the attacker's catch rate is below a\*.
4. **Design.**
   - 4.1 Population learning, with the validity rule as the influence bound.
   - 4.2 Cost estimates: per-path minimum, leg-only timing, median-of-means, w⁻¹ of the Shadow-fitted queue model.
   - 4.3 Aggregation: sortition, coverage, readers-only median, share floor.
5. **Analysis.**
   - The per-update movement bound, stated as a proposition with a one-line proof.
   - The regret-of-the-reference lemma, with the bias term discussed honestly.
   - No equilibrium theorem.
6. **Evaluation.**
   - 6.1 Method: the simulator, the Shadow calibration (`fig_queue_model`) and the mixed-fit caveat.
   - 6.2 F1 static, 6.3 F5 tails, 6.4 F2 switching and drop.
   - 6.5 F4 capture, 6.6 F7/F8 attacks, 6.7 Q2 probe-recognition threshold (`fig_favour_probes`), 6.8 Q3 cap trade-off.
   - 6.9 F9 ablation, 6.10 costs (A4, speed-test traffic), 6.11 cold start (C7).
7. **Discussion.**
   - Probe indistinguishability as the deployment precondition.
   - Combining with a scanner: a cap trades probe recognition for MirageFlow.
   - Simulator vs Shadow disagreements.

## Known limitations

- **Probe recognition** (a\* = 0.85) against measured recognisability (AUC 0.97–0.98). No mitigation tested survives MirageFlow.
- **Static efficiency** is 4.5–6.7 pp behind FlashFlow under Shadow's queue model, and worse than Tor's fixed weights when the consensus is accurate (σ = 0). The likely cause is that Shadow's w(ρ) is flat between ρ = 0.3 and 0.8, so readings say little about load in that range. This is a hypothesis; it has not been tested.
- **Mixed queue models.** F4, F7, F8, F9 and Q1–Q3 were run with the r5 fit. Before the paper, they should be rerun under Shadow's fit.
- **Joint-metric recovery** after a drop happens in only 2/10 seeds, because guards are fixed in the measurement phase (R5).
- **Tail under switching and drop.** Ours has 8.7 % and 26 % of circuits above 25 s. That is less than every baseline, but far from zero.
- **The simulator contradicts Shadow on coordinates.** In the F9 ablation (r5 fit), the coordinate reading is as good as the path minimum (3.00 vs 3.16 %), so the switch to the path minimum rests on Shadow alone.
- **Theory.** Only the per-update bound and a loose regret lemma remain; there is no efficiency or equilibrium guarantee.
