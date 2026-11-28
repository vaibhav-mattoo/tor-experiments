"""Step 1 before the final campaign: (a) and (b) at η ∈ {3, 10}, B = 250, 654 relays, tuning seeds 1000-1002.
Static excess (hours 3-4 of 4 h), excess 30-60 min after the capacity drop, capture with 20 % dishonest choosers
(persistent, extreme; 4 h, hours 1-4), guard guessing at n = 200 / 1000, TV(median, honest mean), reference
poisoning (accomplices' reference share vs the all-honest run). Cache results/cache_retune.

python -m regretor.experiments.eta_check --jobs 11
"""
# NOTE: runs here are keyed without the VERSIONS parameters (B = 100 when simplify/retune ran, B = 250 for eta_check);
# final.build adds them to the key.
import argparse
import os

import numpy as np
import pandas as pd

from . import common
from . import eval as E
from . import final as F

common.CACHE = os.path.join(common.RESULTS, "cache_retune")
TUNE = [1000, 1001, 1002]
R4H = 4 * E.R1H
ARMS = [(f"({v[-1]}) η={eta:g}", v, {"eta": eta}) for v in ("ours_a", "ours_b") for eta in (3.0, 10.0)]
COND = {"static": (R4H, [E.S067], {"list_log": True}),
        "drop": (E.R2H, [E.S067, E.STEPC], {}),
        "honest": (R4H, [E.S067, {"adversary": dict(F.ADV_CAP, beta_ch=0.0)}], {}),
        "persistent": (R4H, [E.S067, {"adversary": dict(F.ADV_CAP, byz_strategy="persistent")}], {}),
        "extreme": (R4H, [E.S067, {"adversary": dict(F.ADV_CAP, byz_strategy="extreme")}], {})}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--jobs", type=int, default=11)
    a = ap.parse_args()
    groups = [((nm, cn), common.build("scaled", E.base(r, latency=False), *ex, {"ours": dict(ov, **lo)}, seed=s, scheme=v))
              for nm, v, ov in ARMS for cn, (r, ex, lo) in COND.items() for s in TUNE]
    res = F.run(groups, a.jobs)
    rows = []
    for nm, v, ov in ARMS:
        g = lambda c: res.get((nm, c), [])
        th = 0.25 if v == "ours_a" else 0.0
        r = dict(arm=nm)
        r["static_h3_4"] = E.ms([100 * np.nanmean(o["excess"][3 * E.R1H:]) for o in g("static")])
        r["static_h1_2"] = E.ms([100 * np.nanmean(o["excess"][E.R1H:2 * E.R1H]) for o in g("static")])
        r["drop_30_60"] = E.ms([100 * np.nanmean(o["excess"][E.STEP + 180:E.STEP + 360]) for o in g("drop")])
        for st in ("persistent", "extreme"):
            r[f"capture_{st}"] = E.ms([F.share(o, slice(E.R1H, None)) for o in g(st)])
        r["capacity"] = (F.cap_of(g("persistent")), np.nan)
        r["guess_200"] = E.ms([100 * o["guess"].loc[200, "top1"] for o in g("static")])
        r["guess_1000"] = E.ms([100 * o["guess"].loc[1000, "top1"] for o in g("static")])
        r["tor_guess"] = (100 * float(np.mean([o["guess"].loc[200, "vanilla_top1"] for o in g("static")])), np.nan)
        r["tv_mid"] = E.ms([100 * np.nanmean(o["tv_mid"][len(o["tv_mid"]) // 2:]) for o in g("static")])
        r["tv_exit"] = E.ms([100 * np.nanmean(o["tv_exit"][len(o["tv_exit"]) // 2:]) for o in g("static")])
        hon = {o["cfg"]["seed"]: o for o in g("honest")}
        refA = lambda o: float(np.mean([np.sum(w["refA_mid"]) for w in o["scheme_stats"]["wlog"][len(o["scheme_stats"]["wlog"]) // 2:]]))
        r["refA_attacked"] = E.ms([100 * refA(o) for o in g("persistent")])
        r["refA_honest"] = E.ms([100 * refA(o) for o in g("honest")])
        dec = [F.decompose(o, hon[o["cfg"]["seed"]], theta=th) for o in g("persistent") if o["cfg"]["seed"] in hon]
        r["thm64_violated_seeds"] = (sum(d["lhs"][-1] > d["bound"][-1] for d in dec), np.nan)
        r["corrected_violated_seeds"] = (sum(np.any(d["lhs"] > d["bound_corrected"]) for d in dec), np.nan)
        rows.append(r)
    flat = pd.DataFrame([{k: (v[0] if isinstance(v, tuple) else v) for k, v in r.items()} for r in rows])
    os.makedirs(os.path.join(common.DATA_DIR, "final"), exist_ok=True)
    flat.to_csv(os.path.join(common.DATA_DIR, "final", "tab_eta_check.csv"), index=False)
    print("654 relays, B = 250, tuning seeds (n = 3), mean ± 95% CI")
    for k in rows[0]:
        if k == "arm":
            continue
        print(f"{k:26s}" + "".join(f"{r[k][0]:>12.2f} ± {r[k][1]:5.2f}" if not np.isnan(r[k][1]) else f"{r[k][0]:>20.2f}" for r in rows))
    print(" " * 26 + "".join(f"{r['arm']:>20s}" for r in rows))


if __name__ == "__main__":
    main()
