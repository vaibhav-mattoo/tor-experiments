# Essential leave-one-out figures (Balance-RegreTor v2, Tor simulator)

**Common setup for all figures:**
- network: **300 relays, 5 000 clients** (the small network; the 654-relay network was dropped to fit the 5-minute budget);
- runs: utilisation 0.7, **720 rounds (2 h)**, seeds **2000–2002**;
- metric: excess F/F* − 1, averaged over the **second half** (rounds 360–720); mean ± 95 % Student-t CI over the 3 seeds;
- base config: V2_DEFAULTS unchanged except for the diff given per figure;
- run with `python -m regretor.experiments.essential --jobs 11`; cache `results/cache_essential/`; CSVs in `results/data/essential/`.

**Wall time:**
- 105 runs: 39 s of simulation, 44 s in total including plotting;
- core-seconds per figure: F1 208, F2 40, F3 70, F4 61, F5 33, F6 23.

**Budget (Step 0, measured under 11-way contention, s/round):**

| scheme | 654 relays | 300 relays |
|---|---|---|
| vanilla | .012 | .002 |
| oracle | .013 | .006 |
| original | .070 | .015 |
| v2 | .028 | .0085 |
| v2 without projection | .032 | .009 |

At 654 relays the batch was estimated at about 2 200 core-s (≈ 3.5 min); at 300 relays it was ≈ 40 s. 300 relays were chosen because the user cut the time available.

## F1 Net effect
Same setup as above, with all four schemes run under each of the three directory conditions.

| condition | vanilla | original | v2 | oracle |
|---|---|---|---|---|
| σ = 0 | 3.5 ± 0.4 % | 3.2 ± 0.04 % | **1.84 ± 0.10 %** | 1.50 % |
| σ = 0.67 | 49 ± 19 % | 11 ± 6.5 % | **1.78 ± 0.14 %** | 1.38 % |
| capacity = consensus | 3.3 ± 0.3 % | 6.7 ± 0.3 % | **1.88 ± 0.08 %** | 1.50 % |

**Config diff:** `directory.mismatch_sigma` ∈ {0, 0.67}, or `network.capacity_source: consensus`.

**Versus the expected values** (654 relays, 3 h): v2 is 1.8–1.9 % here vs 1.1–1.3 % expected. The oracle itself sits at 1.4–1.5 % on this network, because the optimum is computed with fixed guards and the gap to it is larger on 300 relays. The original under capacity = consensus is 6.7 % here vs 16.6 % expected. Vanilla at σ = 0.67 is 49 % vs ~54 %. The ordering is the same as expected.

## F2 Step 1: padding
Hourly capacity switches (`capacity: {process: switch, H_change: 360, switch_phase: 97}`).

| feedback | steady excess | dummies per chooser per round |
|---|---|---|
| real_plus_padding (v2) | **4.3 ± 0.3 %** | 2.2 |
| probe_uniform | 16.6 ± 2.5 % | 18.9 |
| real_only_iw | 26.2 ± 1.4 % | 0 |
| vanilla | 32 ± 5 % | — |

**Config diff:** `regretor_v2.feedback` ∈ {real_only_iw, probe_uniform}. These match the expectation of padding at a few % and the others at 20–40 %. Probe_uniform uses about 8× more dummies than padding.

## F3 Step 2: band
Panels (a) and (b) use hourly switches.

**(a) Excess, projection on vs off:** projection on gives **4.3 ± 0.3 %** (diff: none). Projection off gives **4.0 ± 0.6 %** (diff: `regretor_v2.learner_projection: false`).

**(b) Band violation:** without the in-learner projection, posted lists drift to max |log π/π̄| ≈ 6.5 by 2 h, against θ = 0.5. Lists clients actually use stay at exactly θ, because the client squeeze is still on.

**(c) Byzantine choosers:** 20 % of choosers (by traffic weight) skew their lists to colluders holding 10.1 % of capacity (`adversary: {kind: passive, frac: 0.1, beta_ch: 0.2}`). Static capacities; the extra excess is measured against `beta_ch: 0`.

| client squeeze | colluder share | extra excess |
|---|---|---|
| on (v2) | **11.0 ± 4.2 %** | +0.9 ± 3.9 pp |
| off (`regretor_v2.client_squeeze: false`) | **21.9 ± 1.8 %** | +36 ± 33 pp |

