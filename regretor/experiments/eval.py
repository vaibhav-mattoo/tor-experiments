"""Evaluation for the paper: our scheme against the literature's load-balancing and path-selection systems.

python -m regretor.experiments.eval --jobs 11 [--only E1 E4 ...] [--plots-only]

Arms (all keep Tor's guard choice):
  sbws       Tor today: sbws Torflow scaling, hourly (schemes/measured.py)
  flashflow  FlashFlow capacity measurement, daily
  peerflow   PeerFlow peer-reported traffic weights, hourly
  car        Congestion-aware routing (Wang et al.), client round trips
  predictor  PredicTor, ML path rejection
  claps_cr   CLAPS (location-aware, consensus weights)
  thesis     ε-EXP3 learner on end-to-end latency (Hou)
  vanilla    Tor with the consensus weights held fixed
  ours       our scheme (OURS_DEFAULTS)
  oracle     optimal routing with the true capacities

Report seeds 3000-3009 (ten), 654 relays, 20 000 clients, 2 h unless stated. Tuning used seeds 1000-1004 only.
Outputs: results/figures/eval/*.pdf|png, results/data/eval/*.csv, cache results/cache_eval/.
"""
import argparse
import json
import math
import os

import numpy as np
import pandas as pd

from . import common
from .common import build, mean_ci

common.CACHE = os.path.join(common.RESULTS, "cache_eval")
FIGD = os.path.join(common.FIG_DIR, "eval")
DATAD = os.path.join(common.DATA_DIR, "eval")
SEEDS = list(range(3000, 3010))
SC = "scaled"
R1H, R2H, R6H, R12H = 360, 720, 2160, 4320
STEP = 222                     # capacity drop at 37 min (not aligned with hourly measurements)
STEPC = {"capacity": {"process": "step", "step_round": STEP, "step_frac": 0.25, "step_mult": 0.2}}
SWITCH = {"capacity": {"process": "switch", "H_change": 360, "switch_phase": 97}}
S067 = {"directory": {"mismatch_sigma": 0.67}}

# ---------------------------------------------------------------------------------------------- style
LAB = {"vanilla": "Tor, fixed weights", "sbws": "Tor (sbws)", "flashflow": "FlashFlow", "peerflow": "PeerFlow",
       "car": "CAR", "predictor": "PredicTor", "claps_cr": "CLAPS", "thesis": "ε-EXP3", "ours": "Ours",
       "oracle": "Optimal"}
# Okabe–Ito (colour-blind safe); ours is the only saturated blue and is drawn thicker
COL = {"vanilla": "#999999", "sbws": "#E69F00", "flashflow": "#009E73", "peerflow": "#CC79A7", "car": "#D55E00",
       "predictor": "#56B4E9", "claps_cr": "#8C6D31", "thesis": "#7F7F7F", "ours": "#0047AB", "oracle": "#000000"}
LS = {"oracle": (0, (4, 2)), "vanilla": (0, (1, 1.5))}
MK = {"sbws": "o", "flashflow": "s", "peerflow": "D", "car": "^", "predictor": "v", "claps_cr": "P", "thesis": "X",
      "ours": "o", "oracle": None, "vanilla": None}
MAIN = ["sbws", "flashflow", "peerflow", "car", "predictor", "ours", "oracle"]
ALL = ["vanilla", "sbws", "flashflow", "peerflow", "car", "predictor", "claps_cr", "thesis", "ours", "oracle"]


def plt_style():
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    plt.rcParams.update({
        "font.family": "sans-serif", "font.sans-serif": ["DejaVu Sans"], "font.size": 8, "axes.titlesize": 8,
        "axes.labelsize": 8, "xtick.labelsize": 7, "ytick.labelsize": 7, "legend.fontsize": 6.8,
        "axes.spines.top": False, "axes.spines.right": False, "axes.grid": True, "grid.color": "#e5e5e5",
        "grid.linewidth": 0.5, "axes.edgecolor": "#444444", "lines.linewidth": 1.3, "legend.frameon": False,
        "figure.dpi": 150, "savefig.dpi": 300, "pdf.fonttype": 42, "ps.fonttype": 42,
        "axes.axisbelow": True, "legend.handlelength": 2.2})
    return plt


def lw(k):
    return 2.2 if k == "ours" else 1.2


def zo(k):
    return 5 if k == "ours" else 3


def save(fig, name, df):
    os.makedirs(FIGD, exist_ok=True)
    os.makedirs(DATAD, exist_ok=True)
    if fig is not None:
        from matplotlib.ticker import NullFormatter
        for ax in fig.axes:                     # no cluttered minor-tick labels on log axes
            if ax.get_xscale() == "log":
                ax.xaxis.set_minor_formatter(NullFormatter())
            if ax.get_yscale() == "log":
                ax.yaxis.set_minor_formatter(NullFormatter())
        fig.savefig(os.path.join(FIGD, f"{name}.pdf"), bbox_inches="tight")
        fig.savefig(os.path.join(FIGD, f"{name}.png"), bbox_inches="tight", dpi=200)
        import matplotlib.pyplot as plt
        plt.close(fig)
    if df is not None:
        df.to_csv(os.path.join(DATAD, f"{name}.csv"), index=False)


def ms(v):
    v = np.asarray(v, float)
    if np.sum(~np.isnan(v)) < 2:
        return float(np.nanmean(v)), float("nan")
    m, h = mean_ci(v)
    return float(m), float(h)


def base(rounds=R2H, latency=True):
    return {"time": {"rounds": rounds}, "metrics": {"mi": False, "latency": latency}}


