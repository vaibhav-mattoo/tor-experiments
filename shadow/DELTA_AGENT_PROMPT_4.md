# Delta task C4: probe realism, passive timing, and Ours vs Tor in Shadow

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
