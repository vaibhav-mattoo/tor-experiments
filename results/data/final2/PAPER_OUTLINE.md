# Paper outline around the final design (no prose)

Numbers are from `results/data/final2/` (report seeds 3000–3009 unless stated). Mean ± 95 % CI.
- "joint" = excess over the joint optimum (guard, middle and exit loads all optimised).
- Ours is measured after a 6-h guard warm-up; baselines are measured in standard runs.
- Guard source in every table: FlashFlow, PeerFlow and sbws draw guards from their own weights; CAR, PredicTor, CLAPS and Tor fixed weights use consensus guards (they have no weights of their own).

## 1 Introduction
- **Problem.** Tor weights come from a scanner; mismatch between weight and capacity overloads relays.
  - Evidence: Tor fixed weights reach 58.4 ± 5.4 % joint excess at σ = 0.67 and 81 % of circuits above 25 s (F1, `tab_f1_efficiency.csv`).
- **Claim.** Relays learning from probes, with no central measurement, match the best central scanner on a static network and beat every scheme under change.
  - F1: Ours 1.39–1.42 % joint at every σ vs FlashFlow 1.43 %.
  - F2: switching 5.0 vs 9.2 %; after a drop 11.9 vs 62.1 % joint (2.4 vs 47.6 % old metric).
- **Contributions:** three design parts (§4), the evaluation (§6), and costs (§6.8).

## 2 Background
- Tor path selection and bandwidth weights. Measurement systems: sbws, FlashFlow, PeerFlow. Attacks on measurement: MirageFlow.
- Congestion-aware path selection: CAR, PredicTor, CLAPS. No-regret routing.

## 3 Threat model and goals
- Adversary controls relays (5–10 % of capacity) and a fraction β ≤ 0.3 of the choosers.
  - Attacks: dropping, selective DoS, favouring new circuits, geo spoofing, co-located clusters (MirageFlow), dishonest proposals.
- **Goals:** efficiency (joint excess, latency tail), robustness of the learned reference, no central trust, low overhead, and no new guard-discovery channel.

## 4 Design (three parts; `DESIGN.md`)
- **4.1 No-regret population learning.**
  - The shared reference per position; the one-step proportional update, η = 1.
  - The step limit θ_p = 0.25 and the validity rule.
  - The guard position: averaged middle reference; rotation.
- **4.2 Unforgeable cost estimates.**
  - Probes indistinguishable from client circuits; lifetime timing; geo-correction.
  - Median-of-means: k = 8 slots, residuals averaged before the log.
- **4.3 Decentralised robust aggregation.**
  - Secret sortition committee: 100 seats; coverage r = 15.
  - Readers-only median; agreement by interactive consistency.
- 4.4 Parameters (three tables in `DESIGN.md`).

## 5 Analysis
- **5.1 Bounded influence per update.**
  - A proposal moves a share by at most e^{θ_p}; the validity rule bounds the reference likewise.
  - Evidence: the largest single-update change is log 0.25 in the final version vs 7.8 with no band (F9).
- **5.2 Drift lemma and cumulative capture (Theorem 6.4 restated).**
  - Evidence: Theorem 6.4 is violated in 0/10 seeds for every strategy, including extreme β = 0.3 (F4, `tab_f4_capture.csv`).
  - The drift lemma has no per-step violation (F4).
- **5.3 Probes under favour-new.**
  - Median-of-means bias bound. Evidence: attacker middle share 4.8 / 4.9 / 5.8 % at f = 0.2 / 0.5 / 0.8 against 4.9 % capacity (F7).
  - Implied-loss bias for the attacker's relays: −0.01 / −0.02 / −0.12 (A2).
- **5.4 Convergence and regret (empirical; a proof is open).**
  - Equilibrium gap Ψ − Ψ* after the warm-up: 0.09 % of |Ψ*| static; utilisation CV 0.09 (A1).
  - After a drop, the gap goes from 0.09 to 0.17 % and is within 5 % of its final value after 75 min.
  - Interval regret against the best fixed relay with ≥ 0.01 % of capacity: 0.21 per update static (middle), 0.13 (exit).
  - Under hourly switching it falls with the interval: 1.29 (1 h) → 1.04 (3 h) → 0.77 (12 h).
  - **It does not vanish.** The best fixed relay in hindsight cannot absorb the population's traffic, so it is not a meaningful target in a congestion game. Present the equilibrium gap as the main evidence and regret as secondary.
  - Ψ does not fall at every update (round-3 D5).
- **5.5 Guard discovery.** The hop choice does not depend on the guard; guessing equals Tor's (3.60 vs 3.64 %, F6).

## 6 Evaluation
- **6.1 Method.**
  - The simulator: rounds, queueing, consensus subset, 654 relays.
  - The joint-optimum metric; the guard emulation; the seed protocol (pre-registered rules in `choices.json`).
- **6.2 Efficiency vs consensus error** (`fig_efficiency`, `tab_f1_efficiency`).
  - Ours 1.39 ± 0.01 → 1.42 ± 0.01 % joint from σ = 0 to 0.67.
  - FlashFlow 1.43 %. PeerFlow 1.10 → 4.37 %. sbws (5-day) 7.2 → 33 %. Tor 2.9 → 58 %.
