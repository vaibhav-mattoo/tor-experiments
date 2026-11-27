import sys, itertools, numpy as np, pandas as pd
from regretor.experiments import common
common.CACHE = common.os.path.join(common.RESULTS, "cache_eval")
from regretor.experiments.common import build, run_all
from regretor.metrics import hist_quantile
S = [1000, 1001, 1002]
B = {"time": {"rounds": 720}, "metrics": {"mi": False, "latency": True}, "directory": {"mismatch_sigma": 0.67}}
STEPC = {"capacity": {"process": "step", "step_round": 222, "step_frac": 0.25, "step_mult": 0.2}}
grid = [dict(estimator="baseline", probe_loss="geo_residual", geo_err=0.3, X_max=X, eta=e, q_min=q, w=w, baseline_alpha=a)
        for X, e, q, w, a in itertools.product((1.0, 1.5, 2.0), (10.0, 20.0, 30.0), (0.002, 0.02), (30, 15), (1.0, 0.5))]
cfgs, keys = [], []
for cond, cov in (("static", {}), ("step", STEPC)):
    for g in grid:
        for s in S:
            cfgs.append(build("small", B, cov, {"regretor_paper": g}, seed=s, scheme="regretor_paper")); keys.append((cond,) + tuple(g.values())[3:])
outs = run_all(cfgs, 11)
rows = {}
for k, o in zip(keys, outs):
    if "error" in o: print(k, o["traceback"][-800:]); continue
    r = rows.setdefault(k[1:], {})
    ex = o["excess"]
    if k[0] == "static":
        r.setdefault("static", []).append(100 * np.nanmean(ex[360:])); r.setdefault("p50", []).append(hist_quantile(o["lat_hist"], .5))
    else:
        r.setdefault("step", []).append(100 * np.nanmean(ex[222 + 180:222 + 360])); r.setdefault("pre", []).append(100 * np.nanmean(ex[150:222]))
df = pd.DataFrame([dict(X=k[0], eta=k[1], qmin=k[2], w=k[3], a=k[4], **{m: np.mean(v) for m, v in r.items()}) for k, r in rows.items()])
df["score"] = df.static + df.step
pd.set_option("display.width", 200); print(df.sort_values("score").round(3).to_string())
df.to_csv("/tmp/claude-1000/-home-vaibhav-optimal-locaware-loadbalancing/4e74c73f-b4e7-4110-9202-474db932e200/scratchpad/screen3.csv")
