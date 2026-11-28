# Experimental setup: how the three test beds were built and run

This document describes **how** Balance-RegreTor was evaluated, not what was found (for results see
`RESULTS_STANDALONE.md`, `RESULTS_SIMPLIFIED_V2.md` and `results/figures/essential/SUMMARY.md`).
It is written so that someone without the repository can understand the setup and write the next task
for an agent that does have it; §6 lists what such a task should specify. Last updated 2026-11-25
(state of branch `regretor-sim`). There are three test beds:

| | A. Tor simulator | B. Mixnet simulator | C. Shadow (real tor) |
|---|---|---|---|
| what it is | our own round-based Python simulator of Tor path selection | our own 3-layer stratified mixnet simulator | the Shadow discrete-event simulator running unmodified tor binaries |
| network | 654-relay stratified sample of the real 2 Oct 2026 Tor network (300-relay sample for development) | Nym (80 nodes/layer) and RIPE Atlas (200/layer) latency data from the OptiMix artifact | 0.5–1 % tornettools network from September 2026 Tor data (46–95 relays) |
| where it ran | 12-core laptop | 12-core laptop | NCSA Delta (Slurm, 32 cores/job) |
| scale of the campaign | ≈ 1 750 runs + 147 for v2 + 105 ablation runs + ≈ 1 200 paper runs (§7) | ≈ 2 600 runs + 126 for v2 + 24 paper runs | 6 paired runs + ≈ 10 setup runs (probe runs pending, §7) |
| code | `regretor/` | `regretor/mixnet/`, `latency_aware/` | `shadow/` (branch `shadow-delta`, merged into `master`) |

All three use **the same algorithm code**: the learners (`regretor/learners.py`) and the band functions
(`regretor/band.py`: squeeze, KL projection, median reference) are imported unchanged by the mixnet
simulator and by the Shadow sidecars. Differences between test beds therefore come from the environment,
not from re-implementations of the scheme.

---

## 0. Conventions shared by all experiments

* **Seeds.** Reported numbers use seeds 0–4 (main campaign) or 2000–2002 (v2 campaign). Tuning
  (η-scale and window w only) used seeds 1000–1002 and was never mixed with report seeds. Shadow used
  seeds 1–3 (sidecar seeds and Shadow seeds).
* **Common random numbers.** In the simulators every random process (capacity changes, background
  load, client churn, directory noise, adversary sets) draws from a stream keyed only by
  `(seed, purpose[, hour])` (`env.rng_for`). It is consumed identically whatever the scheme does, so
  all schemes in a comparison see exactly the same network, the same capacity trace and the same clients.
* **Statistics.** Mean over seeds with a 95 % Student-t confidence interval (`metrics.mean_ci`).
* **Configuration.** Every simulator run is a nested dict (defaults in `regretor/config.py`) plus
  overrides from a YAML file in `regretor/configs/`. New options added later are read with `.get()`
  defaults, so adding them never changes old configurations or their results.
* **Caching and parallelism.** Runs are executed in a fork-based process pool (one process per run,
  `OMP_NUM_THREADS=1`) and cached on disk as pickles keyed by a hash of the full config
  (`results/cache/`). Workers import the simulator before forking, so editing code during a campaign
  cannot mix code versions. Caveat: the cache key is the config only, so the cache must be cleared after
  any code change that alters behaviour.
* **Outputs.** Every figure is saved as PNG and PDF in `results/figures/` with a CSV of the plotted
  numbers in `results/data/`.

---

## 1. Test bed A: the round-based Tor simulator

### 1.1 Data pipeline (`regretor/data.py`)

| input | source | used for |
|---|---|---|
| consensus `2026-10-02-12-00-00` | CollecTor, parsed with `stem` | relay fingerprints, flags (Guard, Exit without BadExit), consensus weights, IPs |
| Onionoo `details` (running relays) | onionoo.torproject.org | observed and advertised bandwidth (taken from server descriptors), AS, country |
| DB-IP City Lite (Oct 2026, CC-BY) | db-ip.com | relay IPv4 → latitude/longitude (Onionoo no longer publishes coordinates) |
| `userstats-relay-country.csv`, Aug–Sep 2026 | Tor Metrics | mean users per country → client location distribution |
| country centroids | Google DSPL | client and destination coordinates |

The join yields 9 357 running relays (`regretor/data/network.csv`, committed without IP addresses) and a
per-country client table. Tor position weights (Wgg, Wmg, Wee, …) are computed by the **original CLAPS
repository's `bandwidth_weights.py`**, imported unchanged; recomputing them from the consensus totals
reproduces the published consensus (Wgg 0.669 vs 0.670 in the real consensus, case "E scarce").

**Network sample.** `stratified_sample` keeps the flag mix and bandwidth distribution (tornettools style):
relays are split by flag class (Guard-only, Exit-only, Guard+Exit, neither), sorted by bandwidth, cut
into equal-count bins and one relay is drawn per bin. 7 % → **654 relays (360 Guard, 214 Exit)**, the
"scaled" network used for every reported Tor figure; 300 relays for the "small" network (Phase 1, tuning,
smoke tests). A full 9.4 k-relay network is supported but was not run (memory and time).

**True capacity vs consensus weight** (the most consequential modelling choice):
* default: true capacity ∝ **observed bandwidth**, consensus weight = the **real** consensus weight
  (rescaled). Their capacity-weighted log-mismatch is σ ≈ 0.67, i.e. the real-world measurement error;
* `network.capacity_source: consensus`: true capacity = consensus weight (an "accurate consensus" world
  with a very heavy tail of near-zero-capacity relays);
* `directory.mismatch_sigma: σ` (added for v2): consensus = true capacity × a persistent per-relay
  log-normal error with standard deviation σ; σ = 0 is an accurate consensus, 0.67 matches the real one.

The capacity scale is chosen so that the network-wide utilisation equals a target ρ̄ (0.7 by default;
0.5 and 0.85 also run): Σ capacity = 3 × clients × rate / (ρ̄ − background fraction).

### 1.2 Simulation model (`regretor/env.py`, `regretor/sim.py`)

* **Rounds** of Δ = 10 s. Each active client sends one message per round along a freshly chosen chain
  guard → middle → exit. A "message" is a client's traffic for one round.
* **Clients.** 20 000 (scaled) or 5 000 (small). Each has a country (drawn from Tor userstats), a
  destination (50 % in its own country, otherwise a hosting country weighted by relay capacity), and a
  **persistent guard** chosen like Tor (guard position weights × consensus weight; common random number
  per client so every scheme gives a client the same guard, except CLAPS-CR, which chooses guards per
  location). Optional churn (each round a client leaves with probability p and is replaced) and diurnal
  activity by local time zone.
* **Capacity processes** (all offset from the hourly consensus refresh where relevant):
  static; random drops (×0.2 for exponential durations); piecewise switches every H_change (30 % of
  relays redraw a log-normal multiplier, `switch_phase` = 97 rounds); AS-wide outages; a single step
  (25 % of capacity drops to ×0.2); and attacker capacity schedules (bait-and-switch, on/off).
* **Background load** (optional) as a fraction of capacity with noise.
* **Directory.** Every hour (360 rounds) the "consensus" is re-measured: consensus weight × current
  capacity multiplier × 15 % log-normal noise (and × f for capacity-inflating attackers). Vanilla and
  CLAPS see only this lagged, noisy view.
* **Load and queues.** Per relay per round: load y = guard + middle + exit arrivals + background +
  dummies (padding, probes, audits, each worth `dummy_size` = 0.01 message by default). Fullness ρ = y/c.
  Excess load carries over as a FIFO backlog; backlog above 3 rounds of capacity is dropped.
* **Readings** given to learners: clip(ρ_read + N(0, ξ²), 0, 1) with ρ_read = (backlog + arrivals)/capacity,
  ξ = 0.05. An "internal buffering" attacker's readings are forced to 0.1.
* **Latency** per message: great-circle propagation (distance / (2/3 c) × 1.6 + 2 ms per hop) for
  client→guard→middle→exit→destination, plus per-hop queueing 10 ms/(1 − ρ) (capped at ρ = 0.99) plus the
  backlog wait. Latencies are accumulated in log-spaced histograms (global and per top-15 country).
