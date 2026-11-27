"""Where does the remaining gap to optimal go? Decomposition of 'ours' at a given consensus error σ, plus the
probe-budget sweep at the realistic probe size (6 KB = 0.0366 message units, E2). Tuning seeds, 300 relays.

python -m regretor.experiments.gap_decomp --sigma 0 --jobs 11
"""
import argparse

import numpy as np

from . import common
from .eval import base

TUNE = [1000, 1001, 1002]
PS_REAL = 0.0366

ARMS = {
    "ours": {},
    "exact losses": {"feedback": "exact"},
    "no probe load": {"probe_size": 0.0},
    "no geo error": {"geo_err": 0.0},
    "shared reference": {"theta_guard": 0.0, "ref_theta_guard": 0.25},
    "exact + no probe load": {"feedback": "exact", "probe_size": 0.0},
    "realistic probes, B=250": {"probe_size": PS_REAL},
    "realistic probes, B=100": {"probe_size": PS_REAL, "probe_budget": 100},
    "realistic probes, B=50": {"probe_size": PS_REAL, "probe_budget": 50},
    "realistic, B=100, shared ref": {"probe_size": PS_REAL, "probe_budget": 100, "theta_guard": 0.0, "ref_theta_guard": 0.25},
    "realistic, B=50, shared ref": {"probe_size": PS_REAL, "probe_budget": 50, "theta_guard": 0.0, "ref_theta_guard": 0.25},
}
OTHERS = ["oracle", "peerflow", "flashflow"]


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--sigma", type=float, default=0.0)
    ap.add_argument("--scale", default="small")
    ap.add_argument("--arms", nargs="*", default=list(ARMS))
    ap.add_argument("--seeds", nargs="+", type=int, default=TUNE)
    ap.add_argument("--jobs", type=int, default=11)
    a = ap.parse_args()
    sig = {"directory": {"mismatch_sigma": a.sigma}}
    keys, cfgs = [], []
    for nm in a.arms:
        for s in a.seeds:
            keys.append(nm)
            cfgs.append(common.build(a.scale, base(720, latency=False), sig, {"ours": ARMS[nm]}, seed=s, scheme="ours"))
    for sc in OTHERS:
        for s in a.seeds:
            keys.append(sc)
            cfgs.append(common.build(a.scale, base(720, latency=False), sig, seed=s, scheme=sc))
    outs = common.run_all(cfgs, a.jobs, verbose=False)
    print(f"σ = {a.sigma}, scale {a.scale}, seeds {a.seeds}; excess in hour 2 (%), mean ± 95% CI")
    rows = {}
    for k, o in zip(keys, outs):
        ex = o["excess"]
        rows.setdefault(k, []).append(100 * np.nanmean(ex[len(ex) // 2:]))
    for k, v in rows.items():
        v = np.array(v)
        h = 1.96 * v.std(ddof=1) / np.sqrt(len(v)) if len(v) > 1 else np.nan
        print(f"  {k:32s} {v.mean():6.2f} ± {h:4.2f}   ({', '.join(f'{x:.2f}' for x in v)})")


if __name__ == "__main__":
    main()
