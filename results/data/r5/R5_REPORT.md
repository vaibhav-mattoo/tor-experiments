# R5: guard fairness (drop, 5 report seeds; Ours: measurement phase after the 6-h warm-up; baselines: 4-h runs)

Rule: Report only (drop, 5 report seeds): guards fixed in the measurement phase for every scheme vs every scheme re-drawing all clients' guards hourly from its own guard weights.

| scheme | guards in the measurement phase | 30–60 min after drop, joint / old (%) | recovery joint (min) [seeds] | recovery old (min) [seeds] |
|---|---|---|---|---|
| Ours | fixed | 26.94 ± 3.02 / 16.44 ± 2.92 | – [0/5] | – [0/5] |
| Ours | re-drawn hourly | 26.60 ± 3.25 / 16.58 ± 3.04 | – [0/5] | – [0/5] |
| FlashFlow (24 h, all at once) | fixed | 62.51 ± 1.69 / 47.90 ± 0.85 | – [0/5] | – [0/5] |
| FlashFlow (24 h, all at once) | re-drawn hourly | 62.51 ± 1.69 / 47.90 ± 0.85 | – [0/5] | – [0/5] |
| FlashFlow (hourly, staggered) | fixed | 48.78 ± 2.38 / 35.41 ± 2.48 | – [0/5] | – [0/5] |
| FlashFlow (hourly, staggered) | re-drawn hourly | 48.78 ± 2.38 / 35.41 ± 2.48 | 143.00 ± 0.00 [5/5] | 143.00 ± 0.00 [5/5] |
| PeerFlow | fixed | 94.64 ± 19.25 / 58.83 ± 2.86 | 23.00 ± 0.00 [2/5] | 47.00 ± 66.63 [5/5] |
| PeerFlow | re-drawn hourly | 94.64 ± 19.25 / 58.83 ± 2.86 | 53.00 ± 55.12 [4/5] | 47.00 ± 66.63 [5/5] |