* **Sampling.** Chains are sampled exactly per message with a vectorised inverse-CDF over stacked
  per-chooser distributions (`regretor/sampling.py`), so the messages that create load are the same
  messages whose latency is measured.

### 1.3 The optimum and the metrics (`regretor/waterfill.py`, `regretor/metrics.py`)

* **Social cost** F = Σ_u y_u²/c_u. **Optimum F\*** is recomputed exactly every round by **water-filling**:
  guard and background loads are fixed; N middle messages may go to any relay, N exit messages only to
  Exit relays; within a pool every relay that receives pool traffic ends at the same fullness. The level
  is found by bisection and then solved exactly on the active set; the two pools get separate levels
  (exits are scarcer) and merge into one when the exit level would be lower. Validated against a generic
  QP solver (`tests/test_waterfill.py`). Dummies are excluded from F\*, so they count against the schemes.
* **Excess** = F/F\* − 1 (reported as the mean over the second half, or last 75 %, of a run).
* Other metrics: capacity-weighted fullness spread and CDFs; per-hop slowdown; latency percentiles;
  backlog and drops; dummies per chooser per round; band ratios σ/π̄ of every list clients used;
  exit-usage entropy; probability that guard and exit are both adversarial; attacker share of selections;
  interval regret computed offline from logged lists and true losses; location leakage (plug-in mutual
  information with Miller–Madow and label-shuffle bias correction, estimated from fresh i.i.d. probe clients
  because persistent guards make per-message samples dependent).

### 1.4 Schemes and how each is implemented

| scheme | file | implementation |
|---|---|---|
| **Vanilla Tor** | `schemes/base.py` `Vanilla` | middle ∝ consensus weight × Tor middle position weight, exit ∝ × exit position weight, from the hourly directory |
| **Lag-oracle** | `base.py` `LagOracle` | once per hour, the exact water-filling allocation for the *true* capacities at that moment; isolates lag from measurement error |
| **Oracle** | `base.py` `Oracle` | water-filling with the current true capacities, every round (lower bound) |
| **Uniform** | `base.py` `Uniform` | uniform over eligible relays (sanity check) |
| **CLAPS-CR / CLAPS-DeNASA-GE** (CCS 2020) | `schemes/claps.py`, LP in `baselines/claps/claps_lp.py` | the repository's `weights_optimization.py` constraint set rebuilt as a sparse LP and solved hourly with HiGHS: per-location guard weights R_l minimising a user-weighted great-circle distance penalty, Σ_j R_l(j) = G·Wgg, aggregate L(j) ≤ BW_j, θ_CLAPS = 5 cap on R relative to vanilla, no-worse-than-vanilla per location; guards' leftover bandwidth becomes their middle weight; GE adds a per-location exit LP. Client locations clustered into the top 29 countries + "other". Two repository bugs worked around: swapped E/D arguments to `recompute_bwweights` in one path, and an inconsistent right-hand side of the vanilla constraint |
| **Thesis RegreTor (B2)** | `schemes/thesis.py` | per-relay Exp3 on clients' normalised end-to-end latency, attributed c/L per stage, importance-weighted, summed over blocks of τ = 30 rounds (aggregate-only reporting; clients that churn mid-block never report), exploration floor γ̃ = min(½, (K L² ln K / T)^{1/(L+1)}) decaying with plays. Known deviation: its "ε-education" was implemented as mixing toward consensus weights; Hou (MobiHoc'24) defines it as a uniform-choice mode |
| **Balance-RegreTor (original)** | `schemes/regretor.py` `RegreTor` + `Pool` | see below |
| **Balance-RegreTor v2** | same class, scheme name `regretor_v2` (`schemes/__init__.py` `V2_DEFAULTS`) | see below |

**Balance-RegreTor in the simulator.** Two `Pool`s: every guard is a chooser over all relays (middles),
and every relay is a chooser over Exit relays. Each pool holds, as matrices (choosers × successors):
* a learner (`learners.py`): `Hedge` (anytime η), `FixedShare` (constant η, α = 1/64), or
  `StronglyAdaptive` (Fixed-Share experts on geometric covering intervals combined by the CBCE
  coin-betting meta-learner), all vectorised over choosers. The η-scale (2) was tuned on tuning seeds;
* the published lists π (learner output; Byzantine choosers' rows overwritten with lists skewed to
  colluders);
* the reference π̄: coordinate-wise median of all posted lists (optionally including poisoned lists),
  refreshed hourly, every `ref_period` rounds (v2: 30 = 5 min), or "sampled" (median of r random lists,
  refreshed every window; clients are assigned one of several sampled references per window);
* the client-side squeeze (literal clip-and-renormalise to a fixed point, `band.squeeze`) and the
  learner-side **KL projection** onto the band after every update (`band.kl_project`: σ = clip(λπ, lo, hi)
  with λ found by safeguarded Newton). Without this projection the lists drifted outside the band and
  the median reference degenerated;
* feedback per window of w rounds: real readings for successors the chooser's messages reached, plus
  one padding dummy at the window's end to every successor not reached (`real_plus_padding`, the main
  mode); alternatives `probe_uniform`, `probe_sqrt`, `real_only_iw` (importance-weighted real traffic),
  and `pooled` (median of readings across choosers);
* audits: with probability a per successor per window, n = 3 dummies through the successor to random
  relays measure its true fullness; if they disagree with its readings by more than 0.3, the audit value
  overrides the readings for 10 windows. Audit dummies count as load;
* location extensions (original only): a client-side tilt toward low-latency relays inside
  [e^−θ_loc, e^θ_loc], or best-of-k chain timing.

v2 changes, each an opt-in option so the original code path is unchanged (verified bit-for-bit against
the pre-change code): Fixed-Share mixing toward π̄ (`fs_mix_to_ref`), no 2 % uniform mix in the initial
reference, an asymmetric band with a minimum-share cutoff (`band.band_bounds`: floor 0 and no padding for
successors with π̄ < 2.5·10⁻⁵, with a 5 % resurrection probe and the median reading of observed successors
filling in), a 5-minute reference, one (latest) reading per successor per window, and w = 30 rounds.
The full v2 option set is `V2_DEFAULTS` in `regretor/schemes/__init__.py`; any key can be overridden per
run with `cfg["regretor_v2"] = {...}`.

**Ablation options** (added for the leave-one-out figures, all opt-in, read with `.get()`, defaults keep
the behaviour above; verified bit-for-bit on three fixed-seed runs and with `make test`):

| option | default | effect when changed |
|---|---|---|
| `feedback` | `real_plus_padding` | `real_only_iw` (no dummies) or `probe_uniform` (uniform probes) instead of padding |
| `learner_projection` | true | false: learners run without the KL projection onto the band |
| `client_squeeze` | true | false: clients sample the posted list directly (no band enforcement) |
| `fs_alpha` | none (= 1/fs_horizon) | Fixed-Share share rate α; 0 turns mixing toward the reference off |
| `min_share_cutoff`, `padding_cutoff` | 2.5·10⁻⁵, true | 0 and false: every successor gets a band floor and padding |
| `ref_period` | 30 rounds | 360 = hourly reference |
| `audit_rate` | 0 | probability a per successor per window |

Each window record (`out["window"]`) also logs `max_abslog_band_pi` and `max_abslog_band_sigma`: the largest
|log(list/π̄)| over honest lists used that window, for posted lists π and for clients' squeezed lists σ.

### 1.5 Adversaries (`env.py`, `schemes/regretor.py`)

