"""Final evaluation campaign: three versions of our scheme against the literature baselines.

Versions (regretor/schemes/__init__.py VERSIONS; realistic 6 KB probes at B = 100 in all three):
  ours_a  per-guard lists in the θ1 = 0.25 band, earned-share budget, witnesses
  ours_b  shared middle list: clients of every guard sample the committee reference; guards' proposals feed it
  ours_c1 all lists shared: clients sample the reference at both positions; choosers propose one Hedge step from it
          (bands 0.25 / 0.5); no budget, no witness enforcement (dishonest choosers may propose any list)

654 relays, report seeds 3000-3009, fresh cache results/cache_final. Figures are single panels drawn at their
size in the paper (0.9 column width × 3.0 cm), results/figures/final/; tables results/data/final/.

python -m regretor.experiments.final --jobs 11 [--only EFF DYN ...] [--estimate]
"""
import argparse
import os
import time
from multiprocessing import get_context

import numpy as np
import pandas as pd

from . import common
from . import eval as E
from . import paper as _paper  # noqa: F401  (importing paper/eval sets their caches; ours is set below)
from .common import build as _build, mean_ci
from ..schemes import VERSIONS as _VERSIONS


def build(scale, *overrides, seed=0, scheme=None):
    """common.build, plus each version's full parameter set in the config so that the cache key changes whenever
    VERSIONS does (the scheme reads VERSIONS, not this entry)."""
    if scheme in _VERSIONS:
        overrides = overrides + ({"version_params": dict(_VERSIONS[scheme])},)
    return _build(scale, *overrides, seed=seed, scheme=scheme)

common.CACHE = os.path.join(common.RESULTS, "cache_final")
E.FIGD = os.path.join(common.FIG_DIR, "final")
E.DATAD = os.path.join(common.DATA_DIR, "final")
SEEDS = list(range(3000, 3010))
SC = "scaled"
R1H, R2H, R6H, R12H = E.R1H, E.R2H, E.R6H, E.R12H
STEP, STEPC, SWITCH = E.STEP, E.STEPC, E.SWITCH
S067 = E.S067
ms, smooth, hour2, save = E.ms, E.smooth, E.hour2, E.save
R4H = 4 * R1H                 # static runs last 4 h; headline excess is hours 3-4 (shared versions converge in hours)


def h34(x):
    return float(np.nanmean(np.asarray(x)[3 * R1H:4 * R1H]))

VERS = ["ours_a", "ours_b"]          # (c) = ours_c1 appears only as a row of the θ1 figure
BASE = ["sbws", "flashflow", "peerflow", "car", "predictor"]
LAB = dict(E.LAB, ours_a="Ours, per-guard", ours_b="Ours, shared middle", ours_c1="Ours, all shared")
COL = dict(E.COL, ours_a="#0047AB", ours_b="#7A3E9D", ours_c1="#B07AA1")
LS = dict(E.LS, ours_a="-", ours_b=(0, (4, 1.5)), ours_c1=(0, (1.2, 1.2)))
MK = dict(E.MK, ours_a="o", ours_b="d", ours_c1="*")
MAIN = BASE + VERS + ["oracle"]
ALL = ["vanilla"] + BASE + ["claps_cr", "thesis"] + VERS + ["oracle"]
SIGMAS = [("0", 0.0), ("0.25", 0.25), ("0.5", 0.5), ("0.67", 0.67)]
ADV_CAP = {"kind": "passive", "frac": 0.1, "beta_ch": 0.2}
STRAT = {"persistent": {"byz_strategy": "persistent"},
         "bait-and-switch": {"byz_strategy": "bait_switch", "byz_switch_round": R1H},
         "extreme": {"byz_strategy": "extreme"}}
PROBE_KB = 6.0
W_S = {"ours_a": 150.0, "ours_b": 150.0, "ours_c1": 150.0}     # window length (s): w = 15 rounds of 10 s


def lw(k):
    return 1.7 if k in VERS else 1.0


def zo(k):
    return 5 if k in VERS else 3


# ---------------------------------------------------------------------------------------------- figure size
FW, FH = 3.15, 1.25          # inches: 0.9 × PoPETs column width × 3.0 cm


def plt_small():
    plt = E.plt_style()
    plt.rcParams.update({"font.size": 6.5, "axes.labelsize": 6.5, "xtick.labelsize": 6, "ytick.labelsize": 6,
                         "legend.fontsize": 5.4, "lines.linewidth": 1.0, "legend.handlelength": 1.6,
                         "legend.labelspacing": 0.25, "legend.borderaxespad": 0.2, "axes.titlesize": 6.5,
                         "xtick.major.size": 2.5, "ytick.major.size": 2.5, "xtick.major.pad": 1.5, "ytick.major.pad": 1.5,
                         "axes.labelpad": 2.0})
    return plt


def fig1(legend_w=0.0):
    """One panel at final size; legend_w inches reserved on the right for an outside legend."""
    plt = plt_small()
    fig = plt.figure(figsize=(FW, FH))
    right = 1.0 - legend_w / FW
    ax = fig.add_axes([0.13, 0.27, right - 0.15, 0.68])
    return plt, fig, ax


def legend_right(ax, legend_w, **kw):
    if legend_w > 0:
        ax.legend(loc="center left", bbox_to_anchor=(1.02, 0.5), **kw)


def logfmt(axis):
    axis.set_major_formatter(__import__("matplotlib").ticker.FuncFormatter(lambda v, _: f"{v:g}"))


def savef(fig, name, df=None):
    # fixed size (no tight bbox) so the PDF is exactly the size it is placed at
    os.makedirs(E.FIGD, exist_ok=True)
    from matplotlib.ticker import NullFormatter
    for ax in fig.axes:
        if ax.get_xscale() == "log":
            ax.xaxis.set_minor_formatter(NullFormatter())
        if ax.get_yscale() == "log":
            ax.yaxis.set_minor_formatter(NullFormatter())
    fig.savefig(os.path.join(E.FIGD, f"{name}.pdf"))
    fig.savefig(os.path.join(E.FIGD, f"{name}.png"), dpi=300)
    import matplotlib.pyplot as plt
    plt.close(fig)
    if df is not None:
        save(None, name, df)


