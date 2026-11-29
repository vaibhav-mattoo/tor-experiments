# Delta task C4: probe realism, passive timing, and Ours vs Tor in Shadow

> **Read §7 first.** It fixes the FINAL design (frozen in the simulator on 2026-11-28) and the order of work. It
> supersedes the `ours` defaults in §1.2 and the parameters in §6 wherever they differ.

You are an unattended agent on NCSA Delta, continuing the Shadow work in `shadow/`. Read first:
`shadow/STATUS.md`, `shadow/DELTA_NOTES.md`, `shadow/DELTA_AGENT_PROMPT_3.md` (an earlier spec that was never
run; its §1–§2 are now implemented and its §6 is item E7 below) and the module docstrings of
`shadow/sidecar/probe_mode.py`, `shadow/sidecar/s_relay.py` and `shadow/sidecar/listdir.py`.

## Environment

- Work tree: `/work/hdd/bdpr/vmattoo2/tor-shadow` (`$B`; repo at `$B/repo`, venv at `$B/venv`,
  `source $B/repo/shadow/scripts/env.sh`). Shadow 3.3.0, tor 0.4.8.25, tgen, oniontrace, tornettools, stem 1.8.2
  are installed (versions in STATUS.md). `$HOME` is full: everything lives under `$B`.
- Account `bdpr-delta-cpu`, partition `cpu`, **32 cores per job** (`--cpus-per-task=32`). One `cpu` node is
  128 cores / ~251 GB. Node-hours = elapsed × billing / 128000 with billing = max(1000 × CPUs, 512 × GB); a
  32-core job with ≤ 62 GB is 0.25 node per hour. Login nodes kill processes after ~20 min: everything that runs
  longer goes through Slurm.
- Fetch the code: `cd $B/repo && git fetch origin && git checkout paper-eval-v2 && git pull` (it contains the
  probe mode, the committee list host and `regretor/band.py` with `weighted_trimmed_mean_reference`). Then create
  your branch: `git checkout -b shadow-c4`. **Commit after every milestone on `shadow-c4`; never commit to or push
  `master`.** Pushing may fail (no GitHub credential on Delta, see STATUS.md); if so, record it and keep
  committing locally.
- **Do not switch branches or edit `regretor/` while jobs run**: `add_s.py` snapshots `shadow/sidecar/` into
  each run, but the sidecars import `regretor` live from `$B/repo`.
- Modify only `shadow/`. Record **node-hours of every job** (from `sacct`) in `shadow/STATUS.md` after it ends.
  Hard budget for this task: **40 node-hours**; stop and write up if you would exceed it.
- If anything blocks you for more than 30 minutes, record it in STATUS.md and move to the next item.

## Measured costs to plan with (STATUS.md)

| run | scale | relays | sim min | wall | peak RSS | node-h |
|---|---|---|---|---|---|---|
| M3 vanilla, no sidecars | 0.01 | 95 (31 exit) | 60 | 2 h 38 | 28.8 GB | 0.73 |
| M4 client sidecars + CBT | 0.01 | 95 | 60 | 2 h 29 | – | 0.63 |
| S1 calibration, f = 0.55 | 0.005 | 46 (15 exit) | 15 | 1 h 09 | – | 0.29 |
| S4 paired runs, f = 0.60, all sidecars | 0.005 | 46 | 20 | 1 h 27 – 1 h 52 | 26–33 GB | 0.43 each |

Shadow slows down as relays saturate (S1: 2.3 → 10 wall-min per sim-min at f = 0.55). Probe circuits held for
minutes (lifetime timing) add tor state and events; **measure the slowdown in the smoke tests** and rescale the
estimates below before submitting long jobs. Use `#SBATCH --mem=60G` (keeps billing CPU-bound) unless a smoke test
shows more than ~45 GB.

## 0. What is already implemented (do not re-implement; fix if broken)

- `s_relay.py --loss probe` (`probe_mode.py`): allocation q(u) = min(1, max(B·π̄(u), q_min)); probe circuits via
  `EXTENDCIRCUIT`; `--probe-timing first_exchange` (LAUNCHED→BUILT) or `lifetime` (circuit held L ~ U(60, 600) s,
  one timed RELAY_BEGIN→RELAY_END echo at a uniform point of L, `--echo stream`; fallback `--echo extend`);
  failures read X_max; Hedge + earned-share budget + band projection; posts `/list`. `--committee-probe
  --cp-budget {B|all} --theta-p 0.25`: only committee members probe; at the end of each reference period they post
  a proposal (mirrors `PaperRegreTor._cp_step`). Every probe is logged as one `"ev":"probe"` JSON line (path,
  circuit id, launch/build/echo times, reading, status) and every circuit end as `"ev":"probe_end"`.
