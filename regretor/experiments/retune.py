"""Retune at 654 relays with realistic probes (0.0366 units): probe budget B for (a) and (b), (b) with the reference
taken as the median over all guards, and (b) at smaller η (one-step proposals saturate the band at η = 10).
Tuning seeds 1000-1002, static σ = 0.67, 4-h runs (the shared versions converge in hours). Fresh cache
results/cache_retune. Logs TV(reference, honest traffic-weighted mean list) per window.

python -m regretor.experiments.retune --jobs 11
"""
# NOTE: runs here are keyed without the VERSIONS parameters (B = 100 when simplify/retune ran, B = 250 for eta_check);
# final.build adds them to the key.
import argparse
import os

import numpy as np
import pandas as pd

from . import common
from . import eval as E
from . import paper as _paper  # noqa: F401  (importing paper/eval sets their caches; ours is set below)

common.CACHE = os.path.join(common.RESULTS, "cache_retune")
TUNE = [1000, 1001, 1002]
R4H = 4 * E.R1H
ARMS = []
for B in (100, 250, 500):
    ARMS += [(f"(a) B={B}", "ours_a", {"probe_budget": B}),
             (f"(b) B={B}", "ours_b", {"probe_budget": B}),
             (f"(b) B={B}, median of all guards", "ours_b", {"probe_budget": B, "committee_size": "all"})]
for eta in (1.0, 3.0):
    ARMS += [(f"(b) B=100, η={eta:g}", "ours_b", {"eta": eta}),
             (f"(b) B=100, η={eta:g}, median of all guards", "ours_b", {"eta": eta, "committee_size": "all"})]


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--jobs", type=int, default=11)
    a = ap.parse_args()
    from .final import run          # slimmed runs, reduced in workers
    groups = [((nm,), common.build("scaled", E.base(R4H, latency=False), E.S067, {"ours": ov}, seed=s, scheme=sc))
              for nm, sc, ov in ARMS for s in TUNE]
    res = run(groups, a.jobs)
    rows = []
    for nm, sc, ov in ARMS:
        os_ = res.get((nm,), [])
        r = dict(arm=nm, n=len(os_))
        for h0, h1 in ((1, 2), (3, 4)):
            r[f"excess_h{h0}_{h1}"], r[f"excess_h{h0}_{h1}_ci"] = E.ms([100 * np.nanmean(o["excess"][h0 * E.R1H:h1 * E.R1H]) for o in os_])
        for pos in ("mid", "exit"):
            r[f"tv_{pos}_h3_4"] = E.ms([100 * np.nanmean(o[f"tv_{pos}"][len(o[f"tv_{pos}"]) * 3 // 4:]) for o in os_])[0]
        r["probe_traffic_pct"] = E.ms([100 * o["probe_frac"] for o in os_])[0]
        rows.append(r)
    df = pd.DataFrame(rows)
    os.makedirs(os.path.join(common.DATA_DIR, "final"), exist_ok=True)
    df.to_csv(os.path.join(common.DATA_DIR, "final", "tab_retune_654.csv"), index=False)
    pd.set_option("display.width", 250)
    print(df.round(2).to_string(index=False))


if __name__ == "__main__":
    main()
