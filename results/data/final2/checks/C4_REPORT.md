# C4: recovery on both metrics (30-min pre-drop window, 10 seeds)

Rule: Recovery = minutes after the drop until the 1-min excess stays within 1.5× the mean over the 30 min before the drop; on both metrics.

| scheme | recovery, joint (min) [seeds] | recovery, old metric (min) [seeds] |
|---|---|---|
| Ours | – [0/10] | 46.50 ± 0.84 [10/10] |
| FlashFlow | – [0/10] | – [0/10] |
| PeerFlow | 30.25 ± 17.14 [8/10] | 23.00 ± 0.00 [9/10] |
| Tor (sbws, 5-day averaging) | 23.00 ± 0.00 [6/10] | 23.00 ± 0.00 [6/10] |
| CAR | 67.00 [1/10] | 23.00 ± 0.00 [3/10] |
| PredicTor | 23.00 ± 0.00 [10/10] | 23.00 ± 0.00 [10/10] |
| CLAPS | 23.00 ± 0.00 [7/10] | 23.00 ± 0.00 [10/10] |
| Tor (fixed weights) | 23.00 ± 0.00 [8/10] | 23.00 ± 0.00 [10/10] |
| FlashFlow, staggered every 1 h | – [0/10] | – [0/10] |
| FlashFlow, staggered every 4 h | – [0/10] | – [0/10] |
| FlashFlow, staggered every 24 h | – [0/10] | – [0/10] |


## Why recovery is slower than round 3's (23 min): stepwise from the round-3 version (report seeds)

| version | recovery old (min) [seeds] | recovery joint (min) [seeds] | 30–60 min old (%) |
|---|---|---|---|
| A0: round-3 D6 + guard emulation | 37.00 ± 1.39 [10/10] | – [0/10] | 3.10 ± 0.21 |
| A1: + coverage r = 15 | 47.00 ± 0.67 [10/10] | – [0/10] | 2.36 ± 0.02 |
| A2: + validity rule = final | 46.50 ± 0.84 [10/10] | – [0/10] | 2.36 ± 0.01 |


## F9 ablation (5 seeds), recovery column

| arm | recovery (min) [seeds] |
|---|---|
| final | 46.00 ± 0.88 [5/5] |
| − band (no step limit) | 31.40 ± 17.77 [5/5] |
| − median-of-means (k = 1) | 51.60 ± 2.72 [5/5] |
| − geo-correction | 52.20 ± 2.69 [5/5] |
| − coverage fix | 38.40 ± 2.86 [5/5] |
| − log-utilisation (delay loss, η = 10) | – [0/5] |
| − committee-only probing (all relays probe) | 37.80 ± 0.56 [5/5] |

