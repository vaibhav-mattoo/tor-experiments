"""Mixnet check for the Discussion: our learner against LAMP, LARMix and OptiMix in a 3-layer Nym mixnet.

Baselines use the routing functions ported from the authors' code (regretor/mixnet/optimix_routing.py:
OptiMix artifact, MIT, which also carries LARMix and LAMP single-centre). Our learner is
latency_aware/PaperMixSim (probes every successor every window, so the control variate is inactive) with
X_max = 1.5 s; η is tuned on seeds 1000-1002 (heterogeneous capacities), reported on seeds 3000-3009.

python -m regretor.experiments.eval_mix --jobs 11
"""
import argparse
import os
from multiprocessing import get_context

import numpy as np
import pandas as pd

from .eval import COL, DATAD, ms, plt_style, save

TUNE = [1000, 1001, 1002]
SEEDS = list(range(3000, 3010))
ETAS = [0.3, 1.0, 3.0, 10.0, 30.0]


def arms(eta):
    return [("Ours", dict(method="regretor", tau=0.0, lat=dict(policy="paper", w=30), paper=dict(eta=eta, X_max=1.5))),
            ("LAMP", dict(method="lamp", tau=0.6, lat=dict(policy="static"))),
            ("LARMix", dict(method="larmix", tau=0.6, lat=dict(policy="static"))),
            ("OptiMix (LBA, estimated capacities)", dict(method="gwr+lbacap_noisy", tau=0.6, lat=dict(policy="static", cap_noise=0.5))),
            ("Uniform (Nym today)", dict(method="uniform", tau=0.0, lat=dict(policy="static")))]


def _work(args):
    from .paper_mix import PaperMixSim
    key, cfg = args
    r = PaperMixSim(cfg).run()
    r["key"] = key
    return r


def _run(todo, jobs):
    with get_context("fork").Pool(jobs) as pool:
        return pool.map(_work, todo, chunksize=1)


def base(cap, s):
    return dict(dataset="nym", W=80, rho_bar=0.7, capacity=cap, seed=s, rounds=720)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--jobs", type=int, default=11)
    a = ap.parse_args()
    # ---- tune η (heterogeneous capacities, tuning seeds)
    todo = [(("tune", e), dict(base("omega", s), method="regretor", tau=0.0, lat=dict(policy="paper", w=30),
                               paper=dict(eta=e, X_max=1.5))) for e in ETAS for s in TUNE]
    t = pd.DataFrame(_run(todo, a.jobs))
    t["eta"] = [k[1] for k in t.key]
    tune = t.groupby("eta")[["lat_p50_ms", "excess", "H_r"]].mean().reset_index()
    tune["score"] = tune.lat_p50_ms
    eta = float(tune.loc[tune.score.idxmin(), "eta"])
    save(None, "tab_mixnet_tuning", tune)
    # ---- report
    todo = [((cap, nm), dict(base(cap, s), **ov)) for cap in ("equal", "omega") for nm, ov in arms(eta) for s in SEEDS]
    df = pd.DataFrame(_run(todo, a.jobs))
    df["capacity"] = [k[0] for k in df.key]
    df["arm"] = [k[1] for k in df.key]
    rows = []
    for (cap, arm), g in df.groupby(["capacity", "arm"], sort=False):
        r = dict(capacity=cap, arm=arm, n=len(g), eta=eta if arm == "Ours" else np.nan)
        for m in ("lat_p50_ms", "lat_p90_ms", "H_r", "excess", "frac_overloaded", "FCP"):
            r[m], r[m + "_ci"] = ms(g[m].values)
        rows.append(r)
    d = pd.DataFrame(rows)
    plt = plt_style()
    cols = {"Ours": COL["ours"], "LAMP": "#CC79A7", "LARMix": "#E69F00", "OptiMix (LBA, estimated capacities)": "#009E73",
            "Uniform (Nym today)": "#999999"}
    mk = {"Ours": "o", "LAMP": "D", "LARMix": "s", "OptiMix (LBA, estimated capacities)": "^", "Uniform (Nym today)": "v"}
    fig, axs = plt.subplots(1, 2, figsize=(7.0, 2.3), sharey=True)
    for ax, cap, title in zip(axs, ("equal", "omega"), ("equal capacities", "heterogeneous capacities")):
        dd = d[d.capacity == cap]
        for _, r in dd.iterrows():
            ax.errorbar(r.lat_p50_ms, r.H_r, xerr=r.lat_p50_ms_ci, yerr=r.H_r_ci, marker=mk[r.arm], ms=6 if r.arm == "Ours" else 4.5,
                        color=cols[r.arm], ls="none", label=r.arm, zorder=5 if r.arm == "Ours" else 3)
        ax.set_xscale("log")
        ax.set_xlabel("median end-to-end latency (ms)")
        ax.set_title(title)
    axs[0].set_ylabel("sender anonymity H(r) (bits)")
    h, l = axs[0].get_legend_handles_labels()
    fig.legend(h, l, loc="upper center", ncol=5, bbox_to_anchor=(0.5, 1.08))
    fig.tight_layout()
    save(fig, "fig_mixnet", d)
    print(d.round(3).to_string())


if __name__ == "__main__":
    main()
