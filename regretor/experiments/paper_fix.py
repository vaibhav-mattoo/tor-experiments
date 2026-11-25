"""Estimator / loss-scale fixes (opt-in): A = q_min 0.02, B = control-variate baseline estimator, C = X_max 1.5 s.
η tuned on seeds 1000-1004 (excess in the hour after the step), then reported on seeds 3000-3004.
python -m regretor.experiments.paper_fix --jobs 11
"""
import argparse, json, os
import numpy as np
import pandas as pd
from .common import build
from .paper import DATAD, PAPER, STEP, STEPC, TUNE_SEEDS, SEEDS_B, base, ms, pp, run, tail, wl

ARMS = {"default": {}, "A": dict(q_min=0.02), "B": dict(estimator="baseline"), "C": dict(X_max=1.5),
        "B+C": dict(estimator="baseline", X_max=1.5), "A+B+C": dict(q_min=0.02, estimator="baseline", X_max=1.5)}
ETAS = [0.3, 1.0, 3.0, 10.0]


def cfgs(seeds, etas):
    return [((a, e), build("small", base(), STEPC, pp(eta=e, stability_log=True, accuracy_log=True, **ov), seed=s, scheme=PAPER))
            for a, ov in ARMS.items() for e in etas[a] for s in seeds]


def rows(res):
    out = []
    for (a, e), os_ in res.items():
        r = dict(arm=a, eta=e, n=len(os_))
        r["excess_after_step_pct"], r["ci95"] = ms([100 * tail(o["excess"][STEP + 300:STEP + 420], 1.0) for o in os_])
        r["excess_tail_pct"], r["tail_ci95"] = ms([100 * tail(o["excess"]) for o in os_])
        r["frac_Phi_up"] = float(np.mean([np.nanmean(wl(o, "dPhi")[1:] > 0) for o in os_]))
        r["est_mae_mid_s"] = float(np.nanmean([np.nanmean(wl(o, "est_mae_mid")) for o in os_]))
        r["clip_frac_mid"] = float(np.nanmean([np.nanmean(wl(o, "clip_frac_mid")) for o in os_]))
        out.append(r)
    return pd.DataFrame(out).sort_values(["arm", "eta"])


if __name__ == "__main__":
    ap = argparse.ArgumentParser(); ap.add_argument("--jobs", type=int, default=11); a = ap.parse_args()
    t = rows(run(cfgs(TUNE_SEEDS, {k: ETAS for k in ARMS}), a.jobs))
    t.to_csv(os.path.join(DATAD, "pF_fix_tuning.csv"), index=False)
    print(t.to_string())
    best = {k: float(g.loc[g.excess_after_step_pct.idxmin(), "eta"]) for k, g in t.groupby("arm")}
    rep = rows(run(cfgs(SEEDS_B, {k: [v] for k, v in best.items()}), a.jobs))
    rep.to_csv(os.path.join(DATAD, "pF_fix_report.csv"), index=False)
    json.dump(best, open(os.path.join(DATAD, "pF_fix_best_eta.json"), "w"))
    print(rep.to_string())
