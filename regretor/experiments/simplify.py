"""Stage 1: is 'aggregate everywhere' (version c) a safe simplification of the design? Tuning seeds 1000-1002,
300 relays, fresh cache results/cache_simplify. Versions (regretor/schemes/__init__.py VERSIONS):
  a  per-guard lists (θ1 = 0.25), budget, witnesses
  b  shared reference at guards (θ1 = 0, proposals in band 0.25)
  c  aggregate everywhere: clients sample the reference at both positions; no budget, no witnesses
All with realistic probes (0.0366 units) at B = 100.

python -m regretor.experiments.simplify --jobs 11
"""
# NOTE: runs here are keyed without the VERSIONS parameters (B = 100 when simplify/retune ran, B = 250 for eta_check);
# final.build adds them to the key.
import argparse
import os

import numpy as np
import pandas as pd

from . import common

from . import paper as _paper  # noqa: F401,E402  (importing paper/eval sets their caches; ours is set below)
from .eval import R1H, R12H, S067, STEP, STEPC, SWITCH, base, ms  # noqa: E402

common.CACHE = os.path.join(common.RESULTS, "cache_simplify")   # must come after the eval import

TUNE = [1000, 1001, 1002]
SC = "small"
VERS = {"ours_a": "(a) per-guard lists", "ours_b": "(b) shared reference at guards", "ours_c": "(c) aggregate everywhere",
        "ours_c1": "(c') aggregate, one-step proposals"}
S0 = {"directory": {"mismatch_sigma": 0.0}}
CAP = {"persistent": {"byz_strategy": "persistent"},
       "bait-and-switch": {"byz_strategy": "bait_switch", "byz_switch_round": R1H},
       "extreme": {"byz_strategy": "extreme"}}
OUT = "results/data/simplify"


def cfgs():
    out = []
    for v in VERS:
        for s in TUNE:
            b = lambda *ov, r=720: common.build(SC, base(r, latency=False), *ov, seed=s, scheme=v)
            out.append(((v, "static0"), b(S0)))
            out.append(((v, "static"), b(S067, {"ours": {"list_log": True}})))
            out.append(((v, "drop"), b(S067, STEPC)))
            out.append(((v, "12h"), b(S067, SWITCH, r=R12H)))
            for nm, st in CAP.items():
                out.append(((v, "cap:" + nm), b(S067, {"adversary": dict({"kind": "passive", "frac": 0.1, "beta_ch": 0.2}, **st)})))
    return out


def wl(o, key):
    return np.array([r.get(key, np.nan) for r in o["scheme_stats"]["wlog"]], float)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--jobs", type=int, default=11)
    a = ap.parse_args()
    from .paper import guess_attack
    cs = cfgs()
    outs = common.run_all([c for _, c in cs], a.jobs, verbose=True)
    res = {}
    for (k, _), o in zip(cs, outs):
        res.setdefault(k, []).append(o)
    rows = []
    for v, nm in VERS.items():
        r = dict(version=nm)
        r["excess_s0"] = ms([100 * np.nanmean(o["excess"][R1H:]) for o in res[(v, "static0")]])
        r["excess_s067"] = ms([100 * np.nanmean(o["excess"][R1H:]) for o in res[(v, "static")]])
        r["excess_drop"] = ms([100 * np.nanmean(o["excess"][STEP + 180:STEP + 360]) for o in res[(v, "drop")]])
        for h0 in (0, 3, 6, 9):
            r[f"excess_12h_{h0}-{h0 + 3}h"] = ms([100 * np.nanmean(o["excess"][h0 * R1H:(h0 + 3) * R1H]) for o in res[(v, "12h")]])
        for cn in CAP:
            r[f"capture_{cn}"] = ms([100 * np.nanmean(((o["att_mid"] + o["att_exit"]) / 2)[R1H:]) for o in res[(v, "cap:" + cn)]])
        g = [pd.DataFrame(guess_attack(o, ns=(200, 1000))).set_index("n") for o in res[(v, "static")]]
        r["guess_n200"] = ms([100 * d.loc[200, "top1"] for d in g])
        r["guess_n1000"] = ms([100 * d.loc[1000, "top1"] for d in g])
        r["tor_guess"] = (100 * float(np.mean([d.loc[200, "vanilla_top1"] for d in g])), np.nan)
        for pos in ("mid", "exit"):
            r[f"tv_{pos}_static"] = ms([100 * np.nanmean(wl(o, f"tv_ref_{pos}")[len(wl(o, f'tv_ref_{pos}')) // 2:]) for o in res[(v, "static")]])
            r[f"tv_{pos}_12h"] = ms([100 * np.nanmean(wl(o, f"tv_ref_{pos}")) for o in res[(v, "12h")]])
        rows.append(r)
    cap = 100 * float(np.mean([o["c0"][o["A"]].sum() / o["c0"].sum() for o in res[("ours_a", "cap:persistent")]]))
    os.makedirs(OUT, exist_ok=True)
    flat = [{k: (v[0] if isinstance(v, tuple) else v) for k, v in r.items()} |
            {k + "_ci": v[1] for k, v in r.items() if isinstance(v, tuple)} for r in rows]
    pd.DataFrame(flat).to_csv(os.path.join(OUT, "stage1.csv"), index=False)
    print(f"\nStage 1 — 300 relays, tuning seeds {TUNE}, mean ± 95% CI (n = 3). Accomplices' capacity {cap:.2f}%. "
          "TV in % of choices.")
    keys = [k for k in rows[0] if k != "version"]
    print(f"{'metric':26s}" + "".join(f"{r['version']:>34s}" for r in rows))
    for k in keys:
        print(f"{k:26s}" + "".join(f"{r[k][0]:>26.2f} ± {r[k][1]:5.2f}" if not np.isnan(r[k][1]) else f"{r[k][0]:>34.2f}"
                                   for r in rows))


if __name__ == "__main__":
    main()
