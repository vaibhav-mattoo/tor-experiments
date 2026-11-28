# D5: theory checks on logged runs

## (i) Does each logutil update decrease Ψ = Σ_u c_u (ρ_u ln ρ_u − ρ_u)?

Ψ is evaluated at the expected loads (guard load + N × reference shares) before and after each position's reference update. Static runs use the final version with own guards (iii), seeds 3000–3009. The 24-h runs use c-cp median (D4), seeds 3000–3004.

| runs | n | Ψ rises (mid) (% of updates) | median relative change (mid) | rises after hour 1 (mid) (%) | Ψ rises (exit) (% of updates) | median relative change (exit) | rises after hour 1 (exit) (%) | TV to optimum, mid (h3–4) | TV to optimum, exit (h3–4) | TV to optimum, pool (h3–4) |
|---|---|---|---|---|---|---|---|---|---|---|
| D6 static σ=0.67 (own guards, headline) | 10 | 38.8542 | -0.0 | 48.3333 | 44.375 | -0.0 | 49.0278 | 0.027 ± 0.002 | 0.018 ± 0.001 | 0.021 ± 0.001 |
| D6 static σ=0 (own guards, headline) | 10 | 39.0625 | -0.0 | 47.5 | 48.4375 | -0.0 | 49.4444 | 0.028 ± 0.001 | 0.016 ± 0.000 | 0.022 ± 0.001 |
| D4 24 h: SWITCH, guards never expire | 5 | 23.5069 | -0.0002 | 24.4928 | 30.5208 | -0.0002 | 31.3768 | 0.099 ± 0.008 | 0.040 ± 0.010 | 0.068 ± 0.004 |
| D4 24 h: SWITCH, guards rotate every 4 h | 5 | 19.9306 | -0.0003 | 20.7609 | 30.1389 | -0.0001 | 30.9783 | 0.097 ± 0.005 | 0.040 ± 0.010 | 0.067 ± 0.004 |
| D4 24 h: SWITCH, guards rotate every 1 h | 5 | 16.6319 | -0.0003 | 17.3551 | 29.3403 | -0.0002 | 30.2174 | 0.106 ± 0.010 | 0.040 ± 0.010 | 0.071 ± 0.006 |
| D4 24 h: static capacity, guards never expire | 5 | 47.3264 | -0.0 | 49.3478 | 47.7083 | -0.0 | 49.3116 | 0.031 ± 0.003 | 0.019 ± 0.001 | 0.024 ± 0.002 |


**Reading.**
- **Ψ does not decrease at every update.**
  - Static runs: it rises in about 39 % of middle updates and 44–48 % of exit updates.
  - After the first hour this rises to 48–49 %, and the median relative change is 0.
  - At the fixed point the update is noise-driven and Ψ fluctuates around its minimum; a per-step descent lemma is false for this update.
- **Under hourly capacity switching Ψ rises in only 17–31 % of updates.** The update mostly descends while it tracks change.
- The claim that can hold is descent away from the fixed point, in expectation, with a noise floor set by probe noise and the ±θ_p band.

## (ii) Distance from the converged reference to the water-filling optimum (given guard load)

See the 'TV to optimum' columns above.
- **Static, hours 3–4:** TV 0.027 (middle), 0.018 (exit), 0.021 (pool load).
- **24 h under switching:** 0.10 / 0.04 / 0.07 on average, rising to 0.31 at the middle position by hour 24. That is the starvation trap, D4.

## (iii) Drift lemma for the final version (median aggregate; 12-h and capture runs of D6)

| run | seeds | step_viol_seeds_A | cum_ratio_max_A | step_viol_seeds_rand | cum_ratio_max_rand | maj_fail_frac | hon_seats_min |
|---|---|---|---|---|---|---|---|
| 12 h β=0.0 | 10 | 0 | 0.9433 | 0 | 0.943 | 0.0 | 1.0 |
| 12 h β=0.2 | 10 | 0 | 0.9387 | 0 | 0.9375 | 0.0 | 0.63 |
| capture honest | 10 | 0 | 0.9433 | 0 | 0.943 | 0.0 | 1.0 |
| capture persistent | 10 | 0 | 0.9387 | 0 | 0.9375 | 0.0 | 0.62 |
| capture bait-and-switch | 10 | 0 | 0.9387 | 0 | 0.9375 | 0.0 | 0.62 |
| capture extreme β=0.2 | 10 | 0 | 0.9387 | 0 | 0.9375 | 0.0 | 0.62 |
| capture extreme β=0.3 | 10 | 0 | 0.9391 | 0 | 0.9368 | 0.0069 | 0.5 |


**No per-step violation in any run, at the accomplices or at random relays.**
- The largest cumulative ratio is 0.94, which is below 1.
- Honest members hold at least 50 % of seats everywhere. At extreme β = 0.3 the minimum is exactly 0.50, and a majority failure occurs in 0.7 % of updates; the drift lemma's precondition fails there.
- That matches the β = 0.3 capture result: 15.9 ± 8.5 % with seed blow-ups.

## (iv) The committee's implied loss vs the true loss