- **6.3 Latency tail** (`fig_rtt_cdf`, `tab_f5_rtt`).
  - p90 0.362 vs 0.386 s for FlashFlow (−24 ms, p < 0.001).
  - RTT > 25 s: 0.00 vs 0.12 % (p = 0.04).
- **6.4 Dynamics** (`fig_drop`, `tab_f2_dynamics`; `fig_long`, `tab_f3_12h`).
  - Switching: 5.0 vs 9.2 % joint.
  - Drop: old metric 2.4 vs 47.6 %; recovery 47 min (10/10 seeds) vs never.
  - 12 h of hourly switching: 3.8 → 6.8 % old metric (13.7 % joint at hours 9–12) vs FlashFlow 12 → 47 %.
- **6.5 Robustness to dishonest choosers** (`fig_capture`, `tab_f4_capture`).
  - Accomplices' share at β = 0.2: 10.4 (persistent) / 11.1 (bait-and-switch) / 10.7 (extreme), against 9.94 % capacity.
  - β = 0.3: 11.2 %, honest-majority failures in 0.36 % of updates.
- **6.6 Gaming** (`fig_gaming`, `tab_f7_gaming`).
  - Dropping is punished: φ = 0.2 gives the attacker a 1.4 % middle share.
  - Selective DoS: 5.5 % middle, 0 % exit.
  - Favour-new: held up to f = 0.8 (5.8 %).
  - Geo spoof +50 ms: 6.2 % (1.26× fair share).
- **6.7 MirageFlow** (`fig_mirageflow`, `tab_f8_mirageflow`).
  - Ours 4.9 % at n = 5 and 20 (= capacity), against FlashFlow 20 / 51 % and sbws 18 / 46 %.
- **6.8 Ablation** (`fig_ablation`, `tab_f9_ablation`). Static joint, removing one piece at a time:
  - −geo-correction 21.9 %;
  - −band 3.1 % (and capture 12.0 %);
  - −committee-only probing 2.9 %;
  - −coverage 2.2 %;
  - −log-utilisation 1.7 % (never recovers after the drop);
  - −median-of-means 1.09 % (cheaper, but favour-new is open; round 3 D2).
- **6.9 Scaling** (`tab_f10_scaling`). 1,500 and 3,000 relays: 1.34 / 1.23 % joint static; recovery 3/3.
- **6.10 Overhead and agreement cost** (`tab_a4_costs`).
  - Probes 0.19 % of real traffic.
  - About 304 KB/s sent per member; 9.5 KB/s received per relay on average.
  - Agreement about 41 KB/s per member; 4.9 s against a 150-s period.
- **6.11 Probe detectability** (`tab_a3_probe_volume`, `tab_a4_costs`).
  - Real network: probe bytes / client bytes per (guard member, middle relay) pair per period are 0.024 at the median member (by seats), but **2.8 for the smallest seat-decile members**.
  - In the simulator (scaled population): 4.7 at the median, 200 at the smallest decile.

## 7 Related work; 8 Discussion (limitations); 9 Conclusion

## Claims with no or weak support
1. **A no-regret theorem for the population update.** Not supported: interval regret against the best fixed relay stays at about 0.2 per update static and about 0.8 over 12 h of switching (A1). Only the equilibrium gap (0.09 %) supports "near-optimal". A proof is open (bounded-step proportional response).
2. **`thm:probes` for median-of-means.** Empirical only (F7, A2).
3. **"Probes are indistinguishable from client circuits."** Not tested in the simulator. It is Shadow priority 1, and A3 suggests per-pair probe volume is comparable to or larger than client volume.
4. **Real-tor behaviour:** delay reflects load under congestion control; whether the scheduler favours new circuits. Shadow priorities 2 and 3.
5. **Agreement cost.** Analytic with an assumed protocol (Bracha-style reliable broadcast); not implemented.

## Known limitations
- **Geo spoofing:** 1.26× fair share at +50 ms (F7). Not fixed.
- **12-h drift under capacity switching:** 3.8 → 6.8 % old metric over 12 h. Coverage halves the starved relays but does not remove the drift (P2, F3).
- **Guard load after a drop.** Joint excess after the drop is 11.9 % because guards stay on relays whose capacity fell until rotation. The old metric is 2.4 %.
- **Recovery after the drop is 47 min**, slower than round 3's 23 min. The ablation shows coverage (38 min without) and median-of-means (52 min with k = 1) both matter.
- **The guard rule depends on rotation.** With guards drawn once from a reference learned around consensus guards, about 12 % of circuits exceed 25 s (round 3 D1). The P1 learner failed at σ = 0.67.
- **Probe volume per pair can identify small committee members.** For the smallest seat-decile members, probes carry 2.8× their client bytes per (member, relay) pair on the real network (A4). This needs the Shadow classifier, and possibly probe padding or a member-size floor.
- **Simulator abstraction.** Round-based fluid queues and idealised baselines. FlashFlow re-measures all relays every 24 h at once, which is optimistic statically and pessimistic under change. Shadow validation is pending.
- **k = 8** was a user decision over the pre-registered 0.2 pp rule (k = 2).