# ---------------------------------------------------------------------------------------------- run + reduce
def _reduce(path):
    import pickle
    with open(path, "rb") as f:
        o = pickle.load(f)
    if "error" in o:
        return {"error": o["error"], "traceback": o["traceback"], "cfg": o["cfg"]}
    r = {"cfg": o["cfg"], "excess": np.asarray(o["excess"], np.float32), "lat_hist": o.get("lat_hist"),
         "cap_share": float(o["c0"][o["A"]].sum() / o["c0"].sum()) if o["A"].any() else np.nan,
         "probe_frac": float(np.nansum(o["probe"]) / np.nansum(o["N"] * 3)) if "probe" in o else np.nan}
    if o["A"].any():
        r["att"] = ((o["att_mid"] + o["att_exit"]) / 2).astype(np.float32)
        r["att_mid"] = np.asarray(o["att_mid"], np.float32)
        r["att_exit"] = np.asarray(o["att_exit"], np.float32)
        r["N"] = np.asarray(o["N"], np.float64)
    if "failed" in o:
        r["failed"] = np.asarray(o["failed"], np.float32)
    ss = o.get("scheme_stats") or {}
    wl = ss.get("wlog") if isinstance(ss, dict) else None
    if wl:
        g = lambda k: np.array([w.get(k, np.nan) for w in wl], float)
        r["tv_mid"], r["tv_exit"] = g("tv_ref_mid"), g("tv_ref_exit")
        r["ppc_mid"], r["ppc_exit"] = g("probes_per_chooser_mid"), g("probes_per_chooser_exit")
        r["dPhi"], r["eta_max"] = g("dPhi"), np.minimum(g("eta_max_mid"), g("eta_max_exit"))
        if "KD_mid" in wl[0]:
            keep = ("KD_mid", "refA_mid", "K_mid", "capD_mid", "capH_mid", "comm_S_mid", "comm_byz_mid", "comm_ebarA_mid",
                    "comm_muA_mid")
            r["scheme_stats"] = {"wlog": [{k: w.get(k) for k in keep} for w in wl]}
        if "guess" in o:
            r["guess"] = o["guess"]
        elif ss.get("lists_mid") is not None:
            from .paper import guess_attack
            r["guess"] = pd.DataFrame(guess_attack(o, ns=(10, 50, 200, 1000))).set_index("n")
    return r


def slim(path):
    """Keep only what the reductions read: guard guessing is computed here and the list history dropped
    (a 654-relay list-logging run is ~48 MB, the disk is shared)."""
    import pickle
    with open(path, "rb") as f:
        o = pickle.load(f)
    ss = o.get("scheme_stats")
    if "error" in o or not isinstance(ss, dict) or o.get("_slim"):
        return path
    if ss.get("lists_mid") is not None:
        from .paper import guess_attack
        o["guess"] = pd.DataFrame(guess_attack(o, ns=(10, 50, 200, 1000))).set_index("n")
    o["scheme_stats"] = {"wlog": ss.get("wlog"), **{k: v for k, v in ss.items() if str(k).startswith("anch")}}
    o["_slim"] = True
    tmp = path + f".tmp{os.getpid()}"
    with open(tmp, "wb") as f:
        pickle.dump(o, f)
    os.replace(tmp, path)
    return path


def _work_slim(cfg):
    return slim(common._worker(cfg))


def run(groups, jobs):
    cfgs = [c for _, c in groups]
    cost = {"predictor": 6, "car": 4, "thesis": 3}
    order = sorted(range(len(cfgs)), key=lambda i: -cfgs[i]["time"]["rounds"] * cost.get(cfgs[i]["scheme"], 2))
    os.makedirs(common.CACHE, exist_ok=True)
    todo = [cfgs[i] for i in order if not os.path.exists(os.path.join(common.CACHE, common._key(cfgs[i]) + ".pkl"))]
    print(f"running {len(todo)} / {len(cfgs)} configs", flush=True)
    t0 = time.time()
    ctx = get_context("fork")
    if todo:
        with ctx.Pool(jobs, maxtasksperchild=4) as pool:
            for i, _ in enumerate(pool.imap_unordered(_work_slim, todo)):
                if (i + 1) % 20 == 0 or i + 1 == len(todo):
                    print(f"  done {i + 1}/{len(todo)}  {(time.time() - t0) / 60:.1f} min", flush=True)
    paths = [os.path.join(common.CACHE, common._key(c) + ".pkl") for c in cfgs]
    with ctx.Pool(jobs, maxtasksperchild=8) as pool:
        red = pool.map(_reduce, paths, chunksize=1)
    res = {}
    for (k, _), o in zip(groups, red):
        if "error" in o:
            print("ERROR", k, o["error"], o["traceback"][-1200:])
            continue
        res.setdefault(k, []).append(o)
    for k in res:
        res[k].sort(key=lambda o: o["cfg"]["seed"])
    return res


