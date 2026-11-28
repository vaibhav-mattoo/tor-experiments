# D7 (EXPLORATORY, tuning seeds 1000–1002): users' own circuits as feedback

**Requires a measurement primitive Tor does not have**: a relay that chooses a circuit's next hop would have to time that circuit's cells through the rest of the path (see shadow/DELTA_AGENT_PROMPT_4.md). Not a deployable result.

| version | static σ=0.67, joint (%) | drop 30–60, joint (%) | p90 RTT h3–4 (s) | RTT > 25 s h3–4 (%) | overloaded relays / seed | static σ=0.67, current (%) | drop 30–60, current (%) | favour f=0.2 mid/exit (%) | favour f=0.5 mid/exit (%) | favour f=0.8 mid/exit (%) | geo +50 ms mid/exit (%) | probe share sim (%) |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| Final (probes) | 7.78 ± 8.27 | 32.37 ± 56.63 | 31.57 ± 0.00 | 21.83 ± 9.99 | 19.7 ± 11.2 | 1.26 ± 0.05 | 1.32 ± 0.25 | 5.09 / 4.97 | 5.15 / 5.01 | 5.93 / 5.27 | 8.01 / 6.02 | 0.189 ± 0.009 |
| Final, users' circuits (no probes) | 7.44 ± 8.28 | 32.25 ± 56.97 | 31.57 ± 0.00 | 21.83 ± 9.99 | 19.7 ± 11.2 | 0.93 ± 0.04 | 1.21 ± 0.08 | 5.11 / 5.00 | 5.25 / 4.99 | 6.48 / 5.06 | 7.87 / 5.92 | 0.000 ± 0.000 |