A colluding set A is drawn per flag class until it holds a target fraction of each class's capacity.
Implemented attacks: Byzantine choosers (lists skewed to A; optionally A's own relays), equivocation
(evaluated analytically from the final lists), bait-and-switch and on/off capacity, internal buffering
(fake "empty" readings), capacity inflation (consensus weight = f × true capacity), Byzantine clients
(extra load; poisoned reports against B2), Sybil splitting, and reference poisoning (dishonest lists in
the median).

### 1.6 How the campaigns were run

* **Phase 1** (small network, 5 seeds): fig01/02, 03, 06, 09, 17 to validate the pipeline.
* **Phase 2** (scaled network, 5 seeds, `run_phase2*.sh`, ≈ 9 h on the laptop with 10 workers): fig01–06,
  09–25, 30, the capacity-source variant and the dummy-size sensitivity; fig07, 08, 26–28, the full
  sensitivity grid and the full-network run were cut for time. fig04/05 and fig22 were re-run with phase
  offsets after we found that capacity switches and attack stalls coincided with the hourly consensus
  refresh (giving lagged schemes zero lag).
* **v2 campaign** (`python -m regretor.experiments.v2`, seeds 2000–2002, 12.4 min with 11 workers): 147 Tor
  runs (consensus-error sweep with 5 conditions; capacity switches every 10 min and 1 h; step change with
  three reference variants; internal buffering with audit rates 0/0.05/0.2; bait-and-switch with matched
  no-attack runs for damage) plus the 126 mixnet runs of §2.4. Horizons 3–4 h (bait-and-switch 3.5 h).
* **Leave-one-out ablations** (`python -m regretor.experiments.essential --jobs 11`, 2026-10-23): 105 runs,
  44 s wall in total. 300 relays / 5 000 clients (chosen to fit a 5-minute budget), 2 h (720 rounds), metrics
  over the second half, seeds 2000–2002. Six figures F1–F6, each removing one step of v2: net effect
  across consensus-error conditions; feedback mode under hourly switches; in-learner projection and client
  squeeze (with 20 % Byzantine choosers); min-share cutoff × mix-back with consensus-as-capacity; hourly vs
  5-min reference after a step at 37 min; audits against internal buffering. Cache `results/cache_essential/`,
  figures `results/figures/essential/` (with `SUMMARY.md`), CSVs `results/data/essential/`. Two
  expected effects did not appear at this size and horizon (projection off did not raise excess within
  2 h; removing the cutoff did not push excess above vanilla); a 654-relay, longer rerun is still open.
* **Run cost**, measured per round with 11 runs in parallel on the 12-core laptop (setup < 0.5 s per run):

  | scheme | 654 relays, 20 k clients | 300 relays, 5 k clients |
  |---|---|---|
  | vanilla | 0.012 s | 0.002 s |
  | oracle | 0.013 s | 0.006 s |
  | original Balance-RegreTor | 0.07 s (up to 0.1 s on long runs) | 0.015 s |
  | v2 | 0.028 s | 0.0085 s |
  | v2 without projection | 0.032 s | 0.009 s |

  So a 2-hour (720-round) v2 run costs ≈ 20 s at 654 relays and ≈ 6 s at 300; a 6-hour original run
  3.5–6 min. Divide the sum of core-seconds by ≈ 11 for wall time.

### 1.7 Tests (`regretor/tests/`, 28 tests, `make test`)

Water-filling vs a QP solver; band and squeeze bounds (Lemma 2, Prop. 8(iii)); KL projection KKT
conditions; strongly adaptive regret ≲ √(|I| log T) on piecewise-stationary losses vs linear for Hedge;
theory identities on simulator states (Lemma 1, Lemma B, the exact cost identity) to machine precision;
CLAPS LP consistency (θ constraint, load factors, positional totals, no-worse-than-vanilla); ported
mixnet routing functions vs verbatim upstream code.

---

## 2. Test bed B: the mixnet simulator

### 2.1 Baselines from the OptiMix artifact (NDSS 2026)

`regretor/baselines/optimix/fetch.sh` clones `github.com/OptiMixnet/OptiMix` at commit `5a1eba2` (MIT
licence; not vendored). Its routing functions were **ported** into `regretor/mixnet/optimix_routing.py`
(vectorised, same semantics) and tested against verbatim copies of the upstream code, including LARMix's
greedy balancing against the actual upstream module:

| method | upstream function | idea |
|---|---|---|
| OptiMix GWR / GPR / SSR | `Carmix.EXP` / `GPR` / `LAS` | per-row latency-weighted next-hop distribution with trade-off τ (τ = 1 uniform) |
| OptiMix LBA | `Balance_E` | Sinkhorn-style row/column normalisation toward equal load per node |
| OptiMix CRG | `Carmix.Noise` | cover routing: mix each row toward its maximum by θ |
| LARMix | `LARMIX` + `Balanced_Layers` | rank-based latency weighting, then greedy column balancing |
| LAMP-SC | `LAMP_SC` | route only within a latency radius r of the centre node |

We did **not** use the artifact's data pipeline or its published table: its loader takes latencies and
node coordinates/capacities from different nodes, its LARMix arrangement composes two permutations in the
wrong order, nothing is seeded, and the code generating its main results table contains hard-coded values
and adjustments to measured numbers. Only the routing functions are reused.

### 2.2 Model (`regretor/mixnet/sim.py` `MixSim`)

* **Topology.** 3W nodes drawn (seeded) from `Nym_dataset.json` (W = 80) or `Ripe_dataset.json` (W = 200);
  one-way latency = |RTT|/2000 s, as in OptiMix; nodes split uniformly at random into three layers, the
  same layering for every method.
* **Traffic.** N = 5 000 messages per 10 s round; the first hop is uniform over layer 1 (as LARMix/LAMP);
  each method chooses layer 1→2 and 2→3 routing.
* **Capacities.** "equal" (the baselines' implicit assumption) or "unequal" = OptiMix's own synthetic
  Ω ∼ 1 + 4·U(0,1); scaled so each layer's capacity is N/ρ̄ (ρ̄ = 0.3 or 0.7).
* **Delay.** Link latencies + 3 Poisson mixing delays (mean 50 ms, OptiMix default) + the same queueing
  model as test bed A (processor sharing + backlog).
* **Metrics.** Mean link latency; median, p90, p99 end-to-end latency; **H(r)** = mean over layer-1 nodes of
  the entropy of the end-to-end exit distribution (OptiMix's definition, max log₂W); excess vs the
  per-layer water-filling optimum; fraction of overloaded nodes; fraction of fully corrupted paths (FCP)
  for an adversary holding 15 % of nodes (random in layer 1, greedy by routed mass in layers 2 and 3).
  Statistics over the second half of 2-hour (720-round) runs.

### 2.3 Methods

* **Baselines** (`baseline_routing`): uniform (Nym default), LARMix, LAMP-SC, GWR/GPR/SSR alone, with LBA,
  with LBA + CRG.
* **Fairer OptiMix baselines** (`latency_aware/sim.py`): LBA re-targeted to capacity-proportional load
  with **true** capacities (`+lbacap`, an oracle-like upper bound) or with capacity estimates carrying
  log-normal error σ = 0.5 (`+lbacap_noisy`, what a deployment would have).
* **Ours, original**: the Tor scheme's pools and learner on layers 1→2 and 2→3, with an optional client-side
  latency tilt θ_loc.
* **Latency-aware variants** (`latency_aware/sim.py`, a separate package that imports and does not modify
  the RegreTor code):
  * `eexp3`: Hou's ε-EXP3 (MobiHoc'24) on client-reported end-to-end latency with random mixing delays,
    importance-weighted by the probability that the message reached the node, η = T^{−2/3}, ε = W·T^{−1/3}
    capped at ½ (no education for the last layer); with or without our band;
  * `latbal`: full-information delay loss = link latency + measured queueing delay + downstream delay
    published by the successor (distance vector);
  * `latprice`: latency + per-successor load prices from the chooser's own readings;
  * `latref`: **public latency reference** — each node's reference row is an OptiMix rule (GWR/SSR at τ)
    computed from its public link latencies; the learner corrects only for load (fullness readings) inside
    [e^−θ, e^θ] × reference; capacities never used. In the v2 campaign the learner is Fixed-Share (mixing
    toward the reference); earlier, strongly adaptive.

### 2.4 Campaigns

* Main sweep (`python -m regretor.mixnet.experiments`): 41 method/parameter points × 2 loads × 2 capacity
  models × 2 datasets × 5 seeds ≈ 1 640 runs.
* Latency-aware sweep (`python -m latency_aware.experiments`): 81 points × 2 capacity models × 5 seeds
  (Nym, ρ̄ = 0.7) = 810 runs, plus a horizon test (2/8/24 h) and diagnostics.
* v2 sweep (part of `regretor.experiments.v2`): OptiMix GWR+LBA with true and noisy capacities, LARMix,
  ε-EXP3 and `latref` with Fixed-Share at θ ∈ {1.5, 3}, τ ∈ {0.2, 0.4, 0.6, 0.8}, both capacity models,
  3 seeds = 126 runs, plus a 12-run diagnostic (Fixed-Share mixing toward uniform).
* Cost: 3–10 s per run (Nym), 5–30 s (RIPE).

---

## 3. Test bed C: Shadow with real tor on NCSA Delta

The Shadow work was done by an unattended agent on Delta following two prompts
(`regretor/DELTA_AGENT_PROMPT.md`, then `regretor/DELTA_AGENT_PROMPT_2.md`); its full log is
`shadow/STATUS.md`, its environment notes `shadow/DELTA_NOTES.md`.

### 3.1 Platform and toolchain

* Delta `cpu` partition: 2 × AMD EPYC 7763 (128 cores), 257 GB per node; jobs used 32 cores
  (account `bdpr-delta-cpu`, Slurm scripts in `shadow/slurm/`). Data and builds live on
  `/work/hdd/bdpr/vmattoo2/tor-shadow` (`$HOME` was full).
* Built from source into a user prefix (`shadow/scripts/m1_build.sh`, `m1_shadow.sh`): Shadow 3.3.0,
  tor 0.4.8.25, tgen 1.1.2 (with igraph 0.10.17 built with GraphML), oniontrace, tornettools (master),
  libfaketime; a Python 3.12 venv with stem and the repo's requirements. Shadow's test suite: 213/216 pass
  (the 3 failures are native-only tests). Fixes needed: Delta's `cc` is a Cray wrapper, so the build uses
  plain gcc (`shadow/scripts/env.sh`); tgen needed explicit library paths.

### 3.2 Data staging (`m2_fetch.sh`, `m2_stage.sh`)

CollecTor archives for **September 2026** (720 consensuses, 573 725 server descriptors, OnionPerf data),
Tor Metrics userstats and bandwidth, and the tmodel-ccs2018 traffic model and network graph.
`tornettools stage` produced the relay, user and network-info files (11 552 relays, median network
9 382). Two truncated OnionPerf files were dropped; archives were extracted on node-local NVMe because
Lustre was too slow for ~10⁵ small files.

### 3.3 Running a network (`shadow/scripts/run_tornet.sh`)

1. `tornettools --seed 1 generate … --network_scale S` (optionally `--load_scale 3`) builds a Shadow
   configuration with relays, directory authorities, tgen clients (Markov and perf) and servers.
2. A **modifier** script edits the generated configuration: adds sidecar processes, sets torrc options,
   and sets the stop time. Sidecar code is copied into the run directory, so a queued run cannot change.
3. `tornettools simulate` runs Shadow on node-local scratch (`--parallelism=32`, Shadow seed per run).
4. `tornettools parse` and our `summarize.py` / `s5_analyze.py` compute metrics over a measurement window
   that excludes warm-up: time to first and last byte (50 KiB, 1 MiB, 5 MiB transfers), goodput, circuit
   build times, error rate, per-relay utilisation (bytes written ÷ configured rate), and for the paired
   comparison, capacity-weighted utilisation spread and the fraction of relays above 90 %.

### 3.4 Milestones before the comparison

| milestone | setup | outcome |
|---|---|---|
| M3 vanilla baseline | scale 0.01 (95 relays, 31 exits, 100 Markov + 100 perf clients), 60 simulated min, measured 20–60 | works; 2 h 38 min wall on 32 cores, 28.8 GB peak RAM; relays ~9 % utilised |
| M4 client sidecar | stem controller per client: tor told `__LeaveStreamsUnattached 1`, `__DisablePredictedCircuits 1`; the sidecar draws guard/middle/exit (Tor position weights; tornettools clients use `UseEntryGuards 0`, so the first hop is per circuit), builds with `EXTENDCIRCUIT`, attaches with `ATTACHSTREAM`, reuses circuits for `MaxCircuitDirtiness`, keeps one spare | first version distorted tor (TTFB +19 %, goodput −51 %) because tor never learns its circuit-build timeout behind a controller; a timeout estimate fixed most of it (TTFB +5 %); the remaining gap is conflux, which controller-attached streams cannot use |
| M5 readings without patching tor | relay logger on `CELL_STATS` / `CONN_BW` testing events; channels matched to connections offline (99.99 % of cells) | queueing delay is zero 99.99 % of the time at default load (10 ms granularity, low utilisation); weakly informative at high load (Spearman 0.29 with next-hop utilisation) |
| M6 learner smoke test | relay learner sidecars + list host + Balance-RegreTor client chooser, scale 0.001 | mechanics work; no learning signal at that load |

### 3.5 The paired comparison (S1–S5)

* **Network.** Scale **0.005: 46 relays (15 exits)**, `--load_scale 3`, and every relay throttled to
  `RelayBandwidthRate = Burst = 0.60 × host bandwidth` to raise utilisation without adding simulated traffic
  (one calibration run at 0.55 showed runaway queues, so it was relaxed once to 0.60). Achieved mean
  utilisation 0.43 (capacity-weighted 0.57). The consensus-weight share vs configured capacity share
  across relays had std 0.46 (range 0.02–2.5): the real-network mismatch is present.
* **Arms.** Both arms run the same client sidecar, the same relay sidecars and the same list host; only
  the client's chooser differs (vanilla consensus weights vs Balance-RegreTor lists). Every client in both
  arms has `LearnCircuitBuildTimeout 0` and `CircuitBuildTimeout 1` (≈ the timeout plain tor learned in
  M3), so the arms are identical by construction.
* **Balance-RegreTor configuration.** Relay sidecar `shadow/sidecar/s_relay.py`: every 30 s window each
  relay measures its own utilisation (bytes written ÷ `RelayBandwidthRate`, clipped to [0, 2]) from tor
  `BW` events and publishes it to the list host (`listdir.py`, an HTTP host inside Shadow). Learners
  (guard → list over middles, middle → list over exits) use loss = min(1, published utilisation of the
  successor), traffic weight K = cells sent to the successor (`CELL_STATS` channels matched to
  connections), the strongly adaptive learner with `kl_project` onto the band (θ = 0.5) around the list
  host's reference (median of posted lists, refreshed every 5 min); prior = consensus position weights.
  Clients fetch lists and the reference and sample with `band.squeeze`. Guards are vanilla in both arms.
* **What is not real.** Utilisation is **self-reported** (no audits); padding is **counted, not sent**
  (tor has no controller command to send a cell to a chosen next hop); the sidecar path has no conflux.
* **Runs.** One Slurm array of 6 jobs ({vanilla, Balance-RegreTor} × seeds 1–3), 20 simulated minutes with
  minutes 10–20 measured (30 minutes did not fit the 2 h job cap), 1.5–1.9 h wall and 26–33 GB peak each.
  Total budget for the comparison 3.8 node-hours (≈ 7 node-hours for the whole Shadow effort).
* **Analysis.** `s5_analyze.py` writes per-run metrics and paired (Balance-RegreTor − vanilla) differences
  per seed (`shadow/results/s5_paired/`).

### 3.6 Known limitations of the Shadow setup

Only 3 seeds and 10 measured minutes (the reference refreshed ~4 times); a small network (46 relays);
utilisation below the 50–70 % target; self-reported readings; no padding or audits on the wire; the sidecar
path differs from plain tor (conflux). Extrapolated resources (not measured): a 10 % network needs
~250–300 GB RAM and 10–15 h for 60 simulated minutes; 100 % is infeasible on Delta's CPU nodes.

---

## 4. What each test bed can and cannot show

| question | A. Tor simulator | B. Mixnet simulator | C. Shadow |
|---|---|---|---|
| exact distance to the optimum | yes (water-filling every round) | yes (per layer) | no (no ground-truth optimum) |
| real tor behaviour (TCP, KIST, circuit building) | no | no | yes |
| long horizons, many seeds, attacks | yes | yes | no (cost) |
| capacity-mismatch realism | real consensus vs observed bandwidth, or a controlled σ | synthetic (equal / Ω / noisy estimates) | real (tornettools sizes hosts from descriptors) |
| main modelling risks | true-capacity proxy, dummy size, backlog-without-congestion-control latency tails | mixing/queueing model, capacity model, short 2 h runs | self-reported readings, short runs, small network |

---

## 5. Reproducing

```bash
uv venv .venv --python 3.12 && uv pip install --python .venv/bin/python -r requirements.txt
make test                                               # 28 tests
python -m regretor.run --config regretor/configs/fig01.yaml   # any Phase 2 figure (see regretor/README.md)
./run_phase2b.sh                                         # the reduced Phase 2 list
python -m regretor.experiments.v2 --jobs 11              # the v2 campaign (~13 min)
python -m regretor.experiments.essential --jobs 11       # leave-one-out ablations F1–F6 (~1 min)
python -m regretor.experiments.paper --phase 0 && python -m regretor.experiments.paper --phase A   # paper scheme, 300 relays
python -m regretor.experiments.paper --phase B && python -m regretor.experiments.paper --phase C   # 654 relays, long runs, mixnet
python -m regretor.experiments.paper_report               # RESULTS_PAPER.md + paper_numbers.tex
regretor/baselines/optimix/fetch.sh                      # OptiMix artifact for the mixnet runs
python -m regretor.mixnet.experiments --jobs 8           # main mixnet sweep
python -m latency_aware.experiments --jobs 8             # latency-aware sweep
# Shadow (on Delta): shadow/scripts/m1_build.sh, m2_fetch.sh, m2_stage.sh, then
# sbatch --array=0-5 --export=ALL,RATE_FACTOR=0.60 shadow/slurm/s4_array.slurm
```

---

## 6. Writing the next task for the coding agent

The coding agent works in this repository on the 12-core laptop (and, for Shadow, on Delta). A task that
gets good results specifies:

* **What to build and where.** New scheme variants go in `regretor/schemes/` and are registered in
  `make_scheme` (`schemes/__init__.py`); a new variant of v2 is best expressed as new opt-in keys on the
  existing `RegreTor`/`Pool` classes (read with `.get()`, defaults unchanged), as was done for v2 and the
  ablations. New experiment drivers go in `regretor/experiments/<name>.py` with a `--jobs` flag; mixnet
  work goes in a separate package like `latency_aware/` so the Tor code is not touched. `shadow/` should only
  be changed in tasks about Shadow.
* **Non-regression rules.** Never change existing defaults or CLI flags; after any code change, rerun one
  existing config at a fixed seed and confirm it is bit-for-bit identical, run `make test`, and write
  results to a fresh cache directory (the cache key is the config only, so stale results are otherwise
  reused).
* **Network, horizon and seeds.** 654 relays / 20 k clients (`build("scaled", ...)`) for reported numbers,
  300 / 5 k (`"small"`) for development or tight budgets; never mix sizes within one figure. Steady-state
  numbers need ≥ 2 h (720 rounds) measured on the second half. Use fresh seeds for new reports (2000–2002
  were used for v2 and the ablations; 0–4 for the original campaign; 1000–1004 only for tuning).
* **A time budget**, with an instruction to time the schemes first and print an estimate (use the run-cost
  table in §1.6 as a starting point).
* **Timing pitfalls.** Keep capacity changes, attacks and steps offset from the hourly consensus refresh
  (rounds that are multiples of 360) — `switch_phase`/`phase` = 97 or a step at round 222 — otherwise
  lagged schemes look artificially good.
* **Expected results with an instruction to report deviations rather than tune toward them**, and the
  outputs wanted: PNG+PDF figures, a CSV per figure, and a summary with setup, CIs, config diff vs
  `V2_DEFAULTS`, wall time and every code change.
* **Commit/push policy.** Work on a branch (currently `regretor-sim`); push to the GitHub remote
  `vaibhav-mattoo/tor-experiments` only when asked.

Known open questions a next iteration could pick up: the two ablation effects not seen at 300 relays / 2 h
(§1.6); v2 needs audits (a ≈ 0.2) against fake readings; v2's Fixed-Share learner is too slow for the
aggressive mixnet references (the strongly adaptive learner is kept there); Shadow evidence rests on
3 seeds, 10 measured minutes and self-reported readings (§3.6).

---

## 7. The paper's scheme (`regretor_paper`) and its experiment drivers (added 2026-11-25)

**Scheme.** `regretor/schemes/paper.py`, registered as `regretor_paper`, defaults `PAPER_DEFAULTS` in
`regretor/schemes/__init__.py`, overrides via `cfg["regretor_paper"] = {...}`. It is a separate class
(`PaperRegreTor`, `PaperPool`) that shares no code path with `regretor`/`regretor_v2`, so the earlier schemes are
unchanged. Per window (w = 30 rounds = 5 min) and per chooser it:
* probes relay u with probability q(u) = min(1, max(B·π̄(u), q_min)) (`probe_budget` B = 250, `q_min` = 0.002;
  `probe_alloc: uniform` for q = B/m) at a random round of the window; the probe adds `probe_size` (default the
  existing `dummy_size` 0.01) to u and, for a guard, to an exit drawn from u's current list;
* reads the round-trip cost-to-go at that round: 2 × great-circle propagation (v→u, and u→exit for guards) plus
  the simulator's queueing delay (10 ms/(1−ρ) + backlog wait) at u (and the exit), capped at `X_max` = 10 s
  (`probe_loss: queueing_only` drops propagation); estimate ℓ̂ = X/(X_max q). `feedback: real_only_iw` instead
  uses the cost-to-go of users' own circuits, importance-weighted. Readings never use self-reported values;
* updates with constant-step Hedge (`eta`), the earned-share budget (`budget`, `budget_gamma` γ = 0.05,
  `budget_Gamma` Γ = 3), a new reference, and the KL projection onto [e^−θ π̄, π̄(1 + min(e^θ − 1, c + γ))]
  (`theta_guard` θ₁ = 0.25 for guards' lists over middles, `theta_middle` θ₂ = 0.5 for middles' lists over
  exits; `band: false` and `prior: uniform` for the ablation);
* reference: `reference: committee` draws `committee_size` seats (default 100, or `"all"`) with probability
  proportional to chooser weight (guards: consensus guard weight; middles: middle reference share) and takes the
  seat-weighted coordinate-wise median of the members' current certified lists (`band.weighted_median_reference`);
  `full_median` uses all lists; `ref_period` (rounds) and `stall_start`/`stall_windows` freeze it;
* witness enforcement: Byzantine choosers' skewed lists are projected into their box; a fraction
  `witnesses_captured_frac` of them is unenforced, and clients then clip each entry at e^θ π̄.
Guards are chosen as in Tor in every arm. Logs (`theory_log`, `accuracy_log`, `stability_log`, `rtt_log`) add
the true cost-to-go, the position potential Φ, η_max of Prop. 5.5 (strict and traffic-weighted D′), committee
error, guard KL, per-window selection counts and circuit RTT samples to `out["scheme_stats"]`.

**Logging options** (all off by default): `theory_log` (true cost-to-go for 8 tracked choosers per pool and full
list snapshots every 6 windows), `accuracy_log` (reading and estimate error against the true cost-to-go),
`stability_log` (Φ before and after each update, so ΔΦ isolates the update), `rtt_log` (50 circuit round-trip samples
per round), `list_log` (every guard's list per window as float32, for the guard-guessing attack; ≈ 20 MB per run at
654 relays). The paper scheme's `out["probe"]` series is probe load = relays crossed × `probe_size` per round.

**New capacity option** (in `regretor/env.py`, opt-in): `capacity: {process: step, step_honest_only: true,
step_end_round: R}` drops only relays outside the adversary set A, and restores them at round R (the "flood honest
relays" strategy).

**New adversaries** (in `regretor/sim.py`, opt-in): `adversary.kind: drop_fraction` (`phi`) drops a fraction of
circuits through A; `selective_dos` kills circuits whose exit is in A and guard is not. Both remove the killed load
and log `out["failed"]`.

**Drivers.** `python -m regretor.experiments.paper --phase {0,A,B,C} --jobs 11 [--only A1 A2 ...]`, cache
`results/cache_paper/`, figures `results/figures/paper/`, CSVs `results/data/paper/`; tuning seeds 1000–1004, report
seeds 3000–3002 (Phase A, 300 relays) and 3000–3004 (Phase B, 654 relays). `python -m
regretor.experiments.paper_report` regenerates `RESULTS_PAPER.md` and `paper_numbers.tex` from the CSVs. Status:
`PAPER_EXPERIMENTS_STATUS.md`. Run cost: `regretor_paper` ≈ 0.006 s/round at 300 relays and 0.019 s/round at 654.

**Campaign (2026-11-25, branch `paper-experiments`).** All runs use the conventions of §0 (common random numbers,
offsets from the hourly refresh, second-half metrics, 95 % t-intervals).

| phase | network | seeds | contents | runs | wall time (11 workers) |
|---|---|---|---|---|---|
| 0 / B0 | 300 / 654 relays | tuning 1000–1004 | η grid 10⁻⁴…100, objective = excess 50–70 min after a step | 65 + 65 | 25 s + ≈ 90 s |
| A | 300 relays, 5 k clients, 2 h | 3000–3002 | A1 efficiency vs consensus error; A2 recovery/stability; A3 capture; A4 gaming (buffering, dropping, selective DoS, bait-and-switch); A5 ablation; A6 theory checks (4 h); A7 overhead (analytic); A8 committees, stalls, capture Monte Carlo | 375 | ≈ 2.5 min |
| B | 654 relays, 20 k clients, 2 h (B3: 6 h) | 3000–3004 (B7, B8: 3000–3002) | B1 E1 headline incl. CLAPS-CR; B2 recovery; B3 capture with steering, honest-relay floods, bait-and-switch; B4 probe budget/window/size; B5 compromise; B6 guard guessing; B7 ablation; B8 sensitivity | 583 | ≈ 13 min |
| C | 654 relays, 12 h; Nym mixnet | 3000–3002 | C1 long runs (hourly switches + 20 % Byzantine choosers); C2 paper learner in the mixnet simulator | 18 + 24 | ≈ 2.5 min |

Step size: the strict η_max of Prop. 5.5 is ≈ 5·10⁻⁵ (300 relays) and ≈ 5·10⁻⁶ (654), at which the scheme does not
learn; all experiments use the best stable η* = 0.3 (`results/data/paper/tuned_eta.json`), and E4 also runs the
bound-constrained value. Diagnostic runs on tuning seeds (loss scale, probing everything, queueing-only loss) are
in `results/data/paper/diag_*.csv`.

Other drivers: `regretor/experiments/paper_c.py` (Phase C), `regretor/experiments/paper_mix.py` (`PaperMixSim`: a
subclass of `latency_aware.sim.LatMixSim` with a `paper` policy; the mixnet code itself is unchanged),
`regretor/experiments/paper_report.py` (writes `RESULTS_PAPER.md` and `paper_numbers.tex`; hand-written parts in
`results/data/paper/contradictions.md` and `changes_and_time.md`). Logs: `results/logs/paper_phase*.log`.

**Shadow with probes (C3), pending.** Not run: it needs Delta. `shadow/DELTA_AGENT_PROMPT_3.md` specifies it:
- a probe mode for `s_relay.py` (`EXTENDCIRCUIT` probe circuits, reading = `CIRC LAUNCHED`→`BUILT` time capped at 10 s,
  a construction-time proxy for the hop echo);
- a committee reference in `listdir.py`;
- a third arm `paper`;
- Run 1: 5 seeds × 3 arms at scale 0.005 for 30 simulated minutes;
- Run 2: 3 seeds × 2 arms at scale 0.01 for 60 minutes;
- the E7 probe-vs-client classifier.

**Non-regression.** Four fixed-seed configs of the earlier schemes (v2 with switches, audits and buffering; v2 with
consensus-as-capacity; the original with a step; vanilla with Byzantine choosers and leakage) were re-run after every
code change and are bit-for-bit identical to the pre-paper commit; `make test`: 28 passed (4 new in
`regretor/tests/test_paper.py`).

## 8. Evaluation round: tuned scheme `ours` and literature baselines (added 2026-11-27)

Branch `paper-eval-v2` (from `paper-experiments`). All additions are opt-in; `regretor_paper` and the earlier
schemes are unchanged, and the bit-for-bit check against `results/cache_paper` matches in cost, latency and
backlog. The probe-load log differs only for runs cached before the Phase-B logging fix.

### 8.1 What changed in the scheme (all opt-in keys of `regretor_paper`; `ours` sets them)

| Key | Values | Meaning |
|---|---|---|
| `estimator` | `iw` (default), `baseline` | `baseline` uses a control variate: ℓ̂ = [b + 1{probed}(X − b)/q]/X_max, where b is the chooser's own last reading (EMA weight `baseline_alpha`, default 1). ηℓ̂ is clipped at −1. The clipped fraction is logged as `clip_frac_*`. |
| `probe_loss` | `full_delay` (default), `queueing_only`, `geo_residual` | `geo_residual` subtracts the round trip predicted from relay coordinates. The prediction has a persistent per-pair error exp(N(0, `geo_err`)), default 0.3. |
| `feedback` | adds `exact` | Diagnostic only: every chooser sees the true cost-to-go, no probes. |
| `ref_theta_guard` | `None` (default), θ | The committee's middle reference is the median of the guards' proposals: the Hedge step projected into a band of width θ. Clients still sample from lists in the θ₁ band. With θ₁ = 0, every guard's list equals the reference. |

- **Scheme `ours`** = `PAPER_DEFAULTS` + `OURS_DEFAULTS`: estimator `baseline`, `geo_residual` with `geo_err` 0.3, X_max 1.5 s, η 10, w 15 rounds (2.5 min). The reference stays every 30 rounds (5 min). Overrides go in `cfg["ours"]`.
- **Tuning** (seeds 1000–1002 only; files in `results/data/eval/tuning_*`):
  - **The loss was the main fix.** With the full round trip as the loss, excess stays at ≥ 8 % even with exact losses: the equilibrium leans to nearby relays. With a congestion-only loss it reaches 2.7–3 %.
  - **The control variate was the second.** Plain importance weighting cannot use a large η.
  - **A rejected variant:** "RTT − min RTT" (Wang et al.) failed. Relays overloaded during their first readings get a high minimum and then look uncongested forever, and it is also open to padding.

### 8.2 New baselines (`regretor/schemes/measured.py`; guards stay vanilla in every arm)

All are faithful re-implementations. None of these systems has simulator-ready code, so the formulas come from the
sources below. Upstream repositories are cloned under `regretor/baselines/*/upstream` for reference and are not
imported.

| Scheme | Source of the formula | Key parameters |
|---|---|---|
| `sbws` | sbws `v3bwfile.py` `bw_torflow_scale` (L1422–1526) | Hourly measurement = c·(1−ρ̄)·LN(0.15). desc_bw = observed peak carried load (initially the consensus). w = bw_mean/mu·desc, capped at 5 %. |
| `flashflow` | Traudt et al. (ICDCS 2021) | Capacity error LN(σ = 0.056), i.e. 11 % at 95 %. Re-measured every 24 h. |
| `peerflow` | Johnson et al. PoPETs 2017, Figs. 2–3 | ε_inc = ε_dec = 0.25. Laplace report noise. σ = self-reported capacity. Period 1 h (the paper's median is 27.7 h, so this favours PeerFlow). |
| `car` | Wang et al. FC 2012 §4.3–5.2 | Tc = T − Tmin + γ (γ 0.02 s), split by 2:2:1, L = 20. Choice: 10 candidates by weight, P ∝ 1/(α + t_c), α = 0.02. Rebuild if congestion > 0.5 s. Estimates are pooled over clients, which favours CAR. |
| `predictor` | Barton et al. ACM TOPS 2025 | HistGradientBoosting on (log bw, lat, lon) × 3 hops. Label: latency > median. Retrained hourly. Up to 4 draws. |

- **Adversary `mirageflow`** (`cluster_n`): scanner-derived weights of A are multiplied by n. This covers the consensus, sbws, FlashFlow, and PeerFlow's bootstrap and self-report.
- **sklearn:** PredicTor needs scikit-learn (installed in `.venv`). Run campaigns with `OMP_NUM_THREADS=1`, or the workers oversubscribe the CPU.
- **Tests:** `regretor/tests/test_eval_baselines.py` (9 tests).

### 8.3 Campaign (`regretor/experiments/eval.py`; cache `results/cache_eval/`; outputs `results/figures/eval/`, `results/data/eval/`)

654 relays, 20 000 clients, report seeds 3000–3009, 2 h unless stated.

| Exp | Content | Figure / CSV |
|---|---|---|
| E1 | 10 arms × σ ∈ {0, 0.25, 0.5, 0.67, 1.0} + real consensus | `fig_efficiency`, `fig_latency_convergence`, `e1_efficiency.csv` |
| E4 | capacity drop at round 222; hourly switches (phase 97) | `fig_dynamics` |
| E3 | MirageFlow cluster n ∈ {1, 2, 5, 10, 20} (5 % of capacity); gaming attacks on ours | `fig_mirageflow`, `tab_gaming.csv` |
| E5 | 20 % dishonest choosers, 6 h, with and without enforcement, plus the Thm 6.4 bound | `fig_capture` |
| E8 | Bayesian guard guessing for ours / IW estimator / full-delay loss | `fig_guard_discovery` |
| ABL | one change removed at a time; η sweep with the Φ log | `fig_ablation`, `tab_eta.csv` |
| E11 | 12 h, hourly switches, β = 0.2 (5 seeds) | `fig_long_runs` |
| TH1 | θ₁ ∈ {0.25, 0.1, 0.05, 0}, plus θ₁ = 0 with `ref_theta_guard` 0.25; static (with the guess attack), drop, β = 0.2 capture | `fig_theta1` |
| mixnet | `eval_mix.py`: ours vs LAMP, LARMix, OptiMix, uniform (ported upstream code) | `fig_mixnet` |

Reproduce: `OMP_NUM_THREADS=1 PYTHONPATH=. .venv/bin/python -m regretor.experiments.eval --jobs 11`, then
`... -m regretor.experiments.eval_mix --jobs 11`.

## 9. Final campaign: versions (a) / (b), B = 250, 4-h statics (added 2026-11-27)

Driver `regretor/experiments/final.py`; cache `results/cache_final/` (slimmed runs, about 1 MB each); outputs
`results/figures/final/`, `results/data/final/`; tables `python -m regretor.experiments.final_report` → `TABLES.md`;
analysis and proposed `main.tex` changes in `results/data/final/STAGE3_REPORT.md`.

### 9.1 Versions (`VERSIONS` and `FINAL_PROBES` in `regretor/schemes/__init__.py`; all opt-in)

| Key | Label | Settings |
|---|---|---|
| `ours_a` | Ours, per-guard | `ours` + per-guard lists in a θ₁ = 0.25 band, earned-share budget, witnesses |
| `ours_b` | Ours, shared middle | θ₁ = 0, `ref_theta_guard` 0.25: clients sample the middle from the committee reference; guards' one-step proposals feed the 100-seat median |
| `ours_c1` | Ours, all shared | `pc aggregate`: one-step proposals at both positions (`ref_theta_guard` 0.25, `ref_theta_middle` 0.5), no budget, no witness enforcement. Only the θ₁ figure |

- **`FINAL_PROBES`:** `probe_size` 0.0366 units (6 KB), `probe_budget` B = 250, `tv_log`, `capture_log`. η = 10.
- **How B and η were chosen** (tuning seeds 1000–1002 only):
  - `retune.py` → `tab_retune_654.csv`: B ∈ {100, 250, 500}; 250 is best, and 100 is unstable.
  - `eta_check.py` → `tab_eta_check.csv`: η ∈ {3, 10}; 10 kept.
- **Cache key:** `final.build` adds `version_params` to the cfg, so the key changes with `VERSIONS`. The `cache_simplify` and `cache_retune` keys do not have this, so they are ambiguous between B values.

### 9.2 New opt-in keys and adversaries (`regretor/schemes/paper.py`)

| Key | Meaning |
|---|---|
| `adversary.kind = "favor_new"` | Probe readings of relays in A see zero queueing (the relay serves the first exchange first); users' cells still queue. |
| `adversary.geo_spoof_ms` | A's advertised coordinates add this many ms to every predicted round trip to A. |
| `adversary.byz_strategy` | `persistent` (in-band skewed list), `extreme` (raw skewed list), `bait_switch` (honest until `byz_switch_round`). |
| `paper.tv_log` | Per window: TV(new reference, traffic-weighted mean of honest lists), per position. |
| `paper.capture_log` | Per window: dishonest and honest circuits to A; committee median sum S, byzantine seat fraction, honest seat-weighted excess ē on A, μ on A. |
| `paper.probe_floor = "max_ref"` | Long-run probe floor from the largest recent reference (diagnostic, off in all versions). |

`final.decompose()` splits the Theorem 6.4 LHS into dishonest, honest-equilibrium and reference-poisoning terms, and
checks three bounds:

- the theorem's bound
- the bound plus the poisoning term at the measured reference
- the bound plus the poisoning term with the Prop. 6.3 envelope

### 9.3 Experiments (654 relays, report seeds 3000–3009, `scaled` scale)

| Exp | Content | Output |
|---|---|---|
| EFF | σ ∈ {0, 0.25, 0.5, 0.67}; all baselines and (a), (b); 4 h, headline over hours 3–4, 2-h value kept | `tab_efficiency`, `tab_overhead`, `fig_eff_excess`, `fig_eff_slow`, `fig_convergence`, `fig_latency_cdf` |
| DYN | capacity drop at 37 min; hourly switching; 2 h | `tab_dynamics`, `fig_drop` |
| GAME | MirageFlow n ∈ {1, 2, 5, 10, 20}; gaming attacks on (a), (b) incl. favours-new and geo spoofing +50/+100 ms; 4 h | `fig_mirageflow`, `tab_gaming` |
| CAP | 20 % dishonest choosers, 6 h: honest, persistent, bait-and-switch, extreme; (a) without enforcement | `tab_capture`, `tab_thm64_decomposition`, `fig_capture` |
| TH1 | θ₁ ∈ {0.25, 0.1, 0.05, 0}, (b), (c): static 4 h with the guard-guess attack, drop, capture | `tab_theta1`, `fig_theta1_*`, `fig_guard_discovery` |
| LONG | 12 h, 30 % of relays switch hourly; (a), (b) at β 0 / 0.2; sbws, FlashFlow, oracle | `fig_long_runs` |
| ABL | (a) with one part removed; η ∈ {1, 3, 10, 20, 40} | `fig_ablation`, `tab_eta` |

Reproduce: `OMP_NUM_THREADS=1 PYTHONPATH=. .venv/bin/python -m regretor.experiments.final --jobs 11` (about 2.5 h on
12 cores), then `... -m regretor.experiments.final_report`.

### 9.4 Headline results (mean ± 95 % CI, 10 seeds; full tables in `TABLES.md`)

- **Static efficiency:**
  - At σ = 0.67, excess is 3.62 ± 0.08 % for (a) and 3.43 ± 0.09 % for (b), against 50.3 % for Tor with fixed weights, 7.6 % for FlashFlow and 0.75 % for the optimum.
  - At σ = 0, Ours (3.4 %) is worse than Tor (2.9 %), FlashFlow (1.8 %) and PeerFlow (1.7 %).
- **Capacity drop**, excess 30–60 min after:
  - (a) 8.7 %, recovering in 17 min in 9/10 seeds
  - (b) 14.0 %, recovered in only 3/10 seeds
  - FlashFlow 46 %
- **12 h:** excess drifts up, from 10 % to 18 % for (a) and from 11 % to 15 % for (b).
- **Capture** (accomplices hold 9.9 % of capacity):
  - They get 11.5 % with (a), 11.7 % with (b) and 11.75 % with (c).
  - The Thm 6.4 bound fails in 4/10 seeds for (a) and 7/10 for (b) because of reference poisoning. The bound plus the measured poisoning term holds in all seeds.
- **Probe gaming:**
  - Favours new circuits: a 5 % attacker takes 62 % (a) / 86 % (b) of middles.
  - Geo spoofing +50 ms: 7.9 % / 10.1 %.
  - MirageFlow: Ours keeps the attacker at or below its 5 % share.
- **Probe cost:** 7.7 KB/s per guard, 1.02 % of simulated traffic.
- **Known baseline issue:** sbws oscillates hourly in our model (no 5-day averaging), so its hour-3–4 numbers are not reliable.

## 10. Design-fix round (added 2026-11-27/28; driver `regretor/experiments/fix.py`, report `fix_report.py`)

Cache `results/cache_fix`; CSVs and tables in `results/data/fix/` (`TABLES.md`, `TABLES_C6_C8.md`); figures in
`results/figures/fix/`. Tuning seeds 1000–1002 for every choice; report seeds 3000–3009.

### 10.1 New opt-in keys

| Key | Meaning |
|---|---|
| `baseline_guards = "own"` (top-level cfg) | Central baselines (FlashFlow, PeerFlow, sbws) draw guards from their own position weights; guards re-drawn at every weight update with each client's fixed random number. |
| `sbws.avg_days` | sbws weight uses the mean of all measurements so far, capped at this many days (sbws's 5-day data period). |
| `paper.probe_timing = "lifetime"` | Probe circuit held U(`probe_life_s`, default 60–600 s); echo timed at a uniform point; the reading arrives (and counts) then. |
| `adversary.favor_f` | With lifetime timing, a favour-new attacker fast-tracks a fraction f of users' cells; a probe skips the queue w.p. f, else waits qd/(1−f) (work conservation). Under first-exchange timing every probe skips (old worst case). |
| `paper.geo_cap`, `geo_cap_h`, `geo_cap_mode` | Subtract min(prediction, min raw reading over the last H hours) per pair (`pair`) or per chooser leg (`leg`). Rejected: costs 0.7–4 pp static excess and leaves most of the spoofing gain. |
| `paper.drift_log` | Per reference update: π̄, π̄', d(u) (honest-majority quantile of proposals) for the accomplices and 20 random relays; honest seat fraction. |
| `paper.att_lat_log` | Users' mean queueing per hop at the attacker's relays and overall. |
| `paper.readings = "self_report"` | Same learner fed self-reported queueing (C5); an internal-buffer attacker reports 10 % utilisation. |
| `paper.ref_avg_log`, `paper.guard_weights` | Log the time-averaged middle reference; draw clients' guards from a given weight vector (C6: 4-h warm-up average, the design's 30-day average). |
| `paper.baseline_halflife` | Control-variate baseline as a time-based EWMA (C8: hurts at every half-life). |

### 10.2 Stages and findings (details in `results/data/fix/*.md`)

- **Stage 0.**
  - Guards are drawn once from the noisy consensus in every arm. Excess is measured against the optimum *given* guard load, so central baselines could not compensate for misallocated guard load.
  - With own guards, FlashFlow is 1.43 % at every σ.
  - Analytic real-network probe overhead: 0.44 % of carried traffic, against 0.13 % in the paper and 1.02 % in the simulator.
- **Stages B and B2 (tuning seeds).**
  - Lifetime timing costs nothing.
  - The geo cap was rejected (see 10.1).
  - A per-pair geo cap is also confounded by middle probes' varying exits.
- **Stage C (report seeds), with the fix set = lifetime timing.**
  - Favour-new is closed for f ≤ 0.5 in (a), (b) and (c).
  - Geo spoofing remains: 6–10 % middle share against 5 % capacity.
  - The drift lemma holds in every run (max ratio 0.96).
  - The lemma-corrected Theorem 6.4 bound holds in every seed, at 0.18–0.33 of the bound.
  - With probe load scaled to 0.44 %, excess drops by about 1.1 pp.
  - sbws with averaging: 5–24 % static excess.
  - Self-reports under internal buffering: 25–61 % attacker selections, against 5 % with probes.
- **C6 and C8.**
  - With own guards for every scheme, FlashFlow (1.43 %) still beats (a), (b) and (c) statically (3.2–3.5 %).
  - Under switching they are similar (7.7–10.2 % against 8.6 %).
  - Ours is far better after a drop (8–17 % against 48 %).
  - The EWMA baseline hurts.
  - Own guards and the 0.44 % probe load each help.
- **C7.**
  - FlashFlow measures co-located relays at separate times (Traudt et al., §5, p. 9), so the MirageFlow model is unchanged.

## 11. Overnight queue (added 2026-11-28; driver `regretor/experiments/overnight.py`)

Cache `results/cache_overnight`; outputs `results/data/overnight/` (`tab_n1`…`tab_n7`, `N3_REPORT.md`,
`n3b/N3_REPORT.md`, `DESIGN_DELTA.md`, `choices.json` with every automatic choice and its reason).

### 11.1 New opt-in keys (`regretor/schemes/paper.py`, aggregate mode only unless noted)

| Key | Meaning |
|---|---|
| `committee_probe` | Committee-only probing: per period (`ref_period`), `committee_size` seats per position drawn by guard weight / middle reference; only seated honest choosers probe; at period end each member proposes π̄·exp(−η·mean loss) projected into [e^−θp π̄, e^θp π̄]; the seat-weighted aggregate of proposals is the new reference. |
| `cp_budget` | Per-member allocation B_c (q = min(1, max(B_c π̄, q_min))) or `"all"` (q = 1, plain average, no IW / control variate / clipping). |
| `aggregate_rule` = `median` / `trimmed_mean` (`trim`) | Seat-weighted coordinate-wise median or trimmed mean (`band.weighted_trimmed_mean_reference`). |
| `loss` = `util` / `logutil` (`util_d0_mult`) | Per-hop utilisation ρ̂ = clip(1 − d₀/max(q̂, d₀), 0, 1) from the geo-corrected queueing residual; `util` sums hops; `logutil` uses ln(ρ̂/ρ̄) of the chooser's own next hop and a one-step update from the reference (also for per-chooser lists). |
| `feedback = "users"` | No probes: users' own circuits are read like probes (exploratory; Tor has no clean primitive for this). |

### 11.2 Choices and results (tuning seeds for choices; report seeds for N3)

- **N1.**
  - Best: B_c = 1000, 100 seats, trimmed mean, 2.5-min period (static 1.6 %, drop 2.5 %).
  - Probe-everything (ALL) is worse beyond noise like for like (p = 0.003).
- **N2.**
  - `logutil` with η = 1 is best (static 1.4 %, drop 1.2 %, robust to d₀ ± 50 %).
  - `util` is exploitable by geo spoofing (45 %).
- **N3 (rule-based choice: committee probing with `logutil` and the trimmed mean).**
  - Own guards: 1.40–1.48 % static (FlashFlow 1.43 %), 2.8 % switching (8.6 %), 1.3 % after a drop (47.6 %).
  - Real probe share 0.024 %.
  - Caveats: capture 14 % under bait-and-switch and extreme lists, favour-new f = 0.5 at 33 %, and the drift lemma fails per step.
- **Extra check.**
  - The median aggregate fixes capture (extreme β = 0.3: 12.5 % against 46 %) for +0.1 pp static excess.
  - The full suite for the median variant is in `n3b/`.
- **N4.** Users' circuits as feedback: 0.9 % static, 0.8 % drop (exploratory).
- **N5.** Static efficiency holds to 3000 relays; recovery degrades (31 % at 3000), because a member reads a shrinking fraction of relays per term.
- **N6.** 24 h: 5.9 → 10.1 %, against (b) 12 → 17 % and FlashFlow 12 → 52 %.
- **N7.**
  - Trimmed mean with extreme lists at β = 0.3: 48 %.
  - Geo spoofing gives about 1.6× fair share at 2.5 / 5 / 10 % attacker capacity.
  - 100 seats is best.

Reproduce: `python -m regretor.experiments.overnight --item N1` (then N2, N3choose, N3, N4, N5 `--sizes 300 1500 3000`, N6, N7).