def decompose(att, hon, theta=0.25, gamma=0.05, Gamma=3.0):
    """Theorem 6.4 at the middle position, split into terms (cumulative circuits over the run):
    LHS = Σ_t y_t(A) − y*_t(A), y* from the all-honest run with the same seed;
    dishonest = Σ D_t − (K_D/K) y*_t(A); poisoning = Σ K_H (e^{−θ}π̄_{t}(A) − y*_t(A)/K_t)^+ (honest traffic the band floor
    holds on A); honest_eq = Σ H_t − (K_H/K) y*_t(A) − poisoning. Bounds: the theorem's
    K_D Σπ̄(A) + K_D r̂(A)(Γ+γ|I|); the corrected bound adds the poisoning term with π̄ replaced by π̂, the
    Prop. 6.3 envelope π̂_{k+1}(u) = π̂_k(u)(1 + ē_k(u)/(1/2 − β'_k))/S_k at each reference update."""
    wa, wh = att["scheme_stats"]["wlog"], hon["scheme_stats"]["wlog"]
    n = min(len(wa), len(wh))
    wa, wh = wa[:n], wh[:n]
    g = lambda W, k: np.array([np.nan if w.get(k) is None else w[k] for w in W], float)
    D, H, KD, K = g(wa, "capD_mid"), g(wa, "capH_mid"), g(wa, "KD_mid"), g(wa, "K_mid")
    Ys, Ks = g(wh, "capH_mid"), g(wh, "K_mid")
    refA = np.array([w["refA_mid"] for w in wa])                       # reference after each window's update
    ref_in = np.vstack([refA[:1], refA[:-1]])                           # reference in force during the window
    KH = K - KD
    ys_share = Ys / np.maximum(Ks, 1)                                   # all-honest share of circuits on A
    lhs = np.cumsum(D + H - Ys * K / np.maximum(Ks, 1))
    dis = np.cumsum(D - KD * ys_share)
    pois = np.cumsum(KH * np.maximum(np.exp(-theta) * ref_in.sum(1) - ys_share, 0.0))
    heq = np.cumsum(H - KH * ys_share) - pois
    I = np.arange(1, n + 1)
    bound = np.cumsum(KD * ref_in.sum(1)) + KD.mean() * np.maximum.accumulate(ref_in, axis=0).sum(1) * (Gamma + gamma * I)
    # Prop. 6.3 envelope on the accomplices' reference shares
    pi_hat = np.empty_like(refA)
    cur = refA[0].copy()
    for t, w in enumerate(wa):
        pi_hat[t] = cur
        if w.get("comm_S_mid") is not None:
            c = 1.0 / max(0.5 - float(w["comm_byz_mid"]), 1e-3)
            cur = cur * (1.0 + c * np.asarray(w["comm_ebarA_mid"])) / float(w["comm_S_mid"])
    pi_in = np.vstack([pi_hat[:1], pi_hat[:-1]])
    pois_hat = np.cumsum(KH * np.maximum(np.exp(-theta) * pi_in.sum(1) - ys_share, 0.0))
    return dict(lhs=lhs, dishonest=dis, poisoning=pois, honest_eq=heq, bound=bound, bound_measured_ref=bound + pois,
                bound_corrected=bound + pois_hat, pi_hat_over_ref=float(pi_hat[-1].sum() / max(refA[-1].sum(), 1e-12)))


def cap_of(os_):
    return 100 * float(np.nanmean([o["cap_share"] for o in os_]))


def share(o, sl=slice(R1H, None)):
    return 100 * float(np.nanmean(o["att"][sl]))


# ============================================================================================== EFF efficiency vs σ
def eff_cfgs():
    out = []
    for lab, s in SIGMAS:
        for sc in ALL:
            for sd in SEEDS:
                out.append((("EFF", lab, sc), build(SC, E.base(R4H), {"directory": {"mismatch_sigma": s}}, seed=sd, scheme=sc)))
    return out


