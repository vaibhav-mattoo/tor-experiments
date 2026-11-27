"""Shared reference at guards (θ1 = 0, committee median of proposals): proposal band × reference period, against
the per-guard band θ1 = 0.25. Realistic probes (0.0366 units, B = 100). Tuning seeds, 300 relays.
Conditions: static σ = 0.67 (hour 2), capacity drop (30-60 min after), capture β = 0.2 (hour 2).

python -m regretor.experiments.shared_sweep --jobs 11
"""
import argparse

import numpy as np

from . import common
from .eval import R1H, S067, STEP, STEPC, base

TUNE = [1000, 1001, 1002]
REAL = {"probe_size": 0.0366, "probe_budget": 100}
ARMS = {"θ1 = 0.25 (per-guard band)": dict(REAL)}
for thp in (0.25, 0.5, 1.0):
    for per in (15, 30):
        ARMS[f"shared, band {thp:g}, every {per * 10 / 60:g} min"] = dict(REAL, theta_guard=0.0, ref_theta_guard=thp, ref_period=per)
COND = {"static": [S067], "drop": [S067, STEPC], "capture": [S067, {"adversary": {"kind": "passive", "frac": 0.1, "beta_ch": 0.2}}]}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--jobs", type=int, default=11)
    ap.add_argument("--scale", default="small")
    a = ap.parse_args()
    keys, cfgs = [], []
    for nm, ov in ARMS.items():
        for cond, extra in COND.items():
            for s in TUNE:
                keys.append((nm, cond))
                cfgs.append(common.build(a.scale, base(720, latency=False), *extra, {"ours": ov}, seed=s, scheme="ours"))
    outs = common.run_all(cfgs, a.jobs, verbose=False)
    res = {}
    for k, o in zip(keys, outs):
        nm, cond = k
        if cond == "static":
            v = 100 * np.nanmean(o["excess"][R1H:])
        elif cond == "drop":
            v = 100 * np.nanmean(o["excess"][STEP + 180:STEP + 360])
        else:
            v = 100 * np.nanmean(((o["att_mid"] + o["att_exit"]) / 2)[R1H:])
        res.setdefault(k, []).append(v)
    print(f"{'arm':40s} {'static':>8s} {'after drop':>11s} {'capture':>8s}   (tuning seeds, {a.scale})")
    for nm in ARMS:
        print(f"{nm:40s} " + " ".join(f"{np.mean(res[(nm, c)]):8.2f}" + ("   " if c == "drop" else "") for c in COND))


if __name__ == "__main__":
    main()
