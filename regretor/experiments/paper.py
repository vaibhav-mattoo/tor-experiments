"""Experiments for the paper "Decentralized No-Regret Routing for Anonymity Networks".

python -m regretor.experiments.paper --phase {0,A,B,C} [--jobs 11] [--only A1 A2 ...]

Cache results/cache_paper/, figures results/figures/paper/, CSVs results/data/paper/.
Report seeds 3000-3004 (Phase A: 3000-3002); tuning seeds 1000-1004.
"""
import argparse
import json
import math
import os
import time

import numpy as np
import pandas as pd

from . import common
from .common import DATA_DIR, FIG_DIR, REF, agg, build, smooth, style
from ..metrics import hist_quantile
from ..schemes import PAPER_DEFAULTS

FIGD = os.path.join(FIG_DIR, "paper")
DATAD = os.path.join(DATA_DIR, "paper")
common.CACHE = os.path.join(common.RESULTS, "cache_paper")
TUNE_SEEDS = [1000, 1001, 1002, 1003, 1004]
SEEDS_A = [3000, 3001, 3002]
SEEDS_B = [3000, 3001, 3002, 3003, 3004]
R2H = 720
STEP = 222
PAPER = "regretor_paper"
V2 = "regretor_v2"
COL = {"vanilla": "#eb6834", "oracle": REF, "lag_oracle": "#eda100", V2: "#86b6ef", PAPER: "#2a78d6",
       "regretor": "#4a3aa7", "claps_cr": "#1baf7a", "thesis": "#e87ba4"}
LAB = {"vanilla": "Vanilla Tor", "oracle": "Oracle", "lag_oracle": "Lag-oracle", V2: "v2 (self-report)",
       PAPER: "Paper scheme (probes)", "regretor": "Original", "claps_cr": "CLAPS-CR", "thesis": "Thesis B2"}
ABL = "#e34948"
ABL2 = "#9b4dca"
STATUS = {}
TUNED_FILE = os.path.join(DATAD, "tuned_eta.json")


def base(rounds=R2H, **metrics):
    return {"time": {"rounds": rounds}, "metrics": {"mi": False, "latency": False, **metrics}}


def pp(**kw):
    return {"regretor_paper": kw}


def tuned_eta():
    with open(TUNED_FILE) as f:
        return json.load(f)


def tail(x, frac=0.5):
    x = np.asarray(x, float)
    return float(np.nanmean(x[int(len(x) * (1 - frac)):]))


def ms(v):
    v = np.asarray(v, float)
    if len(v) < 2:
        return float(np.nanmean(v)), float("nan")
    m, h = agg(v)
    return float(m), float(h)


def save(fig, name, df):
    os.makedirs(FIGD, exist_ok=True)
    os.makedirs(DATAD, exist_ok=True)
    if fig is not None:
        fig.savefig(os.path.join(FIGD, f"{name}.png"), bbox_inches="tight", dpi=200)
        fig.savefig(os.path.join(FIGD, f"{name}.pdf"), bbox_inches="tight")
        import matplotlib.pyplot as plt
        plt.close(fig)
    df.to_csv(os.path.join(DATAD, f"{name}.csv"), index=False)


def plt_paper():
    plt = style()
    plt.rcParams.update({"font.size": 7.5, "axes.titlesize": 8, "legend.fontsize": 6.5, "axes.labelsize": 7.5,
                         "xtick.labelsize": 7, "ytick.labelsize": 7, "lines.linewidth": 1.2})
    return plt


def run(groups, jobs):
    """groups: list of (key, cfg). Runs all in one pool; returns {key: [outs]}."""
    cfgs = [c for _, c in groups]
    # longest first
    order = sorted(range(len(cfgs)), key=lambda i: -cfgs[i]["time"]["rounds"] * (4 if cfgs[i]["scheme"] == "regretor" else 1)
                   * (4 if cfgs[i]["network"]["kind"] == "scaled" else 1))
    outs = common.run_all([cfgs[i] for i in order], jobs, verbose=True)
    res = {}
    for i, o in zip(order, outs):
        res.setdefault(groups[i][0], []).append(o)
    for k in res:
        res[k].sort(key=lambda o: o["cfg"]["seed"])
    return res


