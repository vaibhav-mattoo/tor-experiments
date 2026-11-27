import numpy as np, pandas as pd
from regretor.experiments import common
common.CACHE = common.os.path.join(common.RESULTS, "cache_eval")
from regretor.experiments.common import build, run_all
from regretor.metrics import hist_quantile
S = [1000, 1001, 1002]
B = {"time": {"rounds": 720}, "metrics": {"mi": False, "latency": True}}
STEPC = {"capacity": {"process": "step", "step_round": 222, "step_frac": 0.25, "step_mult": 0.2}}
cfgs, keys = [], []
for cond, cov in (("s067", {"directory": {"mismatch_sigma": 0.67}}), ("s0", {"directory": {"mismatch_sigma": 0.0}}),
                  ("step", {**STEPC, "directory": {"mismatch_sigma": 0.67}})):
    for eta in (10.0, 20.0, 40.0):
        for w in (15, 30):
            for s in S:
                cfgs.append(build("scaled", B, cov, {"ours": {"eta": eta, "w": w}}, seed=s, scheme="ours")); keys.append((cond, eta, w))
    for sc in ("vanilla", "oracle"):
        for s in S:
            cfgs.append(build("scaled", B, cov, seed=s, scheme=sc)); keys.append((cond, sc, 0))
outs = run_all(cfgs, 11)
rows = {}
for k, o in zip(keys, outs):
    if "error" in o: print(k, o["traceback"][-600:]); continue
    ex = o["excess"]
    v = 100 * np.nanmean(ex[222 + 180:222 + 360]) if k[0] == "step" else 100 * np.nanmean(ex[360:])
    rows.setdefault(k, []).append((v, hist_quantile(o["lat_hist"], .5), o["wall_s"]))
for k, v in rows.items():
    v = np.array(v); print(k, np.round(v.mean(0), 3))
