# Delta task C3: Shadow with probes instead of self-reported utilisation

You are an unattended agent on NCSA Delta, continuing the Shadow work in `shadow/` (read `shadow/STATUS.md`,
`shadow/DELTA_NOTES.md` and §3 of `EXPERIMENT_SETUP.md` first; the S1–S5 paired comparison there is the template).
Work tree: `/work/hdd/bdpr/vmattoo2/tor-shadow` (repo at `$B/repo`, venv at `$B/venv`, `source
$B/repo/shadow/scripts/env.sh`). Account `bdpr-delta-cpu`, partition `cpu`, 32 cores per job.

Pull branch `paper-experiments` of the repo into `$B/repo` first; it contains the paper's scheme in
`regretor/schemes/paper.py` (functions `probe_estimate`, `budget_step`, `budget_upper`), `regretor/band.py`
(`kl_project_bounds`, `weighted_median_reference`) and `PAPER_DEFAULTS` in `regretor/schemes/__init__.py`.
Modify only `shadow/`. Commit after every milestone on a branch `shadow-probes` (do not push to master), and record
node-hours used in `shadow/STATUS.md` after every job.

## 1. Probe mode for the relay sidecar

Add `--loss probe` to `shadow/sidecar/s_relay.py` (keep the current self-report mode as the default, unchanged).
In probe mode, every window (300 s, the paper's 5 minutes) each relay that is a guard (list over middles) and/or a
middle (list over exits):

1. **Allocation.** Probes relay u with probability q(u) = min(1, max(B·π̄(u), q_min)), B = 250, q_min = 0.002,
   where π̄ is the current reference from the list host. Spread the probes uniformly at random over the window.
2. **Probe circuit.** Built by the relay's own tor through its ControlPort with `EXTENDCIRCUIT 0 <u>,<e>` for a
   guard (e = an exit drawn from u's current posted list, fetched from the list host) and `EXTENDCIRCUIT 0 <u>`
   for a middle probing exit u.
   - If tor refuses one-hop circuits, use `<x>,<u>` with x a fixed low-load relay and subtract the median build
     time of `<x>` alone, measured in the same window. Say so in STATUS.md.
   - Set `__LeaveStreamsUnattached 1` so no streams attach to probe circuits.
3. **Reading.** X = time from the `CIRC <id> LAUNCHED` event to `CIRC <id> BUILT`, capped at X_max = 10 s.
   `FAILED`, `CLOSED` before `BUILT`, or no `BUILT` within 10 s reads X_max. This is a construction-time proxy
   for the paper's hop echo (one round trip per hop, including the relays' queueing of CREATE/EXTEND cells), not
   the echo itself; state that in every summary.
4. **Closing.** Close the probe circuit (`CLOSECIRCUIT`) after a random idle time drawn uniformly from 5–60 s.
5. **Update (the paper's Algorithm 1).**
   - Loss estimate: ℓ̂(u) = X/(X_max·q(u)) if probed, else 0.
   - Hedge step: σ̃ ∝ σ·exp(−η ℓ̂) with η = 0.3 (the simulator's best stable value at 300 relays; also log the
     value used).
   - Credit update: c ← min(Γ, c + γ − e) with e = (σ/π̄ − 1)^+, γ = 0.05, Γ = 3.
   - Fetch the new reference.
   - Project: σ ← `kl_project_bounds(σ̃, e^−θ π̄, π̄·(1 + min(e^θ − 1, c + γ)))`, with θ = 0.25 for guards'
     lists and θ = 0.5 for middles' lists.
   - Post the list and credits.
6. **Logging.** One JSON line per window with: probes sent, probes failed, mean and median X, the probe
   circuits' total cells, and the list's KL to the reference.

## 2. Committee reference in the list host

Add `--committee N` to `shadow/sidecar/listdir.py` (default off, keeping the current all-lists median):

- **Seats.** Every window (300 s), for each position, draw N = 100 seats with replacement, in proportion to
  chooser weight:
  - guard position: the guard's consensus weight;
  - middle position: the relay's current middle-reference share.
- **Reference.** The new reference = `regretor.band.weighted_median_reference(lists of the seated choosers,
  seat counts)`, over the union of successors, rescaled to sum to one.
- **Logging.** Log the relative error of the committee median against the full median.

## 3. Arms and the modifier

Extend `shadow/scripts/add_s.py` with a third arm `paper`:

- relay sidecars run `s_relay.py --loss probe --window 300`;
- the list host runs `--committee 100 --href 300`;
- client sidecars run a new chooser `--chooser paper` in `client_sidecar.py`, which samples middles and exits
  directly from the posted lists. They are certified by construction: every honest list is already in its box,
  so no client squeeze is needed.

Everything else stays identical to the S-runs:
- the 0.60 throttle (`RATE_FACTOR=0.60`);
- `LearnCircuitBuildTimeout 0` / `CircuitBuildTimeout 1` on clients;
- relay sidecars in every arm;
- vanilla guards.

The `regretor` arm (self-reported utilisation) stays exactly as it was in S1–S5.

**Smoke test before any long job:** run scale 0.001 for 10 simulated minutes, and check that:
- probes are built and read;
- lists move;
- the committee reference updates;
- no tor errors appear.

## 4. Run 1 (first): paired comparison at scale 0.005

- **Network:** the S1 network (`runs/s1_cal/gen`) at scale 0.005, 46 relays, `--load_scale 3`,
  `RATE_FACTOR=0.60`.
- **Arms:** 5 seeds × 3 arms (vanilla, regretor = self-report, paper = probes), so 15 jobs. Adapt
  `slurm/s4_array.slurm`:
  - index i → arm = (vanilla, regretor, paper)[i % 3], seed = i // 3 + 1;
  - `--array=0-14`;
  - `STOP=1800` (30 simulated minutes), minutes 10–30 measured;
  - `#SBATCH --time=06:00:00`.
  20 simulated minutes took 1.5–1.9 h before, so expect 2.5–3.5 h per job.
- **Metrics:** extend `shadow/scripts/s5_analyze.py` to three arms and report, per run and as paired
  differences per seed against vanilla:
  - TTFB, and TTLB for 50 KiB, 1 MiB and 5 MiB (p50, p90, p99);
  - goodput;
  - error rate;
  - capacity-weighted utilisation spread;
  - fraction of relays above 90 % utilisation;
  - probe overhead in bytes. Report it two ways: from the probe logs (cells × 512 B), and as the difference in
    total relay bytes written between the `paper` and `regretor` arms.
- **Outputs:** write results to `shadow/results/c3_run1/` and commit.

## 5. Run 2 (only after Run 1 is analysed and committed)

- Scale 0.01 (≈ 95 relays, 31 exits, as in M3), 60 simulated minutes with minutes 20–60 measured.
- 3 seeds × 2 arms (vanilla, paper).
- Same throttle and torrc settings.
- M3 took 2 h 38 min and 28.8 GB for 60 minutes without sidecars, so request `--time=12:00:00` and the whole
  node's memory.
- Same metrics as Run 1. Outputs to `shadow/results/c3_run2/`.

## 6. (P3) E7: can a middle tell probes from client circuits?

Do this only if Run 1's logs allow it.

- **Features:** at a middle relay, enable `TestingEnableCellStatsEvent 1` and log `CELL_STATS` per circuit. Take
  the timing features available up to the circuit's first reply:
  - inter-arrival times of the first k cells;
  - the time from the circuit's creation to its first relay cell;
  - queue times.
- **Labels:** probe or client. Match probes to the middle's circuits by previous hop (the prober) and creation
  time, using the prober's own probe log.
- **Classifier:** gradient-boosted trees (`sklearn.ensemble.HistGradientBoostingClassifier`) with 5-fold
  cross-validation, balanced classes.
- **Report:** accuracy and ROC AUC against 50 %. Also report the reading gap: mean probe reading vs the mean TTFB
  of client circuits through the same relays.

## Deliverables

- **Status and notes:**
  - `shadow/STATUS.md` updated after every milestone, including node-hours and any deviation;
  - a short `shadow/results/c3_SUMMARY.md` with the tables above, written so its numbers can be cited.
- **The two caveats**, stated plainly in the summary:
  - the reading is circuit-construction time, not the hop echo;
  - Shadow runs are short (≤ 60 simulated minutes) and small (≤ 95 relays).
- **Blockers:** if anything blocks you for more than 30 minutes, record it in STATUS.md and move to the next item.