def wl(o, key):
    """Per-window series of a scalar key from the paper scheme's window log."""
    return np.array([r.get(key, np.nan) for r in o["scheme_stats"]["wlog"]], float)


# =============================================================================================== Phase 0: η tuning
ETA_GRID = [1e-4, 3e-4, 1e-3, 3e-3, 0.01, 0.03, 0.1, 0.3, 1.0, 3.0, 10.0, 30.0, 100.0]
STEPC = {"capacity": {"process": "step", "step_round": STEP, "step_frac": 0.25, "step_mult": 0.2}}


def tune_cfgs(scale="small"):
    out = []
    for eta in ETA_GRID:
        for s in TUNE_SEEDS:
            out.append((("tune", scale, eta), build(scale, base(), STEPC, pp(eta=eta, stability_log=True), seed=s, scheme=PAPER)))
    return out


def tune_eval(res, scale="small"):
    rows = []
    for eta in ETA_GRID:
        outs = res[("tune", scale, eta)]
        obj = [100 * tail(o["excess"][STEP + 300:STEP + 420], 1.0) for o in outs]
        em = [np.nanmedian(np.minimum(wl(o, "eta_max_mid"), wl(o, "eta_max_exit"))[12:]) for o in outs]
        emw = [np.nanmedian(np.minimum(wl(o, "eta_max_wavg_mid"), wl(o, "eta_max_wavg_exit"))[12:]) for o in outs]
        dphi = [np.mean(wl(o, "dPhi")[1:] > 0) for o in outs]
        m, h = ms(obj)
        rows.append(dict(scale=scale, eta=eta, excess_1h_after_step_pct=m, ci95=h, eta_max_strict=float(np.median(em)),
                         eta_max_load_weighted=float(np.median(emw)), frac_windows_Phi_up=float(np.mean(dphi))))
    df = pd.DataFrame(rows)
    emax = float(df.eta_max_strict.median())
    ok = df[df.eta <= emax]
    tuned = float(ok.loc[ok.excess_1h_after_step_pct.idxmin(), "eta"]) if len(ok) else float(ETA_GRID[0])
    best = float(df.loc[df.excess_1h_after_step_pct.idxmin(), "eta"])
    emw = float(df.eta_max_load_weighted.median())
    okw = df[df.eta <= emw]
    tuned_w = float(okw.loc[okw.excess_1h_after_step_pct.idxmin(), "eta"]) if len(okw) else float(ETA_GRID[0])
    info = dict(scale=scale, tuned_eta=tuned, eta_max_strict=emax, eta_unconstrained_best=best,
                eta_max_load_weighted=emw, tuned_eta_load_weighted=tuned_w, grid=ETA_GRID)
    plt = plt_paper()
    fig, ax = plt.subplots(figsize=(3.3, 2.4))
    ax.errorbar(df.eta, df.excess_1h_after_step_pct, yerr=df.ci95, marker="o", ms=3, color=COL[PAPER], capsize=1.5)
    ax.axvline(emax, color=ABL, ls=":", lw=1)
    ax.text(emax, ax.get_ylim()[1], " η_max (strict)", color=ABL, fontsize=6, va="top")
    ax.axvline(emw, color=ABL2, ls=":", lw=1)
    ax.text(emw, ax.get_ylim()[1] * 0.8, " η_max (load-wtd)", color=ABL2, fontsize=6, va="top")
    ax.set_xscale("log"); ax.set_yscale("log")
    ax.set_xlabel("step size η"); ax.set_ylabel("excess 50–70 min after step (%)")
    save(fig, f"p0_eta_tuning_{scale}", df)
    os.makedirs(DATAD, exist_ok=True)
    allinfo = {}
    if os.path.exists(TUNED_FILE):
        with open(TUNED_FILE) as f:
            allinfo = json.load(f)
    allinfo[scale] = info
    with open(TUNED_FILE, "w") as f:
        json.dump(allinfo, f, indent=1)
    print(json.dumps(info, indent=1))
    STATUS["tuning_" + scale] = info
    return info