def eff_plot(res):
    rows = []
    for lab, _ in SIGMAS:
        for sc in ALL:
            os_ = res.get(("EFF", lab, sc), [])
            if not os_:
                continue
            r = dict(sigma=lab, scheme=LAB[sc], key=sc, n=len(os_))
            for nm, f in (("excess_pct", lambda o: 100 * h34(o["excess"])),
                          ("excess_2h_pct", lambda o: 100 * hour2(o["excess"])),
                          ("p50_s", lambda o: E.lat_q(o, .5)), ("slow_1s_pct", lambda o: 100 * E.frac_slow(o, 1.0)),
                          ("overloaded_pct", lambda o: 100 * E.frac_slow(o, 25.0)),
                          ("probe_traffic_pct", lambda o: 100 * o["probe_frac"]),
                          ("tv_mid_pct", lambda o: 100 * np.nanmean(o["tv_mid"][len(o["tv_mid"]) // 2:]) if "tv_mid" in o else np.nan),
                          ("tv_exit_pct", lambda o: 100 * np.nanmean(o["tv_exit"][len(o["tv_exit"]) // 2:]) if "tv_exit" in o else np.nan)):
                r[nm], r[nm + "_ci"] = ms([f(o) for o in os_])
            rows.append(r)
    df = pd.DataFrame(rows)
    save(None, "tab_efficiency", df)
    x = np.arange(len(SIGMAS))
    for metric, ylab, name, logy in (("excess_pct", "excess cost (%)", "fig_eff_excess", True),
                                     ("slow_1s_pct", "circuits > 1 s (%)", "fig_eff_slow", False)):
        plt, fig, ax = fig1(legend_w=1.12)
        for sc in MAIN:
            d = df[df.key == sc].set_index("sigma").reindex([s[0] for s in SIGMAS])
            ax.errorbar(x, d[metric], yerr=d[metric + "_ci"], color=COL[sc], lw=lw(sc), ls=LS.get(sc, "-"), marker=MK[sc],
                        ms=2.6, capsize=1.2, elinewidth=0.6, label=LAB[sc], zorder=zo(sc))
        if logy:
            ax.set_yscale("log")
            logfmt(ax.yaxis)
        else:
            ax.set_ylim(bottom=0)
        ax.set_xticks(x, [s[0] for s in SIGMAS])
        ax.set_xlabel("error of the consensus weights (σ)")
        ax.set_ylabel(ylab)
        legend_right(ax, 1.12)
        savef(fig, name)
    # latency CDF at σ = 0.67, axis ends before the overload latency (~31 s)
    from ..metrics import hist_cdf
    plt, fig, ax = fig1(legend_w=1.12)
    for sc in MAIN:
        os_ = res.get(("EFF", "0.67", sc), [])
        if os_:
            xx, cdf = hist_cdf(np.sum([o["lat_hist"] for o in os_], 0))
            ax.plot(xx, 100 * cdf, color=COL[sc], lw=lw(sc), ls=LS.get(sc, "-"), label=LAB[sc], zorder=zo(sc))
    ax.set_xscale("log")
    ax.set_xlim(0.08, 25)
    logfmt(ax.xaxis)
    ax.set_xlabel("circuit round trip incl. queueing (s), σ = 0.67")
    ax.set_ylabel("circuits (%)")
    legend_right(ax, 1.12)
    savef(fig, "fig_latency_cdf")
    # convergence over time at σ = 0.67
    plt, fig, ax = fig1(legend_w=1.12)
    for sc in MAIN:
        os_ = res.get(("EFF", "0.67", sc), [])
        if os_:
            ex = np.array([smooth(o["excess"], 15) for o in os_]) * 100
            m, h = mean_ci(ex)
            t = (np.arange(len(m)) + 1) * 15 * 10 / 60
            ax.plot(t, m, color=COL[sc], lw=lw(sc), ls=LS.get(sc, "-"), label=LAB[sc], zorder=zo(sc))
            ax.fill_between(t, m - h, m + h, color=COL[sc], alpha=0.12, lw=0)
    ax.set_yscale("log")
    logfmt(ax.yaxis)
    ax.set_xlabel("time (min), σ = 0.67")
    ax.set_ylabel("excess cost (%)")
    legend_right(ax, 1.12)
    savef(fig, "fig_convergence")
    # overhead of probing (realistic 6 KB probes, B = 100, 2.5-min windows)
    ov = []
    for sc in VERS:
        os_ = res.get(("EFF", "0.67", sc), [])
        if not os_:
            continue
        ppg = ms([np.nanmean(o["ppc_mid"]) for o in os_])
        ppm = ms([np.nanmean(o["ppc_exit"]) for o in os_])
        ov.append(dict(version=LAB[sc], probes_per_guard_window=ppg[0], probes_per_middle_window=ppm[0],
                       kBps_per_guard=ppg[0] * PROBE_KB / W_S[sc], kBps_per_middle=ppm[0] * PROBE_KB / W_S[sc],
                       probe_share_of_traffic_pct=ms([100 * o["probe_frac"] for o in os_])[0], probe_kb=PROBE_KB,
                       window_s=W_S[sc]))
    save(None, "tab_overhead", pd.DataFrame(ov))
    return df


# ============================================================================================== DYN capacity drop + hourly switching
def dyn_cfgs():
    out = []
    for cond, ov in (("drop", {**STEPC, **S067}), ("switch", {**SWITCH, **S067})):
        for sc in MAIN + ["vanilla"]:
            for sd in SEEDS:
                out.append((("DYN", cond, sc), build(SC, E.base(latency=False), ov, seed=sd, scheme=sc)))
    return out


def recovery_min(ex, pre, k=6, tol=1.5):
    """Minutes after the drop until the 1-min excess stays within tol × the pre-drop level (nan if never)."""
    s = smooth(ex[STEP:], k)
    ok = s <= tol * pre
    for i in range(len(ok)):
        if ok[i:].all():
            return i * k * 10 / 60
    return np.nan


def dyn_plot(res):
    rows = []
    plt, fig, ax = fig1(legend_w=1.12)
    for sc in MAIN:
        os_ = res.get(("DYN", "drop", sc), [])
        if not os_:
            continue
        ex = np.array([smooth(o["excess"], 6) for o in os_]) * 100
        m, h = mean_ci(ex)
        t = (np.arange(len(m)) + 1) * 6 * 10 / 60
        ax.plot(t, m, color=COL[sc], lw=lw(sc), ls=LS.get(sc, "-"), label=LAB[sc], zorder=zo(sc))
        ax.fill_between(t, m - h, m + h, color=COL[sc], alpha=0.10, lw=0)
    ax.axvline(STEP * 10 / 60, color="#444444", lw=0.6, ls=":")
    ax.set_yscale("log")
    logfmt(ax.yaxis)
    ax.set_xlabel("time (min); capacity drop at 37 min")
    ax.set_ylabel("excess cost (%)")
    legend_right(ax, 1.12)
    savef(fig, "fig_drop")
    for sc in MAIN + ["vanilla"]:
        for cond in ("drop", "switch"):
            os_ = res.get(("DYN", cond, sc), [])
            if not os_:
                continue
            r = dict(condition=cond, scheme=LAB[sc], key=sc, n=len(os_))
            if cond == "drop":
                r["pre_pct"], r["pre_ci"] = ms([100 * np.nanmean(o["excess"][STEP - 72:STEP]) for o in os_])
                r["0_30_pct"], r["0_30_ci"] = ms([100 * np.nanmean(o["excess"][STEP:STEP + 180]) for o in os_])
                r["30_60_pct"], r["30_60_ci"] = ms([100 * np.nanmean(o["excess"][STEP + 180:STEP + 360]) for o in os_])
                r["end_pct"], r["end_ci"] = ms([100 * np.nanmean(o["excess"][-72:]) for o in os_])
                rec = [recovery_min(np.asarray(o["excess"]), np.nanmean(o["excess"][STEP - 72:STEP])) for o in os_]
                r["recovery_min"], r["recovery_ci"] = ms(rec)
                r["recovered_seeds"] = int(np.sum(~np.isnan(rec)))
            else:
                r["excess_pct"], r["excess_ci"] = ms([100 * np.nanmean(o["excess"][R1H // 2:]) for o in os_])
            rows.append(r)
    df = pd.DataFrame(rows)
    save(None, "tab_dynamics", df)
    return df


# ============================================================================================== GAME MirageFlow + attacks on probes
CLUSTER = E.CLUSTER
GAME = E.E3_GAME


def game_cfgs():
    out = []
    for n in CLUSTER:
        adv = {"adversary": {"kind": "mirageflow", "frac": 0.05, "cluster_n": n}}
        for sc in BASE + VERS:
            for sd in SEEDS:
                out.append((("MF", n, sc), build(SC, E.base(R4H, latency=False), S067, adv, seed=sd, scheme=sc)))
    for nm, adv in GAME:
        for sc in VERS:
            for sd in SEEDS:
                out.append((("GAME", nm, sc), build(SC, E.base(R4H, latency=False), S067, {"adversary": adv}, seed=sd, scheme=sc)))
    return out


def game_plot(res):
    rows = []
    plt, fig, ax = fig1(legend_w=1.12)
    cap = None
    for sc in BASE + VERS:
        ys, hs = [], []
        for n in CLUSTER:
            os_ = res.get(("MF", n, sc), [])
            if not os_:
                ys.append(np.nan); hs.append(np.nan); continue
            cap = cap_of(os_)
            m, h = ms([share(o, slice(3 * R1H, R4H)) for o in os_])
            xm, xh = ms([100 * h34(o["excess"]) for o in os_])
            ys.append(m); hs.append(h)
            rows.append(dict(cluster_n=n, scheme=LAB[sc], key=sc, att_share_pct=m, att_share_ci=h, excess_pct=xm, excess_ci=xh,
                             att_share_2h_pct=ms([share(o, slice(R1H, R2H)) for o in os_])[0],
                             excess_2h_pct=ms([100 * hour2(o["excess"]) for o in os_])[0], capacity_share_pct=cap))
        ax.errorbar(CLUSTER, ys, yerr=hs, color=COL[sc], lw=lw(sc), ls=LS.get(sc, "-"), marker=MK[sc], ms=2.6, capsize=1.2,
                    elinewidth=0.6, label=LAB[sc], zorder=zo(sc))
    if cap is not None:
        ax.axhline(cap, color="#444444", lw=0.7, ls=":", label="attacker's capacity")
    ax.set_xscale("log")
    ax.set_xticks(CLUSTER, [str(c) for c in CLUSTER])
    ax.minorticks_off()
    ax.set_xlabel("relays per co-resident cluster (n)")
    ax.set_ylabel("attacker's share (%)")
    legend_right(ax, 1.12)
    savef(fig, "fig_mirageflow", pd.DataFrame(rows))
    g = []
    for nm, _ in GAME:
        for sc in VERS:
            os_ = res.get(("GAME", nm, sc), [])
            if not os_:
                continue
            r = dict(attack=nm, version=LAB[sc], key=sc, n=len(os_), capacity_share_pct=cap_of(os_))
            r["mid_share_pct"], r["mid_share_ci"] = ms([100 * np.nanmean(o["att_mid"][3 * R1H:]) for o in os_])
            r["exit_share_pct"], r["exit_share_ci"] = ms([100 * np.nanmean(o["att_exit"][3 * R1H:]) for o in os_])
            r["excess_pct"], r["excess_ci"] = ms([100 * h34(o["excess"]) for o in os_])
            r["mid_share_2h_pct"] = ms([100 * np.nanmean(o["att_mid"][R1H:R2H]) for o in os_])[0]
            r["exit_share_2h_pct"] = ms([100 * np.nanmean(o["att_exit"][R1H:R2H]) for o in os_])[0]
            r["excess_2h_pct"] = ms([100 * hour2(o["excess"]) for o in os_])[0]
            if "failed" in os_[0]:
                r["circuits_failed_pct"] = ms([100 * np.nanmean(o["failed"][3 * R1H:]) for o in os_])[0]
            g.append(r)
    save(None, "tab_gaming", pd.DataFrame(g))


# ============================================================================================== CAP capture by dishonest choosers
def cap_cfgs():
    out = []
    for sc in VERS:
        for sd in SEEDS:
            out.append((("CAP", sc, "honest"), build(SC, E.base(R6H, latency=False), S067,
                                                     {"adversary": dict(ADV_CAP, beta_ch=0.0)}, seed=sd, scheme=sc)))
            for st, ov in STRAT.items():
                out.append((("CAP", sc, st), build(SC, E.base(R6H, latency=False), S067, {"adversary": dict(ADV_CAP, **ov)},
                                                   seed=sd, scheme=sc)))
    for sd in SEEDS:     # (a) with every witness captured: lists not enforced
        out.append((("CAP", "ours_a", "no enforcement"), build(SC, E.base(R6H, latency=False), S067, {"adversary": ADV_CAP},
                                                               {"ours": {"witnesses_captured_frac": 1.0}}, seed=sd, scheme="ours_a")))
    return out


def cap_plot(res):
    rows = []
    cap = None
    for sc in VERS:
        for st in ["honest"] + list(STRAT) + (["no enforcement"] if sc == "ours_a" else []):
            os_ = res.get(("CAP", sc, st), [])
            if not os_:
                continue
            cap = cap_of(os_)
            r = dict(version=LAB[sc], key=sc, strategy=st, n=len(os_), capacity_share_pct=cap)
            for h0, h1 in ((1, 2), (1, 6), (5, 6)):
                r[f"share_h{h0}_{h1}_pct"], r[f"share_h{h0}_{h1}_ci"] = ms([share(o, slice(h0 * R1H, h1 * R1H)) for o in os_])
            r["excess_pct"], r["excess_ci"] = ms([100 * np.nanmean(o["excess"][R1H:]) for o in os_])
            rows.append(r)
    # bound check for (a): cumulative excess circuits through accomplices vs Thm. 6.4
    att = res.get(("CAP", "ours_a", "persistent"), [])
    hon = {o["cfg"]["seed"]: o for o in res.get(("CAP", "ours_a", "honest"), [])}
    if att and hon:
        L, Bd = [], []
        for o in att:
            if o["cfg"]["seed"] in hon:
                l, b = E.cum_vs_bound(o, hon[o["cfg"]["seed"]], 15)
                L.append(l); Bd.append(b)
        n = min(len(x) for x in L)
        rows.append(dict(version=LAB["ours_a"], key="ours_a", strategy="bound check (Thm. 6.4)", n=len(L),
                         bound_violated_seeds=int(sum(np.any(l[:n] > b[:n]) for l, b in zip(L, Bd)))))
    df = pd.DataFrame(rows)
    save(None, "tab_capture", df)
    # Theorem 6.4 decomposition in every capture run (middle position), against the same seed's honest run
    dec_rows = []
    for sc in VERS:
        hon = {o["cfg"]["seed"]: o for o in res.get(("CAP", sc, "honest"), [])}
        th = 0.25 if sc == "ours_a" else 0.0
        for st in list(STRAT) + (["no enforcement"] if sc == "ours_a" else []):
            for o in res.get(("CAP", sc, st), []):
                if o["cfg"]["seed"] not in hon:
                    continue
                d = decompose(o, hon[o["cfg"]["seed"]], theta=th)
                dec_rows.append(dict(version=LAB[sc], strategy=st, seed=o["cfg"]["seed"], lhs=d["lhs"][-1],
                                     dishonest=d["dishonest"][-1], honest_eq=d["honest_eq"][-1], poisoning=d["poisoning"][-1],
                                     thm64_bound=d["bound"][-1], thm64_violated=bool(np.any(d["lhs"] > d["bound"])),
                                     bound_measured_ref=d["bound_measured_ref"][-1],
                                     corrected_bound=d["bound_corrected"][-1],
                                     corrected_violated=bool(np.any(d["lhs"] > d["bound_corrected"])),
                                     corrected_slack=d["bound_corrected"][-1] / max(d["lhs"][-1], 1.0),
                                     pi_hat_over_ref=d["pi_hat_over_ref"]))
    save(None, "tab_thm64_decomposition", pd.DataFrame(dec_rows))
    plt, fig, ax = fig1(legend_w=1.12)
    k = 30
    for sc in VERS:
        for st, alpha in (("persistent", 1.0), ("extreme", 0.55)):
            os_ = res.get(("CAP", sc, st), [])
            if not os_ or st == "extreme":
                continue
            sh = np.array([smooth(o["att"], k) for o in os_]) * 100
            m, h = mean_ci(sh)
            t = (np.arange(len(m)) + 1) * k * 10 / 3600
            nm = "all shared, extreme lists" if st == "extreme" else LAB[sc]
            ax.plot(t, m, color=COL[sc] if st == "persistent" else "#D55E00", lw=lw(sc), ls=LS[sc], label=nm, zorder=zo(sc))
            ax.fill_between(t, m - h, m + h, color=COL[sc] if st == "persistent" else "#D55E00", alpha=0.12, lw=0)
    if cap is not None:
        ax.axhline(cap, color="#444444", lw=0.7, ls=":", label="their capacity")
    ax.set_xlabel("time (h), 20 % dishonest choosers")
    ax.set_ylabel("accomplices (%)")
    legend_right(ax, 1.12)
    savef(fig, "fig_capture")
    return df


# ============================================================================================== TH1 θ1 sweep + guard discovery
TH1 = [("a0.25", "θ₁ = 0.25 (per-guard lists)", "ours_a", {}), ("a0.1", "θ₁ = 0.1", "ours_a", {"theta_guard": 0.1}),
       ("a0.05", "θ₁ = 0.05", "ours_a", {"theta_guard": 0.05}), ("a0", "θ₁ = 0", "ours_a", {"theta_guard": 0.0}),
       ("b", "shared middle list", "ours_b", {}), ("c", "all lists shared", "ours_c1", {})]


def th1_cfgs():
    out = []
    for k, _, sc, ov in TH1:
        for sd in SEEDS:
            out.append((("TH1", "static", k), build(SC, E.base(R4H), S067, {"ours": dict(ov, list_log=True)}, seed=sd, scheme=sc)))
            out.append((("TH1", "drop", k), build(SC, E.base(latency=False), STEPC, S067, {"ours": ov}, seed=sd, scheme=sc)))
            out.append((("TH1", "capture", k), build(SC, E.base(R6H, latency=False), S067, {"adversary": dict(ADV_CAP, byz_strategy="persistent")},
                                                     {"ours": ov} if ov else None, seed=sd, scheme=sc)))
    return out


def th1_plot(res):
    rows, gd = [], []
    for k, nm, sc, _ in TH1:
        r = dict(arm=nm, key=k)
        st, dr, ca = res.get(("TH1", "static", k), []), res.get(("TH1", "drop", k), []), res.get(("TH1", "capture", k), [])
        if st:
            r["excess_pct"], r["excess_ci"] = ms([100 * h34(o["excess"]) for o in st])
            r["excess_2h_pct"], r["excess_2h_ci"] = ms([100 * hour2(o["excess"]) for o in st])
            r["slow_1s_pct"], r["slow_1s_ci"] = ms([100 * E.frac_slow(o) for o in st])
            for n in (10, 50, 200, 1000):
                r[f"guess_n{n}_pct"], r[f"guess_n{n}_ci"] = ms([100 * o["guess"].loc[n, "top1"] for o in st])
            r["tor_guess_pct"] = 100 * float(np.mean([o["guess"].loc[200, "vanilla_top1"] for o in st]))
        if dr:
            r["drop_30_60_pct"], r["drop_30_60_ci"] = ms([100 * np.nanmean(o["excess"][STEP + 180:STEP + 360]) for o in dr])
        if ca:
            r["capture_pct"], r["capture_ci"] = ms([share(o) for o in ca])
            r["capacity_share_pct"] = cap_of(ca)
        rows.append(r)
    df = pd.DataFrame(rows)
    save(None, "tab_theta1", df)
    y = np.arange(len(df))
    labs = ["θ₁ 0.25", "θ₁ 0.1", "θ₁ 0.05", "θ₁ 0", "shared middle", "all shared"]
    cols = ["#0047AB", "#9aa9c7", "#9aa9c7", "#9aa9c7", "#0047AB", "#0047AB"]
    hatch = [None, None, None, None, "....", "xxxx"]
    for metric, ci, metric2, ci2, xlab, name, leg in (
            ("excess_pct", "excess_ci", "drop_30_60_pct", "drop_30_60_ci", "excess cost (%)", "fig_theta1_excess",
             ("static, σ = 0.67", "30–60 min after a drop")),
            ("guess_n200_pct", "guess_n200_ci", "guess_n1000_pct", "guess_n1000_ci", "guard guessed correctly (%)",
             "fig_theta1_guess", ("200 linked circuits", "1000 linked circuits"))):
        plt, fig, ax = fig1()
        fig.axes[0].set_position([0.22, 0.26, 0.74, 0.62])
        ax.barh(y - 0.19, df[metric], xerr=df[ci], height=0.36, color=cols, hatch=hatch, edgecolor="white", lw=0,
                error_kw=dict(lw=0.6, capsize=1.0), label=leg[0])
        ax.barh(y + 0.19, df[metric2], xerr=df[ci2], height=0.36, color=cols, alpha=0.45, hatch=hatch, edgecolor="white",
                lw=0, error_kw=dict(lw=0.6, capsize=1.0), label=leg[1])
        if "guess" in metric:
            ax.axvline(df.tor_guess_pct.iloc[0], color="#444444", ls=":", lw=0.7)
        ax.set_yticks(y, labs)
        ax.invert_yaxis()
        ax.grid(axis="y", visible=False)
        ax.set_xlabel(xlab)
        ax.legend(loc="lower center", bbox_to_anchor=(0.5, 1.0), ncol=2)
        savef(fig, name)
    # guard discovery curve: guessing accuracy vs linked circuits for the three versions
    plt, fig, ax = fig1(legend_w=1.12)
    ns = (10, 50, 200, 1000)
    tor = None
    for k, sc in (("a0.25", "ours_a"), ("b", "ours_b"), ("c", "ours_c1")):
        st = res.get(("TH1", "static", k), [])
        if not st:
            continue
        top = np.array([[100 * o["guess"].loc[n, "top1"] for n in ns] for o in st])
        m, h = mean_ci(top)
        tor = 100 * float(np.mean([o["guess"].loc[200, "vanilla_top1"] for o in st]))
        ax.errorbar(ns, m, yerr=h, color=COL[sc], lw=lw(sc), ls=LS[sc], marker=MK[sc], ms=2.6, capsize=1.2, elinewidth=0.6,
                    label=LAB[sc])
        for i, n in enumerate(ns):
            gd.append(dict(version=LAB[sc], n=n, top1_pct=m[i], top1_ci=h[i], tor_top1_pct=tor))
    if tor is not None:
        ax.axhline(tor, color="#444444", ls=":", lw=0.8, label="Tor (largest guard)")
    ax.set_xscale("log")
    ax.set_xticks(ns, [str(n) for n in ns])
    ax.minorticks_off()
    ax.set_xlabel("circuits of one client linked by the adversary")
    ax.set_ylabel("guard guessed (%)")
    ax.set_ylim(0, 100)
    legend_right(ax, 1.12)
    savef(fig, "fig_guard_discovery", pd.DataFrame(gd))
    return df


# ============================================================================================== LONG 12-hour runs
def long_cfgs():
    out = []
    for sc in VERS + ["sbws", "flashflow", "oracle"]:
        for beta in ((0.0, 0.2) if sc in VERS else (0.0,)):
            for sd in SEEDS:
                out.append((("LONG", sc, beta), build(SC, E.base(R12H, latency=False), SWITCH, S067,
                                                      {"adversary": dict(ADV_CAP, beta_ch=beta)}, seed=sd, scheme=sc)))
    return out


def long_plot(res):
    rows = []
    plt, fig, ax = fig1(legend_w=1.12)
    k = 180
    for sc in VERS + ["sbws", "flashflow", "oracle"]:
        for beta in ((0.0, 0.2) if sc in VERS else (0.0,)):
            os_ = res.get(("LONG", sc, beta), [])
            if not os_:
                continue
            r = dict(scheme=LAB[sc], key=sc, dishonest_choosers=beta, n=len(os_))
            for h0 in (0, 3, 6, 9):
                sl = slice(h0 * R1H, (h0 + 3) * R1H)
                r[f"excess_h{h0}_{h0 + 3}_pct"], r[f"excess_h{h0}_{h0 + 3}_ci"] = ms([100 * np.nanmean(o["excess"][sl]) for o in os_])
                if beta > 0:
                    r[f"share_h{h0}_{h0 + 3}_pct"], r[f"share_h{h0}_{h0 + 3}_ci"] = ms([share(o, sl) for o in os_])
            if beta > 0:
                r["capacity_share_pct"] = cap_of(os_)
            if "tv_mid" in os_[0]:
                r["tv_mid_pct"] = ms([100 * np.nanmean(o["tv_mid"]) for o in os_])[0]
                r["tv_exit_pct"] = ms([100 * np.nanmean(o["tv_exit"]) for o in os_])[0]
            rows.append(r)
            if beta > 0:
                continue
            ex = np.array([smooth(o["excess"], k) for o in os_]) * 100
            m, h = mean_ci(ex)
            t = (np.arange(len(m)) + 1) * k * 10 / 3600
            ax.plot(t, m, color=COL[sc], lw=lw(sc), ls=LS.get(sc, "-"), label=LAB[sc], zorder=zo(sc))
            ax.fill_between(t, m - h, m + h, color=COL[sc], alpha=0.10, lw=0)
    ax.set_yscale("log")
    logfmt(ax.yaxis)
    ax.set_xlabel("time (h), 30 % of relays change capacity hourly")
    ax.set_ylabel("excess cost (%)")
    legend_right(ax, 1.12)
    savef(fig, "fig_long_runs", pd.DataFrame(rows))


# ============================================================================================== ABL ablation of (a) + η
ABL = [("a", "Ours, per-guard", {}),
       ("iw", "− control variate", {"estimator": "iw"}),
       ("full", "− geo-corrected loss", {"probe_loss": "full_delay"}),
       ("oldscale", "− loss scale", {"X_max": 10.0, "eta": 0.3, "w": 30}),
       ("nobudget", "− budget", {"budget": False}),
       ("noband", "− band (free lists)", {"band": False}),
       ("uniprobe", "− weighted probing", {"probe_alloc": "uniform"})]
ETAS = [1.0, 3.0, 10.0, 20.0, 40.0]


def abl_cfgs():
    out = []
    for cond, ov in (("static", S067), ("drop", {**STEPC, **S067})):
        for k, _, o in ABL:
            for sd in SEEDS:
                out.append((("ABL", cond, k), build(SC, E.base(R4H if cond == "static" else R2H, latency=False), ov, {"ours": o},
                                                   seed=sd, scheme="ours_a")))
    for e in ETAS:
        for sd in SEEDS:
            out.append((("ETA", e), build(SC, E.base(latency=False), STEPC, S067, {"ours": {"eta": e, "stability_log": True}},
                                          seed=sd, scheme="ours_a")))
    return out


def abl_plot(res):
    rows = []
    for k, nm, _ in ABL:
        r = dict(arm=nm, key=k)
        st, dr = res.get(("ABL", "static", k), []), res.get(("ABL", "drop", k), [])
        if st:
            r["excess_pct"], r["excess_ci"] = ms([100 * h34(o["excess"]) for o in st])
            r["excess_2h_pct"] = ms([100 * hour2(o["excess"]) for o in st])[0]
        if dr:
            r["drop_30_60_pct"], r["drop_30_60_ci"] = ms([100 * np.nanmean(o["excess"][STEP + 180:STEP + 360]) for o in dr])
        rows.append(r)
    df = pd.DataFrame(rows)
    plt, fig, ax = fig1()
    fig.axes[0].set_position([0.33, 0.27, 0.64, 0.61])
    y = np.arange(len(df))
    cols = ["#0047AB"] + ["#9aa9c7"] * (len(df) - 1)
    CAP = 40.0
    for dy, col_, ci_, kw in ((-0.19, "excess_pct", "excess_ci", dict(label="static, σ = 0.67")),
                              (0.19, "drop_30_60_pct", "drop_30_60_ci", dict(alpha=0.45, label="30–60 min after a drop"))):
        v = df[col_].values
        over = v > CAP
        ax.barh(y + dy, np.minimum(v, CAP), xerr=np.where(over, 0.0, df[ci_].values), height=0.36, color=cols,
                error_kw=dict(lw=0.6, capsize=1.0), **kw)
        for yi, vi in zip((y + dy)[over], v[over]):   # static label left of the drop label, so a row with both is legible
            ax.text(CAP * (0.98 if dy > 0 else 0.70), yi, f"{vi:,.0f} % →", ha="right", va="center", fontsize=5.5,
                    color="#111111")
    ax.set_xlim(0, CAP)
    ax.set_yticks(y, df.arm)
    ax.invert_yaxis()
    ax.grid(axis="y", visible=False)
    ax.set_xlabel("excess cost (%)")
    ax.legend(loc="lower center", bbox_to_anchor=(0.3, 1.0), ncol=2)
    savef(fig, "fig_ablation", df)
    er = []
    for e in ETAS:
        os_ = res.get(("ETA", e), [])
        if not os_:
            continue
        r = dict(eta=e)
        r["drop_30_60_pct"], r["drop_30_60_ci"] = ms([100 * np.nanmean(o["excess"][STEP + 180:STEP + 360]) for o in os_])
        r["phi_up_pct"], r["phi_up_ci"] = ms([100 * np.nanmean(o["dPhi"][1:] > 0) for o in os_])
        er.append(r)
    save(None, "tab_eta", pd.DataFrame(er))


# ============================================================================================== main
EXPS = {"EFF": (eff_cfgs, eff_plot), "DYN": (dyn_cfgs, dyn_plot), "GAME": (game_cfgs, game_plot),
        "CAP": (cap_cfgs, cap_plot), "TH1": (th1_cfgs, th1_plot), "LONG": (long_cfgs, long_plot),
        "ABL": (abl_cfgs, abl_plot)}
COST = {"predictor": 6, "car": 4, "thesis": 3}


# measured wall seconds per 2-h run at 654 relays with 11 concurrent workers (results/cache_eval, wall_s medians)
SEC2H = {"predictor": 112, "car": 63, "thesis": 15, "ours_a": 22, "ours_b": 22, "ours_c1": 22}


def estimate(keys, jobs=11):
    tot = 0.0
    for k in keys:
        cs = [c for _, c in EXPS[k][0]()]
        todo = [c for c in cs if not os.path.exists(os.path.join(common.CACHE, common._key(c) + ".pkl"))]
        sec = sum(c["time"]["rounds"] / R2H * SEC2H.get(c["scheme"], 6) for c in todo)
        print(f"  {k:5s} {len(todo):4d} runs  ≈ {sec / jobs / 60:5.0f} min")
        tot += sec
    print(f"  total ≈ {tot / jobs / 3600:.1f} h on {jobs} workers (plus reduction and plotting)")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--jobs", type=int, default=11)
    ap.add_argument("--only", nargs="*", default=list(EXPS))
    ap.add_argument("--estimate", action="store_true")
    ap.add_argument("--sec", type=float, default=55.0)
    a = ap.parse_args()
    if a.estimate:
        estimate(a.only, a.jobs)
        return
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