def run(groups, jobs):
    cfgs = [c for _, c in groups]
    cost = {"predictor": 6, "car": 4, "thesis": 3, "ours": 2}
    order = sorted(range(len(cfgs)), key=lambda i: -cfgs[i]["time"]["rounds"] * cost.get(cfgs[i]["scheme"], 1))
    outs = common.run_all([cfgs[i] for i in order], jobs, verbose=True)
    res = {}
    for i, o in zip(order, outs):
        if "error" in o:
            print("ERROR", groups[i][0], o["error"], o["traceback"][-1500:])
            continue
        res.setdefault(groups[i][0], []).append(o)
    for k in res:
        res[k].sort(key=lambda o: o["cfg"]["seed"])
    return res


# ---------------------------------------------------------------------------------------------- metrics
from ..metrics import LAT_EDGES, hist_quantile  # noqa: E402


def lat_q(o, q):
    return hist_quantile(o["lat_hist"], q)


def frac_slow(o, thr=1.0):
    h = o["lat_hist"]
    i = np.searchsorted(LAT_EDGES[1:], thr)
    return float(h[i:].sum() / max(h.sum(), 1))


def mean_lat(o):
    h = o["lat_hist"]
    mid = np.sqrt(LAT_EDGES[:-1] * LAT_EDGES[1:])
    return float((h * mid).sum() / max(h.sum(), 1))