ℓ̃_t(u) = −(1/η) ln(π̄_{t+1}(u)/π̄_t(u)), centred (reference-weighted mean 0). True loss ℓ_t(u) = ln(ρ(u)/ρ̄) with ρ(u) the utilisation estimate of u's true window-average queueing delay (no geo error, no probe noise, clipped as members clip), centred. Eℓ̃ and Eℓ are per-relay time averages over the logged updates. Because proposals are projected into ±θ_p, |ℓ̃| ≤ θ_p/η = 0.25 per step, so the gap is also shown against ℓ clipped to that band. Negative 'attacker relays' values mean the committee treats the attacker's relays as better than they are (it grows their share).

| version | condition | position | mean |Eℓ̃ − ℓ| | share-weighted mean | max |Eℓ̃ − ℓ| | mean / max vs band-clipped ℓ | per-update mean |ℓ̃ − ℓ| | per-update, band-clipped | attacker relays: mean (Eℓ̃ − ℓ) |
|---|---|---|---|---|---|---|---|---|---|
| Final (median-of-means) | extreme capture β=0.2 | middle | 0.156 ± 0.019 | 0.064 ± 0.004 | 3.551 ± 0.030 | 0.077 / 0.341 | 0.175 ± 0.018 | 0.091 ± 0.003 | -0.126 ± 0.016 |
| Final (median-of-means) | extreme capture β=0.2 | exit | 0.060 ± 0.013 | 0.041 ± 0.007 | 0.920 ± 0.653 | 0.054 / 0.245 | 0.068 ± 0.012 | 0.062 ± 0.007 | -0.091 ± 0.017 |
| Final (median-of-means) | favour f=0.5 | middle | 0.078 ± 0.004 | 0.027 ± 0.002 | 3.395 ± 0.165 | 0.049 / 0.284 | 0.098 ± 0.004 | 0.063 ± 0.001 | -0.047 ± 0.013 |
| Final (median-of-means) | favour f=0.5 | exit | 0.022 ± 0.001 | 0.014 ± 0.001 | 0.223 ± 0.031 | 0.022 / 0.208 | 0.037 ± 0.001 | 0.036 ± 0.001 | -0.002 ± 0.010 |
| Final (median-of-means) | none | middle | 0.081 ± 0.006 | 0.027 ± 0.002 | 3.496 ± 0.054 | 0.048 / 0.297 | 0.099 ± 0.005 | 0.062 ± 0.001 | – |
| Final (median-of-means) | none | exit | 0.022 ± 0.001 | 0.014 ± 0.001 | 0.234 ± 0.015 | 0.022 / 0.215 | 0.036 ± 0.001 | 0.036 ± 0.001 | – |
| c-cp median (no median-of-means) | extreme capture β=0.2 | middle | 0.248 ± 0.025 | 0.061 ± 0.004 | 3.651 ± 0.010 | 0.084 / 0.417 | 0.273 ± 0.024 | 0.105 ± 0.004 | -0.088 ± 0.033 |
| c-cp median (no median-of-means) | extreme capture β=0.2 | exit | 0.089 ± 0.008 | 0.039 ± 0.006 | 3.768 ± 0.036 | 0.056 / 0.403 | 0.108 ± 0.008 | 0.075 ± 0.006 | -0.105 ± 0.034 |
| c-cp median (no median-of-means) | favour f=0.5 | middle | 0.319 ± 0.036 | 0.242 ± 0.029 | 3.618 ± 0.020 | 0.128 / 0.384 | 0.350 ± 0.035 | 0.158 ± 0.009 | -0.144 ± 0.040 |
| c-cp median (no median-of-means) | favour f=0.5 | exit | 0.362 ± 0.079 | 0.293 ± 0.039 | 3.709 ± 0.034 | 0.160 / 0.427 | 0.386 ± 0.080 | 0.187 ± 0.017 | -0.128 ± 0.102 |
| c-cp median (no median-of-means) | none | middle | 0.168 ± 0.016 | 0.030 ± 0.002 | 3.686 ± 0.010 | 0.055 / 0.450 | 0.200 ± 0.015 | 0.083 ± 0.002 | – |
| c-cp median (no median-of-means) | none | exit | 0.050 ± 0.006 | 0.017 ± 0.001 | 3.813 ± 0.016 | 0.028 / 0.447 | 0.078 ± 0.005 | 0.056 ± 0.001 | – |


**Reading.**
- **Median-of-means halves the gap between the implied and the true loss without attack.** Mean |Eℓ̃ − ℓ| at the middle position falls from 0.168 to 0.081.
- **Under favour-new at f = 0.5 the gap shrinks fourfold, from 0.319 to 0.078.**
  - Without median-of-means the attacker's relays look 0.14 better than they are.
  - With it, 0.05 better. The committee then sees the network about as it does without an attack.
- **Under extreme capture (β = 0.2) the attacker's relays still look 0.09–0.13 better.** This is the poisoning that Theorem 6.4 bounds.
- **The large maxima (about 3.5) come from a few relays whose true log-utilisation lies far outside the band.** These are mostly near-idle or saturated relays.
  - The committee can move them only θ_p/η = 0.25 per update.
  - Against the band-clipped true loss, the maximum is about 0.3.
