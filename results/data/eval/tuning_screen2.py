import sys, numpy as np, pandas as pd
from regretor.experiments import common
common.CACHE = common.os.path.join(common.RESULTS, "cache_eval")
from regretor.experiments.common import build, run_all
from regretor.metrics import hist_quantile
S = [1000, 1001, 1002]
B = {"time": {"rounds": 720}, "metrics": {"mi": False, "latency": True}, "directory": {"mismatch_sigma": 0.67}}
grid = []
for pl, extra in (("queueing_only", {}), ("congestion", {}), ("geo_residual", {"geo_err": 0.0}), ("geo_residual", {"geo_err": 0.3})):
    for X in (1.5, 1.0):
        for eta in (3.0, 10.0, 30.0, 100.0):
            for est in ("baseline", "iw"):
                grid.append(dict(feedback="probes", estimator=est, X_max=X, eta=eta, probe_loss=pl, **extra))
cfgs, keys = [], []
for g in grid:
    for s in S:
        cfgs.append(build("small", B, {"regretor_paper": g}, seed=s, scheme="regretor_paper")); keys.append(tuple(g.values()))
outs = run_all(cfgs, 11)
rows = {}
for k, o in zip(keys, outs):
    if "error" in o: print(k, o["traceback"][-800:]); continue
    r = rows.setdefault(k, {"ex": [], "p50": []})
    r["ex"].append(100 * np.nanmean(o["excess"][360:])); r["p50"].append(hist_quantile(o["lat_hist"], .5))
df = pd.DataFrame([dict(k=" ".join(map(str, k[1:])), ex=np.mean(v["ex"]), p50=np.mean(v["p50"])) for k, v in rows.items()])
pd.set_option("display.width", 200); print(df.round(3).to_string())