def hour2(x, T=R2H):
    return float(np.nanmean(np.asarray(x)[T // 2:T]))


def per_window(x, w):
    x = np.asarray(x, float)
    n = len(x) // w
    return x[: n * w].reshape(n, w).sum(1)


def smooth(x, k):
    x = np.asarray(x, float)
    n = len(x) // k
    return x[: n * k].reshape(n, k).mean(1)


# ============================================================================================== E1 efficiency
SIGMAS = [("0", 0.0), ("0.25", 0.25), ("0.5", 0.5), ("0.67", 0.67), ("1.0", 1.0)]


def e1_cfgs():
    out = []
    for lab, s in SIGMAS + [("real", None)]:
        ov = {"directory": {"mismatch_sigma": s}} if s is not None else {}
        for sc in ALL:
            for sd in SEEDS:
                out.append((("E1", lab, sc), build(SC, base(), ov, seed=sd, scheme=sc)))
    return out


def e1_plot(res):
    plt = plt_style()
    rows = []
    for lab, _ in SIGMAS + [("real", None)]:
        for sc in ALL:
            os_ = res.get(("E1", lab, sc), [])
            if not os_:
                continue
            r = dict(condition=lab, scheme=LAB[sc], key=sc, n=len(os_))
            for nm, f in (("excess_pct", lambda o: 100 * hour2(o["excess"])),
                          ("excess_2h_pct", lambda o: 100 * float(np.nanmean(o["excess"]))),
                          ("p50_s", lambda o: lat_q(o, .5)), ("mean_lat_s", mean_lat),
                          ("slow_1s_pct", lambda o: 100 * frac_slow(o, 1.0)),
                          ("probe_frac_pct", lambda o: 100 * float(np.nansum(o["probe"]) / np.nansum(o["N"] * 3)))):
                r[nm], r[nm + "_ci"] = ms([f(o) for o in os_])
            rows.append(r)
    df = pd.DataFrame(rows)
    save(None, "e1_efficiency", df)
    # ---- Fig: (a) excess vs weight error, (b) slow circuits vs weight error
    fig, axs = plt.subplots(1, 2, figsize=(7.0, 2.4))
    x = np.arange(len(SIGMAS))
    for sc in MAIN:
        d = df[(df.key == sc) & df.condition.isin([s[0] for s in SIGMAS])].set_index("condition").loc[[s[0] for s in SIGMAS]]
        for ax, m in zip(axs, ("excess_pct", "slow_1s_pct")):
            ax.errorbar(x, d[m], yerr=d[m + "_ci"], color=COL[sc], lw=lw(sc), ls=LS.get(sc, "-"), marker=MK[sc],
                        ms=3.5, capsize=1.5, label=LAB[sc], zorder=zo(sc))
    axs[0].set_yscale("log")
    axs[0].set_ylabel("excess cost over optimal (%)")
    axs[1].set_ylabel("circuits slower than 1 s (%)")
    axs[1].set_ylim(bottom=0)
    for ax in axs:
        ax.set_xticks(x, [s[0] for s in SIGMAS])
        ax.set_xlabel("error of the consensus weights (σ)")
    axs[0].yaxis.set_major_formatter(__import__("matplotlib").ticker.FuncFormatter(lambda v, _: f"{v:g}"))
    h, l = axs[0].get_legend_handles_labels()
    fig.legend(h, l, loc="upper center", ncol=7, bbox_to_anchor=(0.5, 1.07))
    fig.tight_layout()
    save(fig, "fig_efficiency", None)
    # ---- Fig: latency CDF at σ = 0.67 and convergence over time
    fig, axs = plt.subplots(1, 2, figsize=(7.0, 2.4))
    from ..metrics import hist_cdf
    ovl = []
    for sc in MAIN:
        os_ = res.get(("E1", "0.67", sc), [])
        if not os_:
            continue
        hsum = np.sum([o["lat_hist"] for o in os_], 0)
        xx, cdf = hist_cdf(hsum)
        # circuits through an overloaded relay get the simulator's overload latency (~31 s); report that share
        ovl.append(dict(scheme=LAB[sc], key=sc, overloaded_pct=100 * float(1 - np.interp(25.0, xx, cdf)),
                        slow_1s_pct=100 * float(1 - np.interp(1.0, xx, cdf))))
        axs[0].plot(xx, 100 * cdf, color=COL[sc], lw=lw(sc), ls=LS.get(sc, "-"), label=LAB[sc], zorder=zo(sc))
        ex = np.array([smooth(o["excess"], 15) for o in os_]) * 100
        m, h = mean_ci(ex)
        t = (np.arange(len(m)) + 1) * 15 * 10 / 60
        axs[1].plot(t, m, color=COL[sc], lw=lw(sc), ls=LS.get(sc, "-"), label=LAB[sc], zorder=zo(sc))
        axs[1].fill_between(t, m - h, m + h, color=COL[sc], alpha=0.15, lw=0)
    axs[0].set_xscale("log")
    axs[0].set_xlim(0.08, 25)
    axs[0].set_xlabel("circuit round trip incl. queueing (s)")
    axs[0].set_ylabel("circuits (%)")
    axs[1].set_yscale("log")
    axs[1].set_xlabel("time (min)")
    axs[1].set_ylabel("excess cost over optimal (%)")
    axs[1].yaxis.set_major_formatter(__import__("matplotlib").ticker.FuncFormatter(lambda v, _: f"{v:g}"))
    h, l = axs[0].get_legend_handles_labels()
    fig.legend(h, l, loc="upper center", ncol=7, bbox_to_anchor=(0.5, 1.07))
    fig.tight_layout()
    save(fig, "fig_latency_convergence", pd.DataFrame(ovl))
    return df


# ============================================================================================== E4 dynamics
def e4_cfgs():
    out = []
    for cond, ov in (("drop", {**STEPC, **S067}), ("switch", {**SWITCH, **S067})):
        for sc in MAIN + ["vanilla"]:
            for sd in SEEDS:
                out.append((("E4", cond, sc), build(SC, base(), ov, seed=sd, scheme=sc)))
    return out


def e4_plot(res):
    plt = plt_style()
    rows = []
    fig, axs = plt.subplots(1, 2, figsize=(7.0, 2.4), gridspec_kw={"width_ratios": [1.6, 1]})
    k = 6
    for sc in MAIN:
        os_ = res.get(("E4", "drop", sc), [])
        if not os_:
            continue
        ex = np.array([smooth(o["excess"], k) for o in os_]) * 100
        m, h = mean_ci(ex)
        t = (np.arange(len(m)) + 1) * k * 10 / 60
        axs[0].plot(t, m, color=COL[sc], lw=lw(sc), ls=LS.get(sc, "-"), label=LAB[sc], zorder=zo(sc))
        axs[0].fill_between(t, m - h, m + h, color=COL[sc], alpha=0.12, lw=0)
    axs[0].axvline(STEP * 10 / 60, color="#444444", lw=0.7, ls=":")
    axs[0].text(STEP * 10 / 60 + 1.5, 0.30, "25 % of capacity\ndrops to 1/5", transform=axs[0].get_xaxis_transform(),
                fontsize=6.5, va="center", color="#444444")
    axs[0].set_yscale("log")
    axs[0].yaxis.set_major_formatter(__import__("matplotlib").ticker.FuncFormatter(lambda v, _: f"{v:g}"))
    axs[0].set_xlabel("time (min)")
    axs[0].set_ylabel("excess cost over optimal (%)")
    for sc in MAIN + ["vanilla"]:
        for cond in ("drop", "switch"):
            os_ = res.get(("E4", cond, sc), [])
            if not os_:
                continue
            r = dict(condition=cond, scheme=LAB[sc], key=sc, n=len(os_))
            if cond == "drop":
                r["excess_pre_pct"], r["excess_pre_ci"] = ms([100 * np.nanmean(o["excess"][STEP - 72:STEP]) for o in os_])
                r["excess_0_30_pct"], r["excess_0_30_ci"] = ms([100 * np.nanmean(o["excess"][STEP:STEP + 180]) for o in os_])
                r["excess_30_60_pct"], r["excess_30_60_ci"] = ms([100 * np.nanmean(o["excess"][STEP + 180:STEP + 360]) for o in os_])
            else:
                r["excess_pct"], r["excess_ci"] = ms([100 * np.nanmean(o["excess"][R1H // 2:]) for o in os_])
            r["slow_1s_pct"], r["slow_1s_ci"] = ms([100 * frac_slow(o) for o in os_])
            rows.append(r)
    df = pd.DataFrame(rows)
    sw = df[df.condition == "switch"].set_index("key")
    keys = [k_ for k_ in MAIN if k_ in sw.index]
    y = np.arange(len(keys))
    axs[1].barh(y, sw.loc[keys, "excess_pct"], xerr=sw.loc[keys, "excess_ci"], color=[COL[k_] for k_ in keys],
                height=0.65, error_kw=dict(lw=0.8, capsize=1.5))
    axs[1].set_yticks(y, [LAB[k_] for k_ in keys])
    axs[1].invert_yaxis()
    axs[1].set_xscale("log")
    axs[1].xaxis.set_major_formatter(__import__("matplotlib").ticker.FuncFormatter(lambda v, _: f"{v:g}"))
    axs[1].set_xlabel("excess cost, hourly capacity changes (%)")
    axs[1].grid(axis="y", visible=False)
    h, l = axs[0].get_legend_handles_labels()
    fig.legend(h, l, loc="upper center", ncol=7, bbox_to_anchor=(0.5, 1.07))
    fig.tight_layout()
    save(fig, "fig_dynamics", df)
    return df


# ============================================================================================== E3 MirageFlow + gaming
CLUSTER = [1, 2, 5, 10, 20]
E3_ARMS = ["sbws", "flashflow", "peerflow", "car", "predictor", "ours"]


def e3_cfgs():
    out = []
    for n in CLUSTER:
        adv = {"adversary": {"kind": "mirageflow", "frac": 0.05, "cluster_n": n}}
        for sc in E3_ARMS:
            for sd in SEEDS:
                out.append((("E3", n, sc), build(SC, base(), S067, adv, seed=sd, scheme=sc)))
    # gaming attacks on our probes (5 % of capacity adversarial)
    for nm, adv in E3_GAME:
        for sd in SEEDS:
            out.append((("E3g", nm), build(SC, base(), S067, {"adversary": adv}, seed=sd, scheme="ours")))
    return out


E3_GAME = [("none (fair share)", {"kind": "passive", "frac": 0.05}),
           ("internal buffering", {"kind": "internal_buffer", "frac": 0.05}),
           ("favours new circuits", {"kind": "favor_new", "frac": 0.05}),
           ("drop φ=0.05", {"kind": "drop_fraction", "frac": 0.05, "phi": 0.05}),
           ("drop φ=0.2", {"kind": "drop_fraction", "frac": 0.05, "phi": 0.2}),
           ("drop φ=0.5", {"kind": "drop_fraction", "frac": 0.05, "phi": 0.5}),
           ("selective DoS", {"kind": "selective_dos", "frac": 0.05}),
           ("geo spoofing +50 ms", {"kind": "passive", "frac": 0.05, "geo_spoof_ms": 50.0}),
           ("geo spoofing +100 ms", {"kind": "passive", "frac": 0.05, "geo_spoof_ms": 100.0})]


def att_share(o, sl=slice(R1H, R2H)):
    return 100 * float(np.nanmean(((o["att_mid"] + o["att_exit"]) / 2)[sl]))


def e3_plot(res):
    plt = plt_style()
    rows = []
    fig, axs = plt.subplots(1, 2, figsize=(7.0, 2.4))
    cap = None
    for sc in E3_ARMS:
        ys, hs = [], []
        for n in CLUSTER:
            os_ = res.get(("E3", n, sc), [])
            if not os_:
                ys.append(np.nan); hs.append(np.nan); continue
            cap = 100 * float(np.mean([o["c0"][o["A"]].sum() / o["c0"].sum() for o in os_]))
            m, h = ms([att_share(o) for o in os_])
            xm, xh = ms([100 * hour2(o["excess"]) for o in os_])
            ys.append(m); hs.append(h)
            rows.append(dict(cluster_n=n, scheme=LAB[sc], key=sc, att_share_pct=m, att_share_ci=h, excess_pct=xm,
                             excess_ci=xh, slow_1s_pct=ms([100 * frac_slow(o) for o in os_])[0], capacity_share_pct=cap))
        axs[0].errorbar(CLUSTER, ys, yerr=hs, color=COL[sc], lw=lw(sc), marker=MK[sc], ms=3.5, capsize=1.5,
                        label=LAB[sc], zorder=zo(sc))
    if cap is not None:
        axs[0].axhline(cap, color="#444444", lw=0.8, ls=":")
        axs[0].text(CLUSTER[-1], cap * 1.08, "attacker's capacity", ha="right", fontsize=6.5, color="#444444")
    axs[0].set_xscale("log")
    axs[0].set_xticks(CLUSTER, [str(c) for c in CLUSTER])
    axs[0].set_xlabel("relays per co-resident cluster (n)")
    axs[0].set_ylabel("attacker's share of middle/exit choices (%)")
    df = pd.DataFrame(rows)
    # (b) excess cost caused by the attack
    for sc in E3_ARMS:
        d = df[df.key == sc]
        axs[1].errorbar(d.cluster_n, d.slow_1s_pct, color=COL[sc], lw=lw(sc), marker=MK[sc], ms=3.5,
                        label=LAB[sc], zorder=zo(sc))
    axs[1].set_xscale("log")
    axs[1].set_xticks(CLUSTER, [str(c) for c in CLUSTER])
    axs[1].set_xlabel("relays per co-resident cluster (n)")
    axs[1].set_ylabel("circuits slower than 1 s (%)")
    axs[1].set_ylim(bottom=0)
    h, l = axs[0].get_legend_handles_labels()
    fig.legend(h, l, loc="upper center", ncol=6, bbox_to_anchor=(0.5, 1.07))
    fig.tight_layout()
    save(fig, "fig_mirageflow", df)
    g = []
    for nm, _ in E3_GAME:
        os_ = res.get(("E3g", nm), [])
        if not os_:
            continue
        r = dict(attack=nm, n=len(os_))
        r["mid_share_pct"], r["mid_share_ci"] = ms([100 * np.nanmean(o["att_mid"][R1H:]) for o in os_])
        r["exit_share_pct"], r["exit_share_ci"] = ms([100 * np.nanmean(o["att_exit"][R1H:]) for o in os_])
        r["capacity_share_pct"] = 100 * float(np.mean([o["c0"][o["A"]].sum() / o["c0"].sum() for o in os_]))
        if "failed" in os_[0]:
            r["circuits_failed_pct"] = ms([100 * np.nanmean(o["failed"][R1H:]) for o in os_])[0]
        g.append(r)
    save(None, "tab_gaming", pd.DataFrame(g))
    return df


# ============================================================================================== E5 route capture
def e5_cfgs():
    out = []
    for nm, ov in (("ours", {}), ("no enforcement", {"ours": {"witnesses_captured_frac": 1.0}})):
        for beta in (0.2, 0.0):
            if nm != "ours" and beta == 0.0:
                continue
            adv = {"adversary": {"kind": "passive", "frac": 0.1, "beta_ch": beta}}
            for sd in SEEDS:
                out.append((("E5", nm, beta), build(SC, base(R6H, latency=False), S067, adv, ov, seed=sd, scheme="ours")))
    return out


def cum_vs_bound(att, hon, w, pos="mid", gamma=0.05, Gamma=3.0):
    key = "att_mid" if pos == "mid" else "att_exit"
    lhs = np.cumsum(per_window(att[key] * att["N"], w) - per_window(hon[key] * hon["N"], w))
    wl = att["scheme_stats"]["wlog"]
    KD = np.array([r.get(f"KD_{pos}", np.nan) for r in wl])
    refA = np.array([r[f"refA_{pos}"] for r in wl])
    refA_prev = np.vstack([refA[:1], refA[:-1]])
    term1 = np.cumsum(KD * refA_prev.sum(1))
    rhat = np.maximum.accumulate(refA_prev, axis=0).sum(1)
    I = np.arange(1, len(wl) + 1)
    rhs = term1 + KD.mean() * rhat * (Gamma + gamma * I)
    n = min(len(lhs), len(rhs))
    return lhs[:n], rhs[:n]


def e5_plot(res):
    from ..schemes import OURS_DEFAULTS
    plt = plt_style()
    w = OURS_DEFAULTS["w"]
    fig, axs = plt.subplots(1, 2, figsize=(7.0, 2.3))
    rows = []
    att, hon = res.get(("E5", "ours", 0.2), []), {o["cfg"]["seed"]: o for o in res.get(("E5", "ours", 0.0), [])}
    noe = res.get(("E5", "no enforcement", 0.2), [])
    cap = 100 * float(np.mean([o["c0"][o["A"]].sum() / o["c0"].sum() for o in att])) if att else np.nan
    for nm, os_, c, ls_ in (("Ours (witnessed lists)", att, COL["ours"], "-"), ("Ours, lists not enforced", noe, "#D55E00", "--"),
                            ("Ours, no dishonest choosers", list(hon.values()), "#888888", ":")):
        if not os_:
            continue
        k = 30
        sh = np.array([smooth((o["att_mid"] + o["att_exit"]) / 2, k) for o in os_]) * 100
        m, h = mean_ci(sh)
        t = (np.arange(len(m)) + 1) * k * 10 / 3600
        axs[0].plot(t, m, color=c, ls=ls_, lw=2.0 if c == COL["ours"] else 1.2, label=nm)
        axs[0].fill_between(t, m - h, m + h, color=c, alpha=0.15, lw=0)
        r = dict(arm=nm, n=len(os_))
        r["share_pct"], r["share_ci"] = ms([100 * np.nanmean(((o["att_mid"] + o["att_exit"]) / 2)[R1H:]) for o in os_])
        r["capacity_share_pct"] = cap
        rows.append(r)
    axs[0].axhline(cap, color="#444444", lw=0.7, ls=":")
    axs[0].set_xlabel("time (h)")
    axs[0].set_ylabel("accomplices' share of choices (%)")
    axs[0].legend(loc="upper left")
    if att and hon:
        L, Bd = [], []
        for o in att:
            l, b = cum_vs_bound(o, hon[o["cfg"]["seed"]], w)
            L.append(l); Bd.append(b)
        n = min(len(x) for x in L)
        Lm, Bm = np.mean([x[:n] for x in L], 0), np.mean([x[:n] for x in Bd], 0)
        tt = np.arange(1, n + 1) * w * 10 / 3600
        axs[1].plot(tt, Lm / 1e3, color=COL["ours"], lw=2.0, label="measured (ours)")
        axs[1].plot(tt, Bm / 1e3, color="#444444", ls="--", lw=1.2, label="bound (Thm. 6.4)")
        axs[1].set_xlabel("time (h)")
        axs[1].set_ylabel("cumulative excess circuits\nthrough accomplices (×1000)")
        axs[1].legend(loc="upper left")
        viol = int(sum(np.any(l[:n] > b[:n]) for l, b in zip(L, Bd)))
        rows.append(dict(arm="bound check", n=len(L), bound_violated_seeds=viol, final_cum=float(Lm[-1]), final_bound=float(Bm[-1])))
    fig.tight_layout()
    save(fig, "fig_capture", pd.DataFrame(rows))


# ============================================================================================== E8 guard discovery
E8_ARMS = [("ours", "Ours", {}), ("iw", "Ours, plain importance weighting", {"estimator": "iw"}),
           ("full", "Ours, full round trip as loss", {"probe_loss": "full_delay"})]


def e8_cfgs():
    return [(("E8", k), build(SC, base(latency=False), S067, {"ours": dict(ov, list_log=True)}, seed=sd, scheme="ours"))
            for k, _, ov in E8_ARMS for sd in SEEDS]


def e8_plot(res):
    from .paper import guess_attack
    plt = plt_style()
    rows = []
    fig, ax = plt.subplots(1, 1, figsize=(3.4, 2.3))
    ns = (10, 50, 200, 1000)
    van = None
    for (k, nm, _), c, ls_ in zip(E8_ARMS, (COL["ours"], "#D55E00", "#E69F00"), ("-", "--", "-.")):
        os_ = res.get(("E8", k), [])
        if not os_:
            continue
        per = [pd.DataFrame(guess_attack(o, ns=ns)) for o in os_]
        top1 = np.array([d.top1.values for d in per]) * 100
        m, h = mean_ci(top1)
        van = 100 * float(np.mean([d.vanilla_top1.values[0] for d in per]))
        ax.errorbar(ns, m, yerr=h, color=c, ls=ls_, lw=2.0 if k == "ours" else 1.2, marker="o", ms=3, capsize=1.5, label=nm)
        for i, n in enumerate(ns):
            rows.append(dict(arm=nm, n=n, top1_pct=m[i], top1_ci=h[i], kl_mean=float(per[0].kl_mean.values[0]),
                             tor_top1_pct=van))
    if van is not None:
        ax.axhline(van, color="#444444", ls=":", lw=0.9, label="Tor (guess the largest guard)")
    ax.set_xscale("log")
    ax.set_xlabel("circuits of one client linked by the adversary")
    ax.set_ylabel("guard guessed correctly (%)")
    ax.legend(loc="upper left", fontsize=6.3)
    fig.tight_layout()
    save(fig, "fig_guard_discovery", pd.DataFrame(rows))


# ============================================================================================== ablation and η
ABL = [("ours", "Ours", {}),
       ("iw", "− control variate (plain IW)", {"estimator": "iw"}),
       ("full", "− geo-corrected loss (full RTT)", {"probe_loss": "full_delay"}),
       ("oldscale", "− loss scale (X_max 10 s, η 0.3, 5 min)", {"X_max": 10.0, "eta": 0.3, "w": 30}),
       ("noband", "− band (free lists)", {"band": False}),
       ("uniprobe", "− reference-weighted probing", {"probe_alloc": "uniform"})]
ETAS = [1.0, 3.0, 10.0, 20.0, 40.0, 100.0]


def abl_cfgs():
    out = []
    for cond, ov in (("static", S067), ("drop", {**STEPC, **S067})):
        for k, _, o in ABL:
            for sd in SEEDS:
                out.append((("ABL", cond, k), build(SC, base(latency=True), ov, {"ours": o}, seed=sd, scheme="ours")))
    for e in ETAS:
        for sd in SEEDS[:5]:
            out.append((("ETA", e), build(SC, base(latency=False), STEPC, S067, {"ours": {"eta": e, "stability_log": True}},
                                          seed=sd, scheme="ours")))
    return out


def abl_plot(res):
    plt = plt_style()
    rows = []
    for k, nm, _ in ABL:
        r = dict(arm=nm, key=k)
        for cond in ("static", "drop"):
            os_ = res.get(("ABL", cond, k), [])
            if not os_:
                continue
            if cond == "static":
                r["excess_pct"], r["excess_ci"] = ms([100 * hour2(o["excess"]) for o in os_])
                r["slow_1s_pct"], r["slow_1s_ci"] = ms([100 * frac_slow(o) for o in os_])
            else:
                r["drop_excess_pct"], r["drop_excess_ci"] = ms([100 * np.nanmean(o["excess"][STEP + 180:STEP + 360]) for o in os_])
        rows.append(r)
    df = pd.DataFrame(rows)
    er = []
    for e in ETAS:
        os_ = res.get(("ETA", e), [])
        if not os_:
            continue
        wl = lambda o, key: np.array([r.get(key, np.nan) for r in o["scheme_stats"]["wlog"]], float)
        r = dict(eta=e)
        r["excess_pct"], r["excess_ci"] = ms([100 * np.nanmean(o["excess"][STEP + 180:STEP + 360]) for o in os_])
        r["phi_up_pct"], r["phi_up_ci"] = ms([100 * np.nanmean(wl(o, "dPhi")[1:] > 0) for o in os_])
        r["eta_max_strict"] = float(np.nanmedian([np.nanmedian(np.minimum(wl(o, "eta_max_mid"), wl(o, "eta_max_exit"))[12:]) for o in os_]))
        er.append(r)
    de = pd.DataFrame(er)
    fig, axs = plt.subplots(1, 2, figsize=(7.0, 2.3), gridspec_kw={"width_ratios": [1.5, 1]})
    y = np.arange(len(df))
    cols = [COL["ours"]] + ["#9aa9c7"] * (len(df) - 1)
    # linear axis capped at CAP: bars beyond it are drawn to the cap and labelled with their value
    CAP = 60.0
    for dy, col_, ci_, kw in ((-0.18, "excess_pct", "excess_ci", dict(label="static, σ = 0.67")),
                              (0.18, "drop_excess_pct", "drop_excess_ci",
                               dict(alpha=0.5, hatch="///", edgecolor="white", label="30–60 min after a capacity drop"))):
        v = df[col_].values
        over = v > CAP
        axs[0].barh(y + dy, np.minimum(v, CAP), xerr=np.where(over, 0.0, df[ci_].values), height=0.34, color=cols,
                    error_kw=dict(lw=0.8, capsize=1.5), **kw)
        for yi, vi in zip((y + dy)[over], v[over]):
            axs[0].text(CAP * 0.98, yi, f"{vi:,.0f} % →", ha="right", va="center", fontsize=6, color="white")
    axs[0].set_xlim(0, CAP)
    axs[0].set_yticks(y, df.arm)
    axs[0].invert_yaxis()
    axs[0].set_xlabel("excess cost over optimal (%)")
    axs[0].grid(axis="y", visible=False)
    axs[0].legend(loc="lower right", fontsize=6.3)
    if len(de):
        a2 = axs[1]
        a2.errorbar(de.eta, de.excess_pct, yerr=de.excess_ci, color=COL["ours"], marker="o", ms=3, lw=1.6, capsize=1.5,
                    label="excess after drop (%)")
        a2.set_xscale("log")
        a2.set_xticks(list(de.eta), [f"{e:g}" for e in de.eta])
        a2.minorticks_off()
        a2.set_xlabel("step size η")
        a2.set_ylabel("excess cost (%)", color=COL["ours"])
        a3 = a2.twinx()
        a3.plot(de.eta, de.phi_up_pct, color="#D55E00", marker="s", ms=3, lw=1.2, ls="--")
        a3.set_ylabel("windows where Φ rises (%)", color="#D55E00")
        a3.spines["right"].set_visible(True)
        a3.grid(False)
        from ..schemes import OURS_DEFAULTS
        a2.axvline(OURS_DEFAULTS["eta"], color="#444444", lw=0.6, ls=":")
    fig.tight_layout()
    save(fig, "fig_ablation", df)
    save(None, "tab_eta", de)


# ============================================================================================== E11 long runs
def e11_cfgs():
    out = []
    for sc in ("ours", "sbws", "flashflow", "oracle"):
        betas = (0.2, 0.0) if sc == "ours" else (0.0,)
        for beta in betas:
            adv = {"adversary": {"kind": "passive", "frac": 0.1, "beta_ch": beta}}
            for sd in SEEDS[:5]:
                out.append((("E11", sc, beta), build(SC, base(R12H, latency=False), SWITCH, S067, adv, seed=sd, scheme=sc)))
    return out


def e11_plot(res):
    from ..schemes import OURS_DEFAULTS
    plt = plt_style()
    fig, axs = plt.subplots(1, 2, figsize=(7.0, 2.3))
    rows = []
    k = 180
    for sc, beta, nm, c, ls_ in (("ours", 0.2, "Ours, 20 % dishonest choosers", COL["ours"], "-"),
                                 ("ours", 0.0, "Ours", "#56B4E9", "--"),
                                 ("sbws", 0.0, "Tor (sbws)", COL["sbws"], "-"), ("flashflow", 0.0, "FlashFlow", COL["flashflow"], "-"),
                                 ("oracle", 0.0, "Optimal", COL["oracle"], (0, (4, 2)))):
        os_ = res.get(("E11", sc, beta), [])
        if not os_:
            continue
        ex = np.array([smooth(o["excess"], k) for o in os_]) * 100
        m, h = mean_ci(ex)
        t = (np.arange(len(m)) + 1) * k * 10 / 3600
        axs[0].plot(t, m, color=c, ls=ls_, lw=2.0 if c == COL["ours"] else 1.2, label=nm)
        r = dict(arm=nm, n=len(os_))
        for h0, h1 in ((0, 3), (3, 6), (6, 9), (9, 12)):
            sl = slice(h0 * R1H, h1 * R1H)
            r[f"excess_h{h0}_{h1}"] = ms([100 * np.nanmean(o["excess"][sl]) for o in os_])[0]
            if sc == "ours" and beta == 0.2:
                r[f"share_h{h0}_{h1}"] = ms([100 * np.nanmean(((o["att_mid"] + o["att_exit"]) / 2)[sl]) for o in os_])[0]
        rows.append(r)
    att, hon = res.get(("E11", "ours", 0.2), []), {o["cfg"]["seed"]: o for o in res.get(("E11", "ours", 0.0), [])}
    if att:
        sh = np.array([smooth((o["att_mid"] + o["att_exit"]) / 2, k) for o in att]) * 100
        m, h = mean_ci(sh)
        t = (np.arange(len(m)) + 1) * k * 10 / 3600
        axs[1].plot(t, m, color=COL["ours"], lw=2.0, label="accomplices' share")
        axs[1].fill_between(t, m - h, m + h, color=COL["ours"], alpha=0.15, lw=0)
        cap = 100 * float(np.mean([o["c0"][o["A"]].sum() / o["c0"].sum() for o in att]))
        axs[1].axhline(cap, color="#444444", ls=":", lw=0.8)
        axs[1].text(0.02, cap * 0.93, "accomplices' capacity", fontsize=6.5, color="#444444", va="top",
                    transform=axs[1].get_yaxis_transform())
        if hon:
            L, Bd = [], []
            for o in att:
                l, b = cum_vs_bound(o, hon[o["cfg"]["seed"]], OURS_DEFAULTS["w"])
                L.append(l); Bd.append(b)
            n = min(len(x) for x in L)
            rows.append(dict(arm="bound check (12 h)", n=len(L), bound_violated_seeds=int(sum(np.any(l[:n] > b[:n]) for l, b in zip(L, Bd)))))
    axs[0].set_yscale("log")
    axs[0].yaxis.set_major_formatter(__import__("matplotlib").ticker.FuncFormatter(lambda v, _: f"{v:g}"))
    axs[0].set_xlabel("time (h)")
    axs[0].set_ylabel("excess cost, 30-min mean (%)")
    h_, l_ = axs[0].get_legend_handles_labels()
    fig.legend(h_, l_, loc="upper center", ncol=5, bbox_to_anchor=(0.5, 1.07))
    axs[1].set_xlabel("time (h)")
    axs[1].set_ylabel("share of middle/exit choices (%)")
    axs[1].set_ylim(bottom=0)
    fig.tight_layout()
    save(fig, "fig_long_runs", pd.DataFrame(rows))



# ============================================================================================== TH1 guards' band θ1
TH1 = [("0.25", "θ₁ = 0.25 (current)", {}), ("0.1", "θ₁ = 0.1", {"theta_guard": 0.1}),
       ("0.05", "θ₁ = 0.05", {"theta_guard": 0.05}), ("0", "θ₁ = 0", {"theta_guard": 0.0}),
       ("0+ref", "θ₁ = 0, reference from proposals (0.25)", {"theta_guard": 0.0, "ref_theta_guard": 0.25})]


def th1_cfgs():
    out = []
    for k, _, ov in TH1:
        for sd in SEEDS:
            out.append((("TH1", "static", k), build(SC, base(), S067, {"ours": dict(ov, list_log=True)}, seed=sd, scheme="ours")))
            out.append((("TH1", "drop", k), build(SC, base(latency=False), STEPC, S067, {"ours": ov}, seed=sd, scheme="ours")))
            adv = {"adversary": {"kind": "passive", "frac": 0.1, "beta_ch": 0.2}}
            out.append((("TH1", "capture", k), build(SC, base(latency=False), S067, adv, {"ours": ov}, seed=sd, scheme="ours")))
    return out


def th1_plot(res):
    from .paper import guess_attack
    plt = plt_style()
    rows = []
    for k, nm, _ in TH1:
        r = dict(arm=nm, key=k)
        st, dr, ca = res.get(("TH1", "static", k), []), res.get(("TH1", "drop", k), []), res.get(("TH1", "capture", k), [])
        if st:
            r["excess_pct"], r["excess_ci"] = ms([100 * hour2(o["excess"]) for o in st])
            r["slow_1s_pct"], r["slow_1s_ci"] = ms([100 * frac_slow(o) for o in st])
            g = [pd.DataFrame(guess_attack(o, ns=(200, 1000))).set_index("n") for o in st]
            for n in (200, 1000):
                r[f"guess_top1_n{n}_pct"], r[f"guess_top1_n{n}_ci"] = ms([100 * d.loc[n, "top1"] for d in g])
            r["tor_top1_pct"] = 100 * float(np.mean([d.loc[200, "vanilla_top1"] for d in g]))
            r["kl_mean_nats"] = float(np.mean([d.kl_mean.iloc[0] for d in g]))
        if dr:
            r["drop_excess_pct"], r["drop_excess_ci"] = ms([100 * np.nanmean(o["excess"][STEP + 180:STEP + 360]) for o in dr])
        if ca:
            r["capture_share_pct"], r["capture_share_ci"] = ms([att_share(o) for o in ca])
            r["capacity_share_pct"] = 100 * float(np.mean([o["c0"][o["A"]].sum() / o["c0"].sum() for o in ca]))
        rows.append(r)
    df = pd.DataFrame(rows)
    fig, axs = plt.subplots(1, 3, figsize=(7.0, 2.3))
    y = np.arange(len(df))
    cols = [COL["ours"] if k == "0.25" else ("#009E73" if k == "0+ref" else "#9aa9c7") for k in df.key]
    labs = ["0.25 (current)", "0.1", "0.05", "0", "0, shared\nreference"]
    axs[0].barh(y - 0.18, df.excess_pct, xerr=df.excess_ci, height=0.34, color=cols, error_kw=dict(lw=0.8, capsize=1.5),
                label="static, σ = 0.67")
    axs[0].barh(y + 0.18, df.drop_excess_pct, xerr=df.drop_excess_ci, height=0.34, color=cols, alpha=0.45, hatch="///",
                edgecolor="white", error_kw=dict(lw=0.8, capsize=1.5), label="after a capacity drop")
    axs[0].set_xscale("log")
    axs[0].xaxis.set_major_formatter(__import__("matplotlib").ticker.FuncFormatter(lambda v, _: f"{v:g}"))
    axs[0].set_xlabel("excess cost over optimal (%)")
    axs[0].legend(fontsize=6, loc="lower center", bbox_to_anchor=(0.5, 1.0), ncol=1)
    axs[1].barh(y - 0.18, df.guess_top1_n200_pct, xerr=df.guess_top1_n200_ci, height=0.34, color=cols,
                error_kw=dict(lw=0.8, capsize=1.5), label="200 linked circuits")
    axs[1].barh(y + 0.18, df.guess_top1_n1000_pct, xerr=df.guess_top1_n1000_ci, height=0.34, color=cols, alpha=0.45,
                hatch="///", edgecolor="white", error_kw=dict(lw=0.8, capsize=1.5), label="1000 linked circuits")
    axs[1].axvline(df.tor_top1_pct.iloc[0], color="#444444", ls=":", lw=0.8)
    axs[1].set_xlabel("guard guessed correctly (%)")
    axs[1].legend(fontsize=6, loc="lower center", bbox_to_anchor=(0.5, 1.0), ncol=1)
    axs[2].barh(y, df.capture_share_pct, xerr=df.capture_share_ci, height=0.55, color=cols, error_kw=dict(lw=0.8, capsize=1.5))
    axs[2].axvline(df.capacity_share_pct.iloc[0], color="#444444", ls=":", lw=0.8)
    axs[2].set_xlabel("accomplices' share, 20 % dishonest (%)")
    for i, ax in enumerate(axs):
        ax.set_yticks(y, labs if i == 0 else [""] * len(y))
        ax.invert_yaxis()
        ax.grid(axis="y", visible=False)
    axs[0].set_ylabel("guards' band θ₁")
    fig.tight_layout()
    save(fig, "fig_theta1", df)
    return df

# ============================================================================================== main
EXPS = {"E1": (e1_cfgs, e1_plot), "E4": (e4_cfgs, e4_plot), "E3": (e3_cfgs, e3_plot), "E5": (e5_cfgs, e5_plot),
        "E8": (e8_cfgs, e8_plot), "ABL": (abl_cfgs, abl_plot), "E11": (e11_cfgs, e11_plot),
        "TH1": (th1_cfgs, th1_plot)}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--jobs", type=int, default=11)
    ap.add_argument("--only", nargs="*", default=list(EXPS))
    a = ap.parse_args()
    for k in a.only:
        cf, pl = EXPS[k]
        res = run(cf(), a.jobs)
        try:
            pl(res)
        except Exception:
            import traceback
            traceback.print_exc()
        print(f"[{k}] done", flush=True)


if __name__ == "__main__":
    main()