- `listdir.py --committee N [--committee-probe] [--aggregate median|trimmed_mean] [--ref-period 300]
  [--weights FILE]`: seat-weighted committee reference; logs `relerr_vs_full` when full lists exist.
- Not implemented (your work, items below): the client chooser that samples the reference, the new arms in
  `add_s.py`, per-circuit logging at a relay, the measurement-only tor patch, the analyses.

## 1. Plumbing and smoke tests (≈ 1 node-hour)

1. `client_sidecar.py`: add `--chooser reference` (class `ReferenceChooser(VanillaChooser)`): guard as vanilla;
   middle drawn from the list host's guard-position reference (`GET /ref?pos=guard`), exit from the middle-position
   reference (`GET /ref?pos=middle`), excluding hops already on the path and relays in `self.missing`; vanilla
   fallback while a reference is missing (count fallbacks, like `RegretorChooser`). Refresh the references every
   `--stats-every` seconds.
2. `add_s.py`: extend ARM to `vanilla | regretor | ours | measure`, and pass extra sidecar flags through
   environment variables (`RELAY_ARGS`, `LISTDIR_ARGS`, `TORRC_RELAY_EXTRA`) so the Slurm scripts choose the
   variant without code changes. Defaults:
   - `ours`: relays `s_relay.py --loss probe --committee-probe --cp-budget all --probe-timing lifetime
     --window 150 --x-max 1.5 --eta 10 --theta-p 0.25`; list host `--committee 100 --committee-probe
     --aggregate median --ref-period 300`; clients `--chooser reference`. (These are the simulator's "ours (c)"
     settings: w = 15 rounds of 10 s, reference period 30 rounds, X_max = 1.5 s, η = 10.)
   - `measure`: relays `s_relay.py --loss probe --budget 250 --probe-timing <timing> --window 150`; list host
     default; **clients vanilla** (probes measure, clients ignore the lists, so load is Tor's own).
   - Record every flag in `s_params.json`.
3. Smoke tests at scale 0.001, 10 sim min (`STOP=600`), one job each (≈ 0.1 node-h each): `measure` with
   `first_exchange`; `measure` with `lifetime` (stream echo); `ours`. Check in the logs:
   - probes are built and read (`"ev":"probe"` lines with `status` `built` / `echo:DETACHED:EXITPOLICY` or
     `echo:FAILED:...`); `extend_err` and `echo_err` near 0;
   - if the stream echo fails (e.g. `551` on ATTACHSTREAM, SOCKS errors, no `SOURCE_ADDR` on STREAM events), switch
     to `--echo extend`, say so in STATUS.md, and continue;
   - lists move, the committee draws seats (`"ev":"seats"` on the list host), proposals arrive and the reference
     updates (`"ev":"ref"` with `n_proposals > 0`), clients draw from the reference;
   - tor logs have no new warnings; Shadow rc 0; wall time per sim minute vs the S4 runs (the slowdown factor).
   Commit, then continue.

## 2. E7 + E8: measurement runs (≈ 12 node-hours)

One set of runs serves items (1) and (2) of the task.

**Network:** the S1 network (`$B/runs/s1_cal/gen`, scale 0.005, 46 relays, `--load_scale 3`).
**Design:** `measure` arm × RATE_FACTOR ∈ {0.8, 0.6, 0.4} (lower f = less relay capacity = higher utilisation) ×
timing ∈ {first_exchange, lifetime} × seeds {1, 2} = 12 jobs, `STOP=1800` (30 sim min, minutes 10–30 measured),
`--time=08:00:00`. Estimate: 20 sim min took 1.5–1.9 h at f = 0.6, so ~2.5–3.5 h per job at f ≥ 0.6, perhaps 2×
that at f = 0.4 (check the smoke-test slowdown first; if f = 0.4 runs slower than 12 wall-min per sim-min in its
first 10 minutes, cancel and use f = 0.5). ≈ 12 × 0.25 × 3.5 ≈ 10.5 node-h. Plus an EWMA ablation (below):
2 jobs, ≈ 2 node-h.

**Per-circuit logging at middles.** Add `shadow/sidecar/circ_logger.py` (or a `--circ-log` option of
`relay_logger.py`), run on 5 relays with the Exit flag absent and the largest middle weight: log every
`CELL_STATS` event raw per circuit (circuit ID, inbound/outbound channel, per-command cell counts and queue times
per second) and `ORCONN`/`CONN_BW` for channel matching (M5's method). In the same runs, log the clients' paths
(`client_sidecar.py` already logs `circ_req` with the path and `attach` with stream → circuit).

### E7: can a middle tell probes from client circuits? (task item 1)
- **Labels:** probe (from the probers' `"ev":"probe"` lines: prober fingerprint = previous hop, creation time
  within ±1 s) vs client circuit (from the client sidecars' paths). Match the middle's circuits via the
  previous-hop channel (M5 channel→connection→fingerprint matching) and creation time. If the matching is too
  noisy (< 90 % of circuits labelled), use a **measurement-only tor patch** instead (a `log_notice` at circuit
  creation and free on relays with the previous hop's identity and per-circuit cell counts), built as a separate
  binary used only for these runs; say so in STATUS.md.
- **Features** (only what the middle sees, up to the circuit's first reply and over its life): time from creation
  to the first relay cell; inter-arrival times of the first k = 5 relay cells; cells per direction in the first
  10 s and over the life; lifetime; idle fraction; queue times.
- **Classifier:** `sklearn.ensemble.HistGradientBoostingClassifier`, 5-fold cross-validation grouped by seed,
  balanced classes. Report accuracy and ROC AUC against 0.5, **separately for each timing**: first_exchange probes
  (built then idle 5–60 s, no data) and lifetime probes (held 60–600 s, one BEGIN/END). Report the most
  informative features. Also the reading gap: mean probe reading vs the mean TTFB of client circuits through the
  same relays and windows.

### E8: do probe readings track load, and does real tor favour new or quiet circuits? (task item 2)
- **Readings vs utilisation:** per (relay u, 150-s window): mean reading of all probes through u, u's utilisation
  (BW bytes written / RelayBandwidthRate, from `s_relay.py`'s `util` or oniontrace) and u's CELL_STATS queue time.
  Spearman correlation pooled and per relay, per load level and timing; binned means (as M5's table).
- **Readings vs long-transfer throughput:** for every 1 MiB and 5 MiB perf transfer, its throughput
  (size / (TTLB − TTFB)) and its middle and exit; correlate the transfer's throughput with the mean probe reading
  of its middle (guard probes) and exit (middle probes) in the same window. Report per load level.
- **Favours-new/quiet-circuits bias in real tor.** tor 0.4.8 schedules circuits on a channel with KIST and, within
  a channel, by EWMA cell count (`CircuitPriorityHalflife`, consensus default 30 s): a circuit that has sent
  little recently goes first. Probe circuits are always quiet, so their echo cells may skip the queue that bulk
  circuits wait in. Measure:
  1. at the 5 logged middles, the per-cell queue time (CELL_STATS) of probe circuits vs client circuits on the
     same outbound channel in the same second (paired), by load level;
  2. in lifetime runs, the reading as a function of the probe circuit's age at the echo (regression with relay ×
     window fixed effects): is there an age effect beyond quietness?
  3. **EWMA ablation:** repeat the f = 0.6 lifetime run (seeds 1, 2) with `CircuitPriorityHalflife 0` in every
     relay torrc (`TORRC_RELAY_EXTRA`), which disables EWMA priority (round-robin). The difference in the probe-vs-
     client queue-time gap between the two is the size of the native bias.
  Report the bias as the ratio (client cell queue time) / (probe cell queue time) and as the difference in the
  readings' correlation with utilisation. CELL_STATS truncates waits to 10 ms; if most waits are 0 at f ≥ 0.6,
  say so and rely on f = 0.4 (or the measurement patch with monotonic timestamps).

## 3. E9: can a relay time its own clients' circuits passively? (task item 3, ≈ 2–4 node-hours)

Goal: inform a no-probe design in which a guard reads its middles (and a middle its exits) from the circuits it
already carries.
- **Unpatched:** CELL_STATS gives per-circuit, per-second counts and queue times only. Test whether the per-second
  series of upstream cells (mostly SENDMEs during downloads) and downstream data bursts at a guard give a usable
  round-trip estimate to the exit (cross-correlation lag); expect 1-s granularity to be too coarse, and say so.
- **Small measurement patch** (separate tor build, used only in these runs; keep the diff under `shadow/patches/`):
  at a relay that extends a circuit (handles EXTEND2), log the time from sending CREATE2 to the next hop until
  CREATED2 returns, with the next hop's fingerprint (`circuit_n_chan_done` / `command_process_created_cell`
  path), i.e. a passive build-time reading of every client circuit's next hop; optionally, per circuit, the time
  from an upstream relay cell to the next downstream relay cell when the circuit's window was exhausted (a SENDME
  round trip through the rest of the circuit).
- Runs: `measure` arm with `lifetime`, f = 0.6, seeds 1–2, 30 sim min, patched tor on relays (reuse the E8 runs if
  the patch is ready in time; otherwise 2 extra jobs).
- Report: per (relay, next hop, window) the passive reading vs the active probe reading of that next hop
  (Spearman, mean ratio), vs the next hop's utilisation, and the number of passive readings per window per
  successor (coverage: how many successors get ≥ 1 reading per window from client traffic alone).

## 4. E10: paired comparison Ours vs Tor consensus weights (task item 4, ≈ 12–14 node-hours)

- **Arms:** `vanilla` (Tor's consensus-weight path selection through the same client sidecar; relay sidecars run
  but clients ignore lists) and `ours` (committee-only probing, `--cp-budget all`, lifetime timing, clients sample
  the reference). Both arms through the same client sidecar (STATUS.md: the sidecar is not transparent vs plain
  tor; comparisons are like for like only between sidecar arms). Same network, torrc, RATE_FACTOR = 0.60,
  `LearnCircuitBuildTimeout 0` / `CircuitBuildTimeout 1` on clients, as in S1–S5.
- **Run 1:** scale 0.005 (S1 network), 5 seeds × 2 arms = 10 jobs (`--array=0-9`, i → arm = (vanilla, ours)
  [i % 2], seed = i // 2 + 1, Shadow seed = seed), `STOP=3000` (50 sim min). The committee needs relays to
  register (period 0–1) and then one period per reference step, so measure **minutes 20–50** (`LO=1200
  HI=3000`). Estimate 4–6 h per job (2.5× the 20-min S4 runs, plus probe overhead): `--time=10:00:00`; ≈ 10 × 0.25
  × 5 ≈ 12.5 node-h.
- **Run 2 (only if Run 1 is analysed, committed and budget remains):** scale 0.01 (95 relays), 3 seeds × 2 arms,
  60 sim min, minutes 20–60. M3 took 2 h 38 and 28.8 GB without sidecars; expect 6–9 h with sidecars and load:
  `--time=16:00:00`, `--mem=90G` (billing then memory-bound: 0.36 node/h); ≈ 6 × 0.36 × 8 ≈ 17 node-h — likely
  over budget; run at most 2 seeds or skip, and say which.
- **Metrics** (extend `scripts/s5_analyze.py` to arbitrary arm names; perf clients only):
  - time to first byte and time to last byte for 50 KiB, 1 MiB, 5 MiB: p50, p90, p99;
  - goodput, error rate, capacity-weighted utilisation spread, fraction of relays above 0.9;
  - **paired per seed**: ours − vanilla for every metric, with the per-seed values, the mean, min and max of the
    differences and the number of seeds with the same sign (as STATUS.md's S5 table);
  - probe overhead: probe-log cells (`cells_est` × 514 B) and total relay bytes written, ours vs vanilla;
  - committee health: seats per period, proposals per period, reference changes per period (L1), and the share of
    seats held by relays whose proposals arrived.
- Outputs: `shadow/results/c4_e10_run1/` (and `_run2/`), CSVs + CDF plots, committed.

## Deliverables

- `shadow/STATUS.md` updated after every milestone (node-hours per job, deviations, blockers).
- `shadow/results/c4_SUMMARY.md` with E7–E10 tables, written so its numbers can be cited, and these caveats
  stated plainly:
  - runs are short (≤ 60 sim min; the hourly-scale dynamics of the simulator are not reached) and networks small
    (46–95 relays); 2–5 seeds;
  - first_exchange readings are **circuit-construction times** (CREATE/EXTEND round trips including onionskin
    processing), not the paper's hop echo; lifetime readings are a **RELAY_BEGIN→RELAY_END echo** over the probe
    circuit, which includes the exit (guard probes) or a fixed anchor relay (middle probes, since tor refuses
    streams on one-hop circuits), and is one small cell each way;
  - readings include propagation RTT (the simulator's "ours" subtracts the RTT predicted from public coordinates;
    the Shadow sidecar does not), so lists may lean toward relays close to the prober;
  - padding is not injected; the client sidecar has no conflux; the measurement-only tor patches (if used) are not
    part of the scheme.
- One commit per milestone on `shadow-c4`; do not push to `master`.

## 5. Background for E9: can a real tor relay passively time its clients' circuits?

This decides whether the simulator's exploratory `feedback="users"` mode (`PaperRegreTor.observe`) has a real
counterpart. In that mode the relay that chose a user circuit's next hop reads the circuit's queueing through the
rest of the path, on every user circuit, with no probes. Sources: torspec and tor 0.4.8. [v] = checked against the
spec text; [s] = from the tor source as we know it, not re-checked (verify in `$B/src/tor` before relying on it).

**What a guard or middle sees.**
- Cell commands are in the clear on the link (tor-spec "Cell packet format"): CREATE2/CREATED2, DESTROY,
  PADDING/VPADDING, RELAY, RELAY_EARLY. Relay bodies are onion-encrypted and readable only at the hop they are
  addressed to (tor-spec "Relay cells": recognized/digest). DATA, SENDME, BEGIN, END, EXTENDED2 and padding DROP
  look alike. Nothing links a backward cell to the forward cell that caused it.
- RELAY_EARLY [v] (tor-spec "Handling RELAY_EARLY cells"): EXTEND/EXTEND2 MUST be in RELAY_EARLY, and clients SHOULD
  also send their first ~8 non-first-hop relay cells that way. A relay closes the circuit after more than 8
  outbound RELAY_EARLY cells, or on any inbound one. The client side is `relay_send_command_from_edge_` (relay.c)
  [s]. So a RELAY_EARLY is visible, but it does not mean EXTEND2 for certain.

**Timings a relay already has (never logged or exported):**
- **CREATE2→CREATED2 to its own next hop** (`circuit_extend`, circuitbuild_relay.c → `command_process_created_cell`,
  command.c) [s]. This is one link RTT plus the next hop's handling of the CREATE: onionskin work in its cpuworker
  queue (`cpuworker.c`) and its output queue. One reading per circuit, at build time: a guard gets it for its
  middles, a middle for its exits.
- **Forwarded RELAY_EARLY → first backward RELAY cell** on a new circuit. At a guard this is the client's EXTEND2
  to the middle, answered by EXTENDED2 once the middle has extended to the exit, so it covers guard→middle→exit.
  The pairing is reliable because the client waits for EXTENDED2. This is the "first exchange" that favour-new
  fast-tracks, and it is dominated by onionskin CPU, not the data-cell queues users wait in.
- **Per-link TCP RTT**: KIST (`scheduler_kist.c`) already reads `TCP_INFO` per channel socket [s], so `tcpi_rtt` is
  available. It is per neighbour, not per circuit, and does not include the neighbour's queue.

**Flow and congestion control give an intermediate relay nothing.**
- Circuit SENDMEs are sent by the endpoint that receives data, and windows "do not apply to relayed cells" [v]
  (tor-spec "Flow control").
- Authenticated SENDME v1 (prop 289) carries the digest of the DATA cell that triggered it [v]. It is end-to-end
  and encrypted.
- Prop 324 [v]: RTT runs from sending the DATA cell that will trigger a SENDME to that SENDME's arrival, every
  `cc_sendme_inc` (31) cells, measured by the endpoints only (client, exit, onion service). Relays in between do
  not take part.
- A middle cannot identify SENDMEs (encrypted, same size as DATA). Guessing them from cadence is traffic analysis,
  confounded by padding, conflux and multiple streams, and it would give a whole-circuit RTT anyway.
- Who can measure: the exit (download RTT) and the client (upload). `CIRC_BW` carries `RTT`/`MIN_RTT`/`CWND`/`SS`
  [v] for the controller's own origin circuits (`control_event_circ_bandwidth_used_for_circ(origin_circuit_t*)`,
  control_events.c [s]).

**Existing relay-side measurement.** None gives per-circuit downstream delay.
- Circuit build timeouts (`circuitstats.c`) are learned client-side, on origin circuits (our probes are such
  circuits).
- Observed bandwidth (`rephist.c`, best 10-s rate per day) and bandwidth self-tests measure throughput only.
- The EWMA circuitmux (`circuitmux_ewma.c`) keeps a decayed cell count per circuit for priority and does not
  export it.
- `CELL_STATS` gives per-circuit counts and queue times, including relayed circuits [v], but needs
  `TestingEnableCellStatsEvent` [s], so it is testbed-only.
- `CONN_BW`/`TB_EMPTY` are per connection or token bucket [v]. `CIRC_BW`/`CIRC_MINOR` are origin-side [s; the spec
  is silent].
- Prop 328 overload lines and MetricsPort counters are aggregates [s].

**Verdict.** No real relay can read users' data-phase queueing downstream, per circuit, as `feedback="users"`
assumes.
- **Minimal change:** a relay-local patch, with no protocol change. Timestamp the CREATE2→CREATED2 (and
  RELAY_EARLY→first-backward) exchanges the relay already performs, aggregate per next hop per window (count, sum,
  sum of squares), and keep nothing per circuit. This is the E9 patch.
- **Privacy cost:** small but real. It adds a passive per-neighbour latency map. Kept per circuit, it would add a
  timing record usable for correlation, so any published aggregate needs PrivCount-style noise.
- **What it measures:** build exchanges, one per circuit, dominated by CPU and served quickly by a favour-new relay.
  That is the probe's first-exchange weakness on every reading.
- **Data-phase signal:** would need a hop-addressed timing cell (in effect a probe) or endpoints reporting prop 324
  RTTs to relays (a new client→relay channel and a linkability risk).

So `feedback="users"` stays **exploratory**: it has no deployable source, its sample sizes follow users' choices,
and its closest real counterpart is the exchange favour-new defeats.

## 6. Committee-only probing with median-of-means (Shadow implementation)

Delta to `probe_mode.py --committee-probe` and `listdir.py`. Mirror `regretor/schemes/paper.py`'s `mom_k` path:
`_schedule`, `dummy_load` (lifetime deferral), `observe` (probes branch), `_util_readings` (logutil + `mom_k`),
`_rho_hat`, `_cp_step` (logutil), `_cp_draw`. Set k (`--mom-k`) and the ρ̂ floor (`--rho-floor`) from
`results/data/r3/choices.json`, keys `d2_best` / `d2_spec`; do not choose them yourself. Record both in
`s_params.json`.

- **Version** (r3.py `BASE`):
  - lifetime timing, 100 seats, median aggregate, θp = 0.25, logutil loss, η = 1;
  - one window per period, 15 rounds of 10 s = 150 s;
  - relays: `--window 150 --loss-kind logutil --eta 1 --theta-p 0.25 --x-max 1.5`;
  - host: `--committee 100 --committee-probe --aggregate median --ref-period 150`;
  - the §1.2 `ours` defaults stay available as arm `ours_v0`.
- **Committee and term:** host logic is unchanged (`draw_cp_seats`). The guard position is drawn ∝ `--weights`, the
  exit position ∝ the current middle reference. Seats for P+1 are drawn at the start of P. Only members probe. Seats
  weight the median; they do not multiply probes.
- **Slots:**
  - q(u) = min(1, max(B_c·π̄(u), 0.002)) with **B_c = round(1000·n/654)**, n = the pool's relays (46 → 70,
    95 → 145; `bc_for` in r3.py), passed as `--cp-budget`.
  - At each window start, draw cnt(u) ~ Binomial(k, q(u)) per successor u ≠ self. Each slot is an independent
    circuit with launch offset U(0,150) s, its own tail (`exit_for` / anchor), its own L ~ U(60,600) s and an echo
    at U(0,L).
  - q ≈ 1 at these sizes, so expect about 2.2·k open circuits per (member, u). Measure the slowdown in the smoke
    test.
- **Counting:** a reading belongs to the window in which its echo returns (`deferred`). It counts only if the
  prober is seated in that period (`mem` in `_cp_step`). Log the others as `"counted": false`.
- **Residual:** r = max(X − RTT̂(path), 0). RTT̂ is the probe path's round-trip propagation from the Shadow graph,
  times a fixed per-(prober, u) factor exp(N(0, 0.3)) (`rr_hat`, `geo_err`).
  Deviation to note: the simulator's residual is u's queue only (`qhu`); here it also contains the tail's queue.
- **Failures:** failed or closed circuits and build or echo timeouts give r = X_max = 1.5 s. Local errors give no
  reading, as today.
- **Window end, per member and u:**
  - r̄ = mean of the counted raw residuals.
  - ρ̂ = clip(1 − d0/max(r̄, d0), floor, 1). Set d0 with `--d0` (simulator: 10 ms × `util_d0_mult`). Calibrate it
    as the median residual of relays below 0.3 utilisation in the E8 f = 0.8 runs and report the value used.
  - With no reading, keep the last ρ̂(u) (`cp_rho`). ρ̄ = π̄-weighted mean of ρ̂, and L = ln(ρ̂/ρ̄). If ρ̂(u) was
    never read, L(u) is the π̄-weighted mean of L.
  - At period end: proposal = KL-project(normalise(π̄·e^{−ηL}), e^{−θp}π̄, e^{θp}π̄). The host takes the seat-weighted
    median.
- **Log:**
  - on each probe line: `slot`, `period`, `pred_rtt`, `resid`, `counted`;
  - per (member, u, window), an `"ev":"mom"` line: n_counted, n_fail, r̄, ρ̂, ρ̄, L, π̄(u), proposal(u);
  - per window: probes launched, readings counted/uncounted, open probe circuits, cells_est (× k).

**Tests** (`shadow/sidecar/tests/test_mom.py`, pytest, no tor, before any Slurm job):
1. **k = 1 against the current mode.** A stub stem `Controller` answers EXTENDCIRCUIT/ATTACHSTREAM and emits
   scripted CIRC/STREAM events on a virtual clock.
   - With the same seed, k = 1 gives the same (member, u, offset, L, echo time) set as the current committee
     schedule.
   - With at most one reading per (member, u, window), ρ̂ and the proposals equal the non-MoM logutil path. The
     only exception: a failure reads ρ̂ = 1 − d0/X_max, not 1. Assert that difference explicitly.
   - ρ̂ matches a direct port of `_rho_hat`.
2. **De-biasing favour-new.** Relay A fast-tracks a fraction f ∈ {0.2, 0.5, 0.8} of echoes (r = 0) and delays the
   rest by qd/(1−f) (`_readings`, favor_new + lifetime). An honest H reads qd. Use 100 seats over 200 periods and
   compare the median ρ̂(A) with ρ̂(H) at k = 1 and at the chosen k.
   - Expected: at k = 1, f ≥ 0.5 pins the median of ρ̂(A) to the floor. Averaging makes E r̄ = qd, so the gap
     |ln ρ̂(A) − ln ρ̂(H)| shrinks.
   - Report the gap per (f, k) in STATUS.md. Stop and report if the chosen k does not shrink it at f = 0.5.


## 7. FINAL design and priorities (supersedes §1.2 `ours` defaults and §6 parameters)

The simulator campaign is frozen. Simulator reference:
- `results/data/final2/FINAL_VERSION.md` (exact options);
- `results/data/final2/DESIGN.md` (written when Phase 2 finishes);
- code in `regretor/schemes/paper.py`; driver in `regretor/experiments/r4.py`.

### 7.1 The design to implement

**Routing.**
- Clients take the middle from the guard-position reference and the exit from the middle-position reference (`--chooser reference`, §1.1).
- No per-chooser lists.

**Committee.**
- Each reference period (150 s; simulator `ref_period` 15 rounds = 1 window), draw seats with replacement from the public seed:
  - guard position: in proportion to guard weight;
  - middle position: in proportion to the middle reference.
- **Shadow scale: 15 seats per position** for the 46–95-relay networks. The simulator uses 100 seats for 654 relays; with fewer than about 15 seats the honest majority at β = 0.2 is fragile. Record the seat count.
- Only seated honest members probe.

**Probing.**
- q(u) = min(1, max(B_c·π̄(u), 0.002)) with B_c = 1000. At Shadow scale, q = 1 for almost every relay.
- **k = 8 slots** per (member, successor) per period, each a separate probe circuit.
- Lifetime timing: the circuit is held U(60, 600) s and one echo is timed at a uniform point of that lifetime.
- A reading counts only if it returns during the member's term.

**Coverage (`cover_r`).**
- Each period every relay is assigned to r = min(15, seats) seated members by the public seed. Those members probe it with q = 1.
- The other probabilities are scaled down so the total stays about the same (`PaperRegreTor._cover_draw`).
- At Shadow scale this is usually moot, because q = 1 everywhere. Implement it anyway, because it defines who counts as a reader.

**Reading.**
- Geo-corrected residual q̂ = measured echo RTT − predicted RTT from the Shadow graph, with a fixed per-pair error factor exp(N(0, 0.3)) as in §6.
- A failure counts as X_max = 1.5 s.
- **Median-of-means:** each member averages the raw q̂ of its arrived readings of u, then forms ρ̂ = clip(1 − d₀/max(q̂, d₀), 0.02, 1). Calibrate d₀ from the E8 low-load runs, `--d0`.

**Proposal.**
- L(u) = ln(ρ̂(u)/ρ̄), with ρ̄ reference-weighted and unread relays neutral.
- Proposal = π̄·exp(−L) (η = 1), KL-projected into [e^{−0.25} π̄, e^{0.25} π̄].

**Aggregate (readers-only median + validity rule).**
- Per relay: the seat-weighted median over members that *read it this period*:
  - honest members with an arrived reading;
  - dishonest members count as readers of every relay they were scheduled for.
- If fewer than ⌈r/2⌉ members read a relay, keep its previous share. Then renormalise.
- Then clip every entry to within e^{±0.25} of the previous reference, via KL projection (`_readers_median`, `ref_clip` in `_cp_step`).
- **Share floor (added by the final checks):** no relay's share falls below e^{−0.25} × its share at the last update in which ≥ ⌈r/2⌉ members read it; then renormalise (`share_floor` in `_cp_step`).

**Guards.**
- Guard weight = the running average of the middle reference, restricted to Guard-flag relays.
- In Shadow, emulate the 30-day average like the simulator:
  - a warm-up phase in which every client re-draws its guard from the current guard weights every hour (pin it with `SETCONF EntryNodes=<fp>`, each client keeping a fixed uniform random number);
  - then a measurement phase with guards fixed.
- If re-pinning guards proves unreliable in tor 0.4.8, keep Tor's guards for both arms and say so.

**Probe load.**
- On the real network these settings cost about 0.19 % of carried traffic (analytic, 2026-10-02 consensus).
- In Shadow the client population is tiny, so 15 members × ~95 relays × 8 slots of lifetime-held circuits could be thousands of concurrent circuits.
- **Measure in the smoke test:**
  - concurrent probe circuits;
  - the probe byte share of all relay traffic;
  - Shadow's wall-time slowdown.
- If the probe byte share is far above about 0.2 %, or Shadow slows by more than 2×, reduce k (8 → 4 → 2) or the seats (15 → 10), and record the choice.
- The paired comparison (priority 4) must use the same probe load in every seed.

### 7.2 Priorities, in order (each has a go / no-go output)

1. **Probe vs client classifier (E7, extended).**
   - Can a middle or exit tell probe circuits from client circuits? Features: circuit lifetime, cell counts in each direction, the timing of the single echo, the hop pattern, the source guard.
   - **New:** can a relay identify *committee members* by probe volume? Count, per relay and per period, the circuits arriving from each preceding hop. Test whether seated members stand out from non-members by circuit count (ROC/AUC over periods) and by the probe:client circuit ratio per (member, relay) pair.
   - The simulator predicts this ratio in `results/data/final2/tab_a3_probe_volume.csv` (A3). Compare.
   - Output: classifier AUC for probe vs client and for member vs non-member; the ratio measured vs predicted.
2. **Does relay delay reflect load under Tor's congestion control and scheduler (E8)?**
   - Under controlled load ramps, regress the echo residual q̂ on the relay's measured utilisation (`BW` events / `relay_util.csv`).
   - Fit ρ̂ = 1 − d₀/q̂ and report the rank correlation of ρ̂ with true utilisation, including at saturation (backlog).
   - Output: d₀, the correlation and the bias by load band.
3. **Does the scheduler favour new or quiet circuits?** (the favour-new premise)
   - On a loaded relay, compare the first-exchange and lifetime-echo delays of fresh circuits against the delay of an established bulk circuit through the same relay (KIST, EWMA).
   - Output: the fraction f of echoes that skip the queue. The simulator holds favour-new up to f = 0.8 with k = 8 (`tab_f7_gaming.csv`); report whether real tor's f is inside that range.
4. **Paired comparison: Ours vs Tor consensus weights (E10).**
   - Same Shadow network, the same seeds and clients, guards as in §7.1.
   - Ours = the full design above. Tor = vanilla client path selection.
   - Report: time-to-first-byte, download time (50 KiB / 1 MiB / 5 MiB), circuit RTT p50/p90, failures, relay utilisation spread, the probe byte share and node-hours.
   - Include one capacity-drop run (throttle a quarter of relays to 20 % at minute 20) for both arms if the budget allows.

Priority 1 and 2 results decide whether the design is deployable as specified. If priority 1 shows committee members are identifiable by probe volume (AUC > 0.8), stop and write that up before running priority 4.
