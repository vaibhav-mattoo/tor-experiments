# D5 addition: the committee's implied loss vs the true loss (seeds 3000–3009, consensus guards, hours 3–4; capture runs hours 3–6)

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
