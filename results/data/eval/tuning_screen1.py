import sys, itertools, numpy as np, pandas as pd
from regretor.experiments import common
common.CACHE = common.os.path.join(common.RESULTS, "cache_eval")
from regretor.experiments.common import build, run_all
from regretor.metrics import hist_quantile
S = [1000, 1001, 1002]
B = {"time": {"rounds": 720}, "metrics": {"mi": False, "latency": True}, "directory": {"mismatch_sigma": 0.67}}
grid = []
for fb, est in (("exact", "iw"), ("probes", "baseline")):
    for X in (10.0, 1.5, 0.5):
        for eta in (0.3, 3.0, 30.0, 300.0):
            for pl in ("full_delay", "queueing_only"):
                grid.append(dict(feedback=fb, estimator=est, X_max=X, eta=eta, probe_loss=pl))
cfgs, keys = [], []
for g in grid:
    for s in S:
        cfgs.append(build("small", B, {"regretor_paper": g}, seed=s, scheme="regretor_paper")); keys.append(tuple(g.values()))
for sc in ("vanilla", "oracle", "regretor_paper"):
    for s in S:
        cfgs.append(build("small", B, seed=s, scheme=sc)); keys.append((sc,))
outs = run_all(cfgs, 11)
rows = {}
for k, o in zip(keys, outs):
    if "error" in o: print(k, o["error"]); continue
    r = rows.setdefault(k, {"ex": [], "p50": [], "p90": []})
    r["ex"].append(100 * np.nanmean(o["excess"][360:])); r["p50"].append(hist_quantile(o["lat_hist"], .5)); r["p90"].append(hist_quantile(o["lat_hist"], .9))
df = pd.DataFrame([dict(k=" ".join(map(str, k)), ex=np.mean(v["ex"]), p50=np.mean(v["p50"]), p90=np.mean(v["p90"])) for k, v in rows.items()])
pd.set_option("display.width", 200); print(df.round(3).to_string())