**Surprise (reported, not tuned):** the expected failure from removing the projection (excess up to ~30× optimum as the median degenerates) does **not** appear for v2 within 2 h. Excess is unchanged: 4.0 vs 4.3 %, CIs overlapping. The lists drift far outside the band, but the median reference, and so client behaviour, is not yet harmed. The earlier degeneration was seen with the original scheme's strongly adaptive learner over longer runs. This needs a longer v2 run to settle.

## F4 Step 3: cutoff and mix-back
Consensus weights used as true capacities (`network.capacity_source: consensus`). Fullness in panel (b) is over the 115 relays whose final reference share π̄ < 2.5·10⁻⁵ in the full-v2 run of the same seed.

| arm | excess | fullness of tiny relays |
|---|---|---|
| v2 | **1.88 ± 0.08 %** | 0.58 |
| no mix-back (`fs_alpha: 0`) | 1.87 ± 0.06 % | 0.58 |
| no cutoff (`min_share_cutoff: 0, padding_cutoff: false`) | 2.15 ± 0.01 % | 0.66 |
| neither | 2.15 ± 0.06 % | 0.66 |
| vanilla | 3.34 ± 0.28 % | 0.71 |
| oracle | 1.50 ± 0.04 % | 0.71 |

**Versus the expected values:** v2 is below vanilla, as expected. But "without the cutoff, well above vanilla" is **not** reproduced: without the cutoff it is 2.15 %, still below vanilla's 3.3 %. Mix-back has no measurable effect in this setting. Both may differ at 654 relays, where the heavy tail of near-zero-capacity relays is larger; not run.

## F5 Reference period
Step change: 25 % of capacity drops to ×0.2 at round 222 = 37 min (`capacity: {process: step, step_round: 222, step_frac: 0.25, step_mult: 0.2}`). The next hourly refresh is at 23 min after the step.

| arm | before step | 1–20 min after | 30–60 min after | last hour |
|---|---|---|---|---|
| v2, hourly ref (`ref_period: 360`) | 7.9 % | 36 ± 14 % | 14 ± 7 % | 15.5 ± 7.7 % |
| v2, 5-min ref | 2.9 % | 17.6 ± 5 % | **2.8 ± 0.9 %** | 2.8 % |
| vanilla | 19.8 % | 75 % | 19.3 % | 19.3 % |
| oracle | 1.5 % | 1.3 % | 1.3 % | 1.3 % |

The 5-minute reference recovers to near 2–3 % within 30–60 min, as expected. The hourly reference stays high, and still sits at ~15 % after its refresh.

## F6 Audits
Internal-buffering attacker with 5.3 % of capacity, readings forced to 0.1 (`adversary: {kind: internal_buffer, frac: 0.05}`).

| arm | attacker share of middle+exit selections | excess |
|---|---|---|
| vanilla | 5.1 ± 2.4 % | 19.5 % |
| v2, a = 0 | **83.2 ± 0.9 %** | 796 ± 250 % |
| v2, a = 0.2 (`audit_rate: 0.2`) | **5.5 ± 1.7 %** | 2.9 % |

These match the expected ~87 % vs ~5 %.

## Code changes
All are opt-in options in `regretor/schemes/regretor.py`, read with `.get()`; defaults preserve current behaviour:
- `fs_alpha`: the Fixed-Share share rate α; default `None` = 1/fs_horizon, as before;
- `learner_projection`: default true; false disables the in-learner KL projection;
- `client_squeeze`: default true; false means clients sample the posted list directly;
- new window-log fields `max_abslog_band_pi` and `max_abslog_band_sigma`, computed without randomness.

**Checks:**
- **Bit-for-bit:** three fixed-seed runs before vs after the change are **BIT-FOR-BIT IDENTICAL** across F, F*, excess, spread, padding, audits, attacker shares, ρ snapshot and latency histogram. The runs: v2 with switches, audits and buffering; v2 with consensus capacities; the original with a step change.
- **Tests:** `make test`: 24 passed.

## Skipped or changed vs the brief
- 300 relays instead of 654 for every figure, to fit the time budget.
- No per-figure smoke tests: everything was run directly as one batch.
- Expectation mismatches are noted under F1, F3 and F4 above. Nothing was tuned.
