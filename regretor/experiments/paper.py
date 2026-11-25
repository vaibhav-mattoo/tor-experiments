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


# =============================================================================================== Phase A
def eta0():
    """Step size used in the experiments: best stable η on tuning seeds (see tuned_eta.json)."""
    return tuned_eta()["small"]["eta_unconstrained_best"]


def eta_bound():
    return tuned_eta()["small"]["tuned_eta"]


SIGMAS = [("real consensus", {}), ("σ=0", {"directory": {"mismatch_sigma": 0.0}}),
          ("σ=0.25", {"directory": {"mismatch_sigma": 0.25}}), ("σ=0.5", {"directory": {"mismatch_sigma": 0.5}}),
          ("σ=0.67", {"directory": {"mismatch_sigma": 0.67}}), ("σ=1.0", {"directory": {"mismatch_sigma": 1.0}})]
A1_SCH = ["vanilla", "lag_oracle", "oracle", V2, PAPER, "paper_bound", "paper_qonly"]
SWITCH = {"capacity": {"process": "switch", "H_change": 360, "switch_phase": 97}}


def sch_cfg(sc, eta):
    """(scheme name, overrides) for scheme keys used in the figures."""
    if sc == "paper_bound":
        return PAPER, pp(eta=eta_bound())
    if sc == "paper_qonly":
        return PAPER, pp(eta=eta, probe_loss="queueing_only")
    if sc == PAPER:
        return PAPER, pp(eta=eta)
    return sc, {}


def a1_cfgs(scale, seeds, rounds=R2H, schemes=A1_SCH, tag="A1"):
    out = []
    eta = eta0() if scale == "small" else tuned_eta()["scaled"]["eta_unconstrained_best"]
    for ci, (_, ov) in enumerate(SIGMAS):
        for sc in schemes:
            name, o2 = sch_cfg(sc, eta)
            for s in seeds:
                out.append(((tag, ci, sc), build(scale, base(rounds, latency=True), ov, o2, seed=s, scheme=name)))
    return out


def a1_plot(res, tag="A1", schemes=A1_SCH, name="pA1_excess_vs_sigma"):
    plt = plt_paper()
    fig, ax = plt.subplots(figsize=(3.3, 2.5))
    rows = []
    x = np.arange(len(SIGMAS))
    col = dict(COL, paper_bound="#9dc3f0", paper_qonly=ABL2)
    lab = dict(LAB, paper_bound="Paper scheme, η ≤ η_max", paper_qonly="Paper, queueing-only loss (diag.)")
    for j, sc in enumerate(schemes):
        vals = []
        for ci in range(len(SIGMAS)):
            outs = res[(tag, ci, sc)]
            e = ms([100 * tail(o["excess"]) for o in outs])
            p50 = ms([hist_quantile(o["lat_hist"], 0.5) for o in outs])
            p90 = ms([hist_quantile(o["lat_hist"], 0.9) for o in outs])
            p99 = ms([hist_quantile(o["lat_hist"], 0.99) for o in outs])
            spr = ms([tail(o["spread"]) for o in outs])
            vals.append(e)
            rows.append(dict(condition=SIGMAS[ci][0], scheme=sc, excess_pct=e[0], excess_ci95=e[1], p50_s=p50[0],
                             p50_ci95=p50[1], p90_s=p90[0], p90_ci95=p90[1], p99_s=p99[0], p99_ci95=p99[1],
                             spread=spr[0], spread_ci95=spr[1], n_seeds=len(outs)))
        off = (j - (len(schemes) - 1) / 2) * 0.07
        ax.errorbar(x + off, [v[0] for v in vals], yerr=[v[1] for v in vals], color=col[sc], marker="o", ms=2.5,
                    capsize=1.2, lw=1, ls="--" if sc == "oracle" else "-", label=lab[sc])
    ax.set_yscale("log")
    ax.set_xticks(x, [s[0] for s in SIGMAS], rotation=20, fontsize=6.5)
    ax.set_ylabel("excess cost F/F*−1 (%)")
    ax.legend(fontsize=5.5, ncol=2)
    save(fig, name, pd.DataFrame(rows))
    STATUS[tag] = rows
    return rows


# ---- A2 recovery and stability
def a2_arms(eta, eb):
    arms = [(f"paper η={m:g}×η*", PAPER, pp(eta=m * eta, stability_log=True)) for m in (0.25, 1, 4, 16)]
    arms += [("paper η=η_bound", PAPER, pp(eta=eb, stability_log=True)),
             ("paper, hourly ref", PAPER, pp(eta=eta, ref_period=360, stability_log=True)),
             ("paper, queueing-only loss", PAPER, pp(eta=eta, probe_loss="queueing_only", stability_log=True)),
             ("v2", V2, {}), ("vanilla", "vanilla", {}), ("oracle", "oracle", {})]
    return arms


def a2_cfgs(scale, seeds, eta, eb, tag="A2", arms=None):
    out = []
    for name, sc, ov in (arms or a2_arms(eta, eb)):
        for s in seeds:
            out.append(((tag, name), build(scale, base(), STEPC, ov, seed=s, scheme=sc)))
    return out


def time_to(ex, thr=0.05, k=30):
    """Minutes after the step until the 5-min mean excess is first ≤ thr (NaN if never)."""
    s = smooth(ex[STEP:], k)
    i = np.flatnonzero(s <= thr)
    return float((i[0] + 1) * k * 10 / 60) if len(i) else float("nan")


def top_share_cv(o, last=12, top=20):
    S = o["scheme_stats"]["sel_mid"][-last:]
    sh = S / S.sum(1, keepdims=True)
    idx = np.argsort(sh.mean(0))[-top:]
    return float(np.mean(sh[:, idx].std(0) / np.maximum(sh[:, idx].mean(0), 1e-12)))


def a2_plot(res, eta, eb, tag="A2", name="pA2", arms=None, scale_lab="300 relays"):
    plt = plt_paper()
    arms = arms or a2_arms(eta, eb)
    fig, ax = plt.subplots(figsize=(3.3, 2.5))
    cmap = plt.get_cmap("Blues")
    rows = []
    ests = {"middle (θ₁=0.25)": math.log(5) / 0.25 * 5, "exit (θ₂=0.5)": math.log(5) / 0.5 * 5}
    for i, (nm, sc, ov) in enumerate(arms):
        outs = res[(tag, nm)]
        m, _ = agg(np.array([smooth(o["excess"], 6) for o in outs]))
        t = ((np.arange(len(m)) + 0.5) * 6 - STEP) * 10 / 60
        if sc == PAPER:
            c = {"paper, hourly ref": ABL2, "paper η=η_bound": "#9dc3f0", "paper, queueing-only loss": "#1baf7a"}.get(nm, cmap(0.45 + 0.15 * i))
        else:
            c = COL["vanilla" if sc == "vanilla" else ("oracle" if sc == "oracle" else V2)]
        ax.plot(t, np.maximum(100 * m, 0.1), color=c, lw=1, ls="--" if sc in ("oracle", "vanilla") else "-", label=nm)
        r = dict(arm=nm, eta=ov.get("regretor_paper", {}).get("eta", np.nan))
        seg = lambda a, b: ms([100 * tail(o["excess"][STEP + a:STEP + b], 1.0) for o in outs])
        for k, (a, b) in dict(pre=(-120, 0), min0_20=(6, 120), min30_60=(180, 360), last_hour=(R2H - STEP - 360, R2H - STEP)).items():
            r[k], r[k + "_ci95"] = seg(a, b)
        tt = [time_to(o["excess"]) for o in outs]
        tr = [time_to(o["excess"], thr=tail(o["excess"][STEP - 120:STEP], 1.0) + 0.05) for o in outs]
        r["t_within_pre_plus5pp_min"] = float(np.nanmean(tr)) if np.isfinite(tr).any() else np.nan
        r["t_within_pre_plus5pp_n_reached"] = int(np.isfinite(tr).sum())
        r["t_within5pct_min"] = float(np.nanmean(tt)) if np.isfinite(tt).any() else np.nan
        r["t_within5pct_n_reached"] = int(np.isfinite(tt).sum())
        if sc == PAPER:
            r["frac_windows_Phi_up"], r["frac_Phi_up_ci95"] = ms([np.mean(wl(o, "dPhi")[1:] > 0) for o in outs])
            r["top20_share_cv_final_hour"], r["top20_cv_ci95"] = ms([top_share_cv(o) for o in outs])
            r["eta_max_strict_median"] = float(np.nanmedian([np.nanmedian(np.minimum(wl(o, "eta_max_mid"), wl(o, "eta_max_exit"))) for o in outs]))
        r["n_seeds"] = len(outs)
        rows.append(r)
    for k, v in ests.items():
        rows.append(dict(arm=f"paper estimate ln5/θ updates, {k}", t_within5pct_min=v))
    ax.axvline(0, color=REF, ls=":", lw=0.8)
    ax.axhline(5, color=REF, ls=":", lw=0.6)
    ax.set_yscale("log"); ax.set_xlabel("minutes since step"); ax.set_ylabel("excess (%), 1-min mean")
    ax.legend(fontsize=5, ncol=2)
    df = pd.DataFrame(rows)
    save(fig, f"{name}_recovery", df)
    # stability vs η
    fig, (a, b) = plt.subplots(2, 1, figsize=(3.3, 3.6), sharex=True)
    d = df[df.arm.str.startswith("paper η")].sort_values("eta")
    a.errorbar(d.eta, d.frac_windows_Phi_up, yerr=d.frac_Phi_up_ci95, marker="o", ms=3, color=COL[PAPER], capsize=1.5)
    b.errorbar(d.eta, d.top20_share_cv_final_hour, yerr=d.top20_cv_ci95, marker="o", ms=3, color=COL[PAPER], capsize=1.5)
    em = float(np.nanmedian(d.eta_max_strict_median))
    for axx in (a, b):
        axx.axvline(em, color=ABL, ls=":", lw=1)
        axx.set_xscale("log")
    a.text(em, 0.9 * max(a.get_ylim()[1], 0.1), " η_max", color=ABL, fontsize=6)
    a.set_ylabel("windows with Φ rising"); b.set_ylabel("CV of top-20 shares\n(final hour)")
    b.set_xlabel("step size η")
    save(fig, f"{name}_stability_vs_eta", df)
    STATUS[tag] = rows
    return rows


# ---- A3 route capture and budgets
A3_BETAS = [0.1, 0.2, 0.3]


def a3_arms(eta):
    return [("band+budget", PAPER, pp(eta=eta)), ("band, no budget", PAPER, pp(eta=eta, budget=False)),
            ("enforcement off", PAPER, pp(eta=eta, witnesses_captured_frac=1.0)), ("v2", V2, {})]


def a3_cfgs(scale, seeds, eta, rounds=R2H, tag="A3", betas=A3_BETAS, extra=None):
    out = []
    for b in betas:
        for nm, sc, ov in a3_arms(eta):
            for s in seeds:
                out.append(((tag, b, nm), build(scale, base(rounds), {"adversary": {"kind": "passive", "frac": 0.1, "beta_ch": b}},
                                                extra or {}, ov, seed=s, scheme=sc)))
    for nm, sc, ov in a3_arms(eta)[:2] + a3_arms(eta)[3:]:
        for s in seeds:
            out.append(((tag, 0.0, nm), build(scale, base(rounds), {"adversary": {"kind": "passive", "frac": 0.1, "beta_ch": 0.0}},
                                              extra or {}, ov, seed=s, scheme=sc)))
    return out


def per_window(x, w=30):
    x = np.asarray(x, float)
    n = len(x) // w
    return x[: n * w].reshape(n, w).sum(1)


def cum_vs_bound(att, hon, pos="mid", gamma=0.05, Gamma=3.0):
    """Cumulative excess load on A at a position (circuits) and the right-hand side of Theorem 6.4."""
    key = "att_mid" if pos == "mid" else "att_exit"
    ya = per_window(att[key] * att["N"])
    yh = per_window(hon[key] * hon["N"])
    lhs = np.cumsum(ya - yh)
    w = att["scheme_stats"].get("wlog")
    if not w:
        return lhs, None
    KD = np.array([r.get(f"KD_{pos}", np.nan) for r in w])
    refA = np.array([r[f"refA_{pos}"] for r in w])   # π̄ after each window's update
    refA_prev = np.vstack([refA[:1], refA[:-1]])    # reference in force during the window
    term1 = np.cumsum(KD * refA_prev.sum(1))
    rhat = np.maximum.accumulate(refA_prev, axis=0).sum(1)
    I = np.arange(1, len(w) + 1)
    rhs = term1 + KD.mean() * rhat * (Gamma + gamma * I)
    n = min(len(lhs), len(rhs))
    return lhs[:n], rhs[:n]


def a3_plot(res, eta, tag="A3", name="pA3", betas=A3_BETAS, scale_lab=""):
    plt = plt_paper()
    arms = a3_arms(eta)
    cols = {"band+budget": COL[PAPER], "band, no budget": ABL2, "enforcement off": ABL, "v2": COL[V2]}
    fig, (a, b) = plt.subplots(1, 2, figsize=(7, 2.5))
    rows = []
    bmid = 0.2 if 0.2 in betas else betas[0]
    for nm, sc, _ in arms:
        outs = res[(tag, bmid, nm)]
        sh = np.array([smooth((o["att_mid"] + o["att_exit"]) / 2, 30) for o in outs])
        m, h = agg(100 * sh)
        t = (np.arange(len(m)) + 0.5) * 30 * 10 / 60
        a.plot(t, m, color=cols[nm], label=nm)
        vals = []
        for bb in betas:
            outs = res[(tag, bb, nm)]
            hon = {o["cfg"]["seed"]: o for o in res[(tag, 0.0, "band+budget" if nm == "enforcement off" else nm)]}
            s = ms([100 * tail((o["att_mid"] + o["att_exit"]) / 2) for o in outs])
            smid = ms([100 * tail(o["att_mid"]) for o in outs])
            sex = ms([100 * tail(o["att_exit"]) for o in outs])
            xe = ms([100 * (tail(o["excess"]) - tail(hon[o["cfg"]["seed"]]["excess"])) for o in outs])
            vals.append(s)
            rows.append(dict(beta_ch=bb, arm=nm, share_pct=s[0], share_ci95=s[1], share_mid_pct=smid[0], share_mid_ci95=smid[1],
                             share_exit_pct=sex[0], share_exit_ci95=sex[1], extra_excess_pp=xe[0], extra_excess_ci95=xe[1],
                             n_seeds=len(outs)))
        b.errorbar(np.array(betas) * 100, [v[0] for v in vals], yerr=[v[1] for v in vals], color=cols[nm], marker="o", ms=3,
                   capsize=1.5, label=nm)
    capsh = 100 * float(np.mean([o["c0"][o["A"]].sum() / o["c0"].sum() for o in res[(tag, bmid, "v2")]]))
    for axx in (a, b):
        axx.axhline(capsh, color=REF, ls=":", lw=0.8)
    a.set_xlabel("time (min)"); a.set_ylabel("colluders' share of selections (%)")
    a.set_title(f"(a) {int(bmid * 100)} % Byzantine choosers", fontsize=7.5)
    b.set_xlabel("Byzantine choosers (% of chooser weight)"); b.set_ylabel("steady share (%)")
    b.set_title("(b) steady state (dotted: capacity share)", fontsize=7.5)
    a.legend(fontsize=5.5)
    df = pd.DataFrame(rows)
    df["colluder_capacity_share_pct"] = capsh
    save(fig, f"{name}_capture", df)
    # cumulative vs bound
    fig, axs = plt.subplots(1, 2, figsize=(7, 2.4))
    crow = []
    for ax, pos in zip(axs, ("mid", "exit")):
        for nm in ("band+budget", "band, no budget"):
            outs = res[(tag, bmid, nm)]
            hon = {o["cfg"]["seed"]: o for o in res[(tag, 0.0, nm)]}
            L, Rr = [], []
            for o in outs:
                l, r = cum_vs_bound(o, hon[o["cfg"]["seed"]], pos)
                L.append(l); Rr.append(r)
            n = min(len(x) for x in L)
            Lm = np.mean([x[:n] for x in L], 0); Rm = np.mean([x[:n] for x in Rr], 0)
            t = np.arange(1, n + 1) * 5
            ax.plot(t, Lm, color=cols[nm], label=f"{nm}: measured")
            if nm == "band+budget":
                ax.plot(t, Rm, color=cols[nm], ls="--", label="Theorem 6.4 bound")
            for x_l, x_r, o in zip(L, Rr, outs):
                crow.append(dict(position=pos, arm=nm, seed=o["cfg"]["seed"], final_cum_excess=float(x_l[-1]),
                                 final_bound=float(x_r[-1]), max_ratio=float(np.max(x_l / np.maximum(x_r, 1e-9))),
                                 violated=bool(np.any(x_l > x_r))))
        ax.set_xlabel("time (min)"); ax.set_ylabel("cumulative excess load on A (circuits)")
        ax.set_title(f"{'middle' if pos == 'mid' else 'exit'} position, β={int(bmid * 100)} %", fontsize=7.5)
        ax.legend(fontsize=5.5)
    save(fig, f"{name}_cumulative_vs_bound", pd.DataFrame(crow))
    STATUS[tag] = rows
    STATUS[tag + "_cumulative"] = crow
    return rows


# ---- A4 gaming the loss
BAIT = {"kind": "bait_switch", "frac": 0.05, "D1": 720, "D2": 360, "low_mult": 0.05, "phase": 97}
A4_ATT = [("internal buffering", {"kind": "internal_buffer", "frac": 0.05}, R2H),
          ("drop φ=0.01", {"kind": "drop_fraction", "frac": 0.05, "phi": 0.01}, R2H),
          ("drop φ=0.05", {"kind": "drop_fraction", "frac": 0.05, "phi": 0.05}, R2H),
          ("drop φ=0.2", {"kind": "drop_fraction", "frac": 0.05, "phi": 0.2}, R2H),
          ("selective DoS", {"kind": "selective_dos", "frac": 0.05}, R2H),
          ("bait-and-switch", BAIT, 1260)]


def a4_arms(eta):
    return [("paper (probes)", PAPER, pp(eta=eta)), ("v2, self-report", V2, {"regretor_v2": {"audit_rate": 0.0}}),
            ("v2, audits a=0.2", V2, {"regretor_v2": {"audit_rate": 0.2}}), ("vanilla", "vanilla", {})]


def a4_cfgs(scale, seeds, eta, tag="A4"):
    out = []
    for an, adv, R in A4_ATT:
        for nm, sc, ov in a4_arms(eta):
            for s in seeds:
                out.append(((tag, an, nm), build(scale, base(R), {"adversary": adv}, ov, seed=s, scheme=sc)))
    return out


def a4_plot(res, eta, tag="A4", name="pA4_gaming"):
    plt = plt_paper()
    arms = a4_arms(eta)
    cols = {"paper (probes)": COL[PAPER], "v2, self-report": ABL, "v2, audits a=0.2": COL[V2], "vanilla": COL["vanilla"]}
    fig, axs = plt.subplots(2, 3, figsize=(7, 4.0))
    rows = []
    for ax, (an, adv, R) in zip(axs.ravel(), A4_ATT):
        for nm, sc, _ in arms:
            outs = res[(tag, an, nm)]
            sh = np.array([smooth((o["att_mid"] + o["att_exit"]) / 2, 30) for o in outs])
            m, _ = agg(100 * sh)
            t = (np.arange(len(m)) + 0.5) * 30 * 10 / 60
            ax.plot(t, np.maximum(m, 0.05), color=cols[nm], ls="--" if nm == "vanilla" else "-", label=nm)
            fr = slice(R // 2, R)
            s = ms([100 * np.nanmean(((o["att_mid"] + o["att_exit"]) / 2)[fr]) for o in outs])
            smid = ms([100 * np.nanmean(o["att_mid"][fr]) for o in outs])
            sex = ms([100 * np.nanmean(o["att_exit"][fr]) for o in outs])
            e = ms([100 * tail(o["excess"]) for o in outs])
            fl = ms([100 * np.mean(o["failed"][R // 2:]) for o in outs]) if "failed" in outs[0] else (np.nan, np.nan)
            r = dict(attack=an, arm=nm, share_pct=s[0], share_ci95=s[1], share_mid_pct=smid[0], share_exit_pct=sex[0],
                     excess_pct=e[0], excess_ci95=e[1], failed_circuits_pct=fl[0], failed_ci95=fl[1], n_seeds=len(outs))
            if adv["kind"] == "bait_switch":
                st = slice(720 + 97 + 60, 720 + 97 + 360)
                r["share_during_stall_pct"], r["share_stall_ci95"] = ms([100 * np.nanmean(((o["att_mid"] + o["att_exit"]) / 2)[st]) for o in outs])
            rows.append(r)
        capsh = 100 * float(np.mean([o["c0"][o["A"]].sum() / o["c0"].sum() for o in res[(tag, an, "vanilla")]]))
        ax.axhline(capsh, color=REF, ls=":", lw=0.8)
        ax.set_yscale("log"); ax.set_title(an, fontsize=7.5)
        ax.set_xlabel("time (min)")
    axs[0, 0].set_ylabel("attacker share of selections (%)"); axs[1, 0].set_ylabel("attacker share (%)")
    axs[0, 0].legend(fontsize=5.5)
    df = pd.DataFrame(rows)
    save(fig, name, df)
    STATUS[tag] = rows
    return rows


# ---- A5 ablation
def a5_arms(eta):
    return [("full", PAPER, pp(eta=eta)), ("1: user-traffic IW feedback", PAPER, pp(eta=eta, feedback="real_only_iw")),
            ("1b: thesis B2", "thesis", {}), ("2: no band, uniform prior", PAPER, pp(eta=eta, band=False, prior="uniform")),
            ("3: uniform probing", PAPER, pp(eta=eta, probe_alloc="uniform")), ("4: η×16", PAPER, pp(eta=16 * eta)),
            ("5: no budget", PAPER, pp(eta=eta, budget=False)),
            ("diag: queueing-only loss", PAPER, pp(eta=eta, probe_loss="queueing_only")), ("vanilla", "vanilla", {})]


A5_CONDS = [("σ=0.67 steady", {"directory": {"mismatch_sigma": 0.67}}), ("hourly switches", SWITCH)]


def a5_cfgs(scale, seeds, eta, tag="A5"):
    out = []
    for ci, (_, cov) in enumerate(A5_CONDS):
        for nm, sc, ov in a5_arms(eta):
            for s in seeds:
                out.append(((tag, ci, nm), build(scale, base(), cov, ov, seed=s, scheme=sc)))
    return out


def a5_plot(res, eta, tag="A5", name="pA5_ablation"):
    plt = plt_paper()
    arms = a5_arms(eta)
    fig, ax = plt.subplots(figsize=(7, 2.5))
    rows = []
    wd = 0.38
    cl = [COL[PAPER], ABL, COL["thesis"], ABL2, "#7a1f1f", "#d1a62f", "#1baf7a", "#555555", COL["vanilla"]]
    for ci, (cn, _) in enumerate(A5_CONDS):
        vals = []
        for nm, sc, _ in arms:
            outs = res[(tag, ci, nm)]
            e = ms([100 * tail(o["excess"]) for o in outs])
            vals.append(e)
            rows.append(dict(condition=cn, arm=nm, excess_pct=e[0], ci95=e[1], n_seeds=len(outs)))
        x = np.arange(len(arms)) + (ci - 0.5) * wd
        ax.bar(x, [v[0] for v in vals], wd, yerr=[v[1] for v in vals], color=cl, capsize=1.5,
               hatch=None if ci == 0 else "///", edgecolor="white", label=cn)
    ax.set_xticks(range(len(arms)), [a[0] for a in arms], fontsize=6.5, rotation=15)
    ax.set_yscale("log"); ax.set_ylabel("excess (%)")
    ax.legend(fontsize=6, title="solid / hatched", title_fontsize=6)
    ax.grid(axis="x", visible=False)
    save(fig, name, pd.DataFrame(rows))
    STATUS[tag] = rows
    return rows


# ---- A6 theory checks (+ A7 RTT samples)
def a6_cfgs(scale, seeds, eta, tag="A6"):
    return [((tag,), build(scale, base(1440), SWITCH, pp(eta=eta, theory_log=True, rtt_log=True, accuracy_log=True),
                           seed=s, scheme=PAPER)) for s in seeds]


def _rr_for(cfg):
    from ..env import Env
    from ..geo import prop_latency_s
    env = Env(cfg)
    lc = cfg["latency"]
    f = lambda a1, o1, a2, o2: prop_latency_s(a1[:, None], o1[:, None], a2[None, :], o2[None, :], lc["inflation"], lc["per_hop_ms"])
    return env, f(env.lat, env.lon, env.lat, env.lon)


def identity_check(o):
    """Theorem 5.1 on logged states: C(σ) − J(p) vs Σ_g k_g⟨σ_g − p_g, Q_g⟩ + Σ_m κ^p_m⟨σ_m − p_m, Q_m⟩."""
    env, rr = _rr_for(o["cfg"])
    ss = o["scheme_stats"]
    gidx = np.flatnonzero(env.guard)
    ex = ss["su_exit"]
    out = []
    rng = np.random.default_rng(0)
    for sn in ss["snap"]:
        sg, sm, qd = sn["sig_mid"], sn["sig_ex"], sn["qd"]
        k = sn["gl"][gidx]
        a_me = 2 * rr[:, ex]
        Qm = a_me + qd[ex][None, :]                       # (n, E) cost-to-go of a middle choosing an exit
        Qg_of = lambda s_m: 2 * rr[np.ix_(gidx, np.arange(env.n))] + qd[None, :] + (s_m * Qm).sum(1)[None, :]
        Qg = Qg_of(sm)
        C = float(k @ (sg * Qg).sum(1))
        for kind in ("reference", "random"):
            if kind == "reference":
                pg = np.tile(sn["ref_mid"], (len(gidx), 1)); pm = np.tile(sn["ref_ex"], (env.n, 1))
            else:
                pg = rng.dirichlet(np.ones(env.n), len(gidx)); pm = rng.dirichlet(np.ones(len(ex)), env.n)
            J = float(k @ (pg * Qg_of(pm)).sum(1))
            kap = k @ pg
            rhs = float(k @ ((sg - pg) * Qg).sum(1) + kap @ ((sm - pm) * Qm).sum(1))
            out.append(dict(seed=o["cfg"]["seed"], t=sn["t"], comparison=kind, lhs=C - J, rhs=rhs,
                            abs_err=abs(C - J - rhs), rel_err=abs(C - J - rhs) / max(abs(C - J), 1e-300)))
    return out


def interval_regret_rows(o, taus=(3, 6, 12, 36)):
    ss = o["scheme_stats"]
    pc = dict(PAPER_DEFAULTS, **o["cfg"].get("regretor_paper", {}))
    eta = pc["eta"]
    rows = []
    for pname, theta in (("mid", pc["theta_guard"]), ("exit", pc["theta_middle"])):
        tr = ss["track"][pname]
        T = len(tr)
        if not T:
            continue
        nrow = tr[0]["sigma"].shape[0]
        m = tr[0]["sigma"].shape[1]
        ref = ss[f"ref_{pname}"]
        q = np.minimum(1.0, np.maximum(pc["probe_budget"] * ref, pc["q_min"]))
        ns = int((q < 1).sum())
        V = 1 + math.exp(theta) * ns / pc["probe_budget"]
        for tau in taus:
            if tau > T:
                continue
            regs = []
            for i in range(nrow):
                sig = np.array([w["sigma"][i] for w in tr]); L = np.array([w["loss"][i] for w in tr])
                lo = np.array([w["lo"][i] for w in tr]); hi = np.array([w["hi"][i] for w in tr])
                for s0 in range(0, T - tau + 1, max(1, tau // 2)):
                    sl = slice(s0, s0 + tau)
                    l_lo = lo[sl].max(0); l_hi = hi[sl].min(0)
                    if l_lo.sum() > 1 or l_hi.sum() < 1 or np.any(l_hi < l_lo):
                        continue
                    cum = L[sl].sum(0)
                    p = l_lo.copy(); rem = 1 - p.sum()
                    for j in np.argsort(cum):
                        add = min(rem, l_hi[j] - p[j]); p[j] += add; rem -= add
                        if rem <= 1e-15:
                            break
                    regs.append(pc["X_max"] * float(((sig[sl] - p[None, :]) * L[sl]).sum()))
            bound = pc["X_max"] * (2 * theta / eta + eta * V * tau / 2)
            rows.append(dict(seed=o["cfg"]["seed"], pool=pname, tau_windows=tau, n_intervals=len(regs),
                             n_intervals_tried=nrow * len(range(0, T - tau + 1, max(1, tau // 2))),
                             regret_mean_s=float(np.mean(regs)) if regs else np.nan,
                             regret_max_s=float(np.max(regs)) if regs else np.nan, bound_s=bound, V=V, eta=eta, theta=theta))
    return rows


def a6_analyse(res, tag="A6"):
    outs = res[(tag,)]
    idr, irr, kl = [], [], []
    for o in outs:
        idr += identity_check(o)
        irr += interval_regret_rows(o)
        K = np.concatenate([r["kl_guard"] for r in o["scheme_stats"]["wlog"]])
        kl.append(K)
    K = np.concatenate(kl)
    rows = []
    d = pd.DataFrame(idr)
    rows.append(dict(check="Theorem 5.1 identity", stat="max relative error", value=float(d.rel_err.max()),
                     detail=f"{len(d)} window snapshots x 2 comparison routings"))
    rows.append(dict(check="Theorem 5.1 identity", stat="max absolute error (s)", value=float(d.abs_err.max()), detail=""))
    di = pd.DataFrame(irr)
    for (pool, tau), g in di.groupby(["pool", "tau_windows"]):
        rows.append(dict(check=f"Lemma 5.3 interval regret ({pool}, τ={tau})", stat="max empirical regret (s)",
                         value=float(g.regret_max_s.max()),
                         detail=f"mean {g.regret_mean_s.mean():.4g} s; bound {g.bound_s.iloc[0]:.4g} s; V={g.V.iloc[0]:.3g}; "
                                f"intervals with a feasible fixed comparator {int(g.n_intervals.sum())}/{int(g.n_intervals_tried.sum())}"))
    th = 0.25
    rows.append(dict(check="guard discovery KL per circuit", stat="mean (nats)", value=float(K.mean()),
                     detail=f"worst case θ₁tanh(θ₁/2) = {th * math.tanh(th / 2):.4f}"))
    for qq in (0.5, 0.9, 0.99, 1.0):
        rows.append(dict(check="guard discovery KL per circuit", stat=f"quantile {qq}", value=float(np.quantile(K, qq)), detail=""))
    df = pd.DataFrame(rows)
    save(None, "pA6_theory_checks", df)
    pd.DataFrame(irr).to_csv(os.path.join(DATAD, "pA6_interval_regret_detail.csv"), index=False)
    pd.DataFrame(idr).to_csv(os.path.join(DATAD, "pA6_identity_detail.csv"), index=False)
    STATUS[tag] = rows
    return rows


# ---- A7 client overhead (analytic)
def a7_overhead(res=None, tag="A6"):
    from .. import data as D
    net = D.load_network()
    df = net.df
    n_mid = int(len(df))
    n_exit = int(df.exit.sum())
    leaf = 20 + 8 + 4 + 2
    path = lambda n: math.ceil(math.log2(n)) * 32
    cert = 96 + math.ceil(32 / 8)
    mid_b = leaf + path(n_mid)
    ex_b = 3 * (leaf + path(n_exit))
    total = mid_b + ex_b + 2 * cert
    cells = math.ceil(total / 509)
    rows = [dict(item="middle pool size (real 2026-10-02 consensus, running relays)", value=n_mid),
            dict(item="exit pool size (Exit flag, not BadExit)", value=n_exit),
            dict(item="leaf bytes", value=leaf), dict(item="path bytes, middle pool", value=path(n_mid)),
            dict(item="path bytes, exit pool", value=path(n_exit)), dict(item="certificate bytes", value=cert),
            dict(item="middle hop bytes (1 point)", value=mid_b), dict(item="exit hop bytes (k=3 points)", value=ex_b),
            dict(item="total bytes per circuit incl. 2 certificates", value=total),
            dict(item="cells per circuit (509-byte payload)", value=cells),
            dict(item="fraction of the ~10 cells a circuit already exchanges", value=cells / 10),
            dict(item="total bytes without guard certificate (cached per window)", value=total - cert)]
    if res is not None and (tag,) in res:
        rtt = np.concatenate([o["scheme_stats"]["rtt"] for o in res[(tag,)]])
        for qq in (0.1, 0.5, 0.9, 0.99):
            rows.append(dict(item=f"circuit RTT quantile {qq} (s), hop-echo cost on on-demand circuits", value=float(np.quantile(rtt, qq))))
        rows.append(dict(item="circuit RTT mean (s)", value=float(rtt.mean())))
    df = pd.DataFrame(rows)
    save(None, "pA7_overhead", df)
    STATUS["A7"] = rows
    return rows


# ---- A8 committees and stalls
A8_NC = [25, 50, 100, 200, "all"]
A8_STALL = [0, 15, 30, 60]


def a8_cfgs(scale, seeds, eta, tag="A8"):
    out = []
    for nc in A8_NC:
        for s in seeds:
            out.append(((tag, "nc", nc), build(scale, base(), {"directory": {"mismatch_sigma": 0.67}},
                                               pp(eta=eta, committee_size=nc), seed=s, scheme=PAPER)))
    for st in A8_STALL:
        for s in seeds:
            out.append(((tag, "stall", st), build(scale, base(), STEPC, pp(eta=eta, stall_start=STEP, stall_windows=st // 5),
                                                  seed=s, scheme=PAPER)))
    return out


def a8_capture_mc(n_mc=1_000_000):
    """Monte Carlo of committee capture with sortition weights from the real consensus."""
    from scipy.stats import binom
    from .. import data as D
    df = D.load_network().df
    rng = np.random.default_rng(42)
    rows = []
    wcol = "consweight"
    for pool, mask in (("guard", df.guard.to_numpy(bool)), ("middle", np.ones(len(df), bool))):
        w = df[wcol].to_numpy(float)[mask]
        w = w / w.sum()
        for strat in ("random relays", "largest relays"):
            order = rng.permutation(len(w)) if strat == "random relays" else np.argsort(-w)
            cw = np.cumsum(w[order])
            for beta in (0.05, 0.1, 0.15, 0.2):
                k = int(np.searchsorted(cw, beta)) + 1
                b_ach = float(cw[k - 1])
                for nc in (100, 200, 400):
                    need = math.ceil(nc / 3)  # "at least n_c/3 adversarial seats"
                    seats = rng.binomial(nc, b_ach, size=n_mc)
                    p_mc = float((seats >= need).mean())
                    p_ex = float(binom.sf(need - 1, nc, b_ach))
                    rows.append(dict(pool=pool, strategy=strat, beta_target=beta, beta_achieved=b_ach, n_relays=k, n_c=nc,
                                     seats_needed=need, p_mc=p_mc, p_exact_binomial=p_ex, n_mc=n_mc))
    df2 = pd.DataFrame(rows)
    save(None, "pA8_capture", df2)
    STATUS["A8c"] = rows
    return rows


def a8_plot(res, eta, tag="A8"):
    plt = plt_paper()
    fig, (a, b) = plt.subplots(1, 2, figsize=(7, 2.4))
    rows = []
    x = np.arange(len(A8_NC))
    for pos, c in (("mid", COL[PAPER]), ("exit", ABL2)):
        v = [ms([np.nanmean(wl(o, f"comm_relerr_{pos}")) for o in res[(tag, "nc", nc)]]) for nc in A8_NC]
        a.errorbar(x, [max(t[0], 1e-6) for t in v], yerr=[t[1] for t in v], marker="o", ms=3, color=c, capsize=1.5,
                   label=f"{'middle' if pos == 'mid' else 'exit'} reference")
        for nc, t in zip(A8_NC, v):
            rows.append(dict(part="committee", n_c=str(nc), position=pos, median_rel_err=t[0], ci95=t[1]))
    ev = [ms([100 * tail(o["excess"]) for o in res[(tag, "nc", nc)]]) for nc in A8_NC]
    for nc, t in zip(A8_NC, ev):
        rows.append(dict(part="committee", n_c=str(nc), position="all", excess_pct=t[0], excess_ci95=t[1]))
    a2 = a.twinx()
    a2.errorbar(x + 0.08, [t[0] for t in ev], yerr=[t[1] for t in ev], marker="s", ms=3, color=REF, capsize=1.5, ls="--")
    a2.set_ylabel("excess (%)", color=REF)
    a.set_yscale("log"); a.set_xticks(x, [str(n) for n in A8_NC]); a.set_xlabel("committee seats n_c")
    a.set_ylabel("median rel. error vs full median"); a.legend(fontsize=5.5); a.set_title("(a) committee size", fontsize=7.5)
    cmap = plt.get_cmap("Purples")
    for i, st in enumerate(A8_STALL):
        outs = res[(tag, "stall", st)]
        m, _ = agg(np.array([smooth(o["excess"], 6) for o in outs]))
        t = ((np.arange(len(m)) + 0.5) * 6 - STEP) * 10 / 60
        b.plot(t, np.maximum(100 * m, 0.1), color=cmap(0.4 + 0.18 * i), label=f"stall {st} min")
        seg = lambda a_, b_: ms([100 * tail(o["excess"][STEP + a_:STEP + b_], 1.0) for o in outs])
        dur = seg(0, max(st * 6, 6))
        aft = seg(st * 6, st * 6 + 180)
        rows.append(dict(part="stall", stall_min=st, excess_during_pct=dur[0], during_ci95=dur[1],
                         excess_30min_after_pct=aft[0], after_ci95=aft[1],
                         t_within5pct_min=float(np.nanmean([time_to(o["excess"]) for o in outs]))))
    b.axvline(0, color=REF, ls=":", lw=0.8)
    b.set_yscale("log"); b.set_xlabel("minutes since step (stall starts at the step)"); b.set_ylabel("excess (%)")
    b.legend(fontsize=5.5); b.set_title("(b) reference stall", fontsize=7.5)
    df = pd.DataFrame(rows)
    save(fig, "pA8_committee", df[df.part == "committee"])
    save(None, "pA8_stall", df[df.part == "stall"])
    import shutil
    for ext in ("png", "pdf"):
        shutil.copy(os.path.join(FIGD, f"pA8_committee.{ext}"), os.path.join(FIGD, f"pA8_stall.{ext}"))
    STATUS[tag] = rows
    return rows


# =============================================================================================== driver
A_ORDER = ["A1", "A2", "A3", "A4", "A5", "A6", "A7", "A8"]


def phase_a(jobs, only):
    scale, seeds = "small", SEEDS_A
    eta, eb = eta0(), eta_bound()
    g = []
    if "A1" in only: g += a1_cfgs(scale, seeds)
    if "A2" in only: g += a2_cfgs(scale, seeds, eta, eb)
    if "A3" in only: g += a3_cfgs(scale, seeds, eta)
    if "A4" in only: g += a4_cfgs(scale, seeds, eta)
    if "A5" in only: g += a5_cfgs(scale, seeds, eta)
    if "A6" in only or "A7" in only: g += a6_cfgs(scale, seeds, eta)
    if "A8" in only: g += a8_cfgs(scale, seeds, eta)
    t0 = time.time()
    res = run(g, jobs)
    print(f"Phase A runs: {len(g)} in {time.time() - t0:.0f}s", flush=True)
    STATUS["phaseA_runs"] = len(g)
    STATUS["phaseA_sim_wall_s"] = time.time() - t0
    for k, f in (("A1", lambda: a1_plot(res)), ("A2", lambda: a2_plot(res, eta, eb, name="pA2")),
                 ("A3", lambda: a3_plot(res, eta)), ("A4", lambda: a4_plot(res, eta)), ("A5", lambda: a5_plot(res, eta)),
                 ("A6", lambda: a6_analyse(res)), ("A7", lambda: a7_overhead(res)), ("A8", lambda: (a8_plot(res, eta), a8_capture_mc()))):
        if k in only:
            t1 = time.time()
            f()
            print(f"{k} analysed in {time.time() - t1:.0f}s", flush=True)
    return res


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--phase", default="A", choices=["0", "A", "B", "C"])
    ap.add_argument("--jobs", type=int, default=11)
    ap.add_argument("--only", nargs="+", default=None)
    a = ap.parse_args()
    t0 = time.time()
    if a.phase == "0":
        res = run(tune_cfgs("small"), a.jobs)
        tune_eval(res, "small")
    elif a.phase == "A":
        phase_a(a.jobs, a.only or A_ORDER)
    elif a.phase == "B":
        phase_b(a.jobs, a.only or B_ORDER)
    elif a.phase == "C":
        phase_c(a.jobs, a.only or C_ORDER)
    out = os.path.join(DATAD, f"status_phase{a.phase}.json")
    prev = {}
    if os.path.exists(out):
        with open(out) as f:
            prev = json.load(f)
    prev.update(STATUS)
    prev[f"wall_s_last_run"] = time.time() - t0
    with open(out, "w") as f:
        json.dump(prev, f, indent=1, default=lambda x: x.tolist() if hasattr(x, "tolist") else str(x))
    print(f"phase {a.phase} done in {time.time() - t0:.0f}s", flush=True)



# =============================================================================================== Phase B (654 relays)
B_ORDER = ["B0", "B1", "B2", "B3", "B4", "B5", "B6", "B7", "B8"]
SC = "scaled"
R6H = 2160


def eta_s():
    return tuned_eta()["scaled"]["eta_unconstrained_best"]


def b2_arms():
    t = tuned_eta()["scaled"]
    e, eb, em = t["eta_unconstrained_best"], t["tuned_eta"], t["eta_max_strict"]
    arms = [(f"paper η={m:g}×η*", PAPER, pp(eta=m * e, stability_log=True)) for m in (1, 4, 16)]
    arms += [("paper η=η_bound", PAPER, pp(eta=eb, stability_log=True)),
             ("paper η=4×η_max", PAPER, pp(eta=4 * em, stability_log=True)),
             ("paper η=16×η_max", PAPER, pp(eta=16 * em, stability_log=True)),
             ("paper, hourly ref", PAPER, pp(eta=e, ref_period=360, stability_log=True)),
             ("v2", V2, {}), ("vanilla", "vanilla", {}), ("oracle", "oracle", {})]
    return arms


FLOOD = {"capacity": {"process": "step", "step_round": STEP, "step_frac": 0.2, "step_mult": 0.3,
                      "step_end_round": STEP + 360, "step_honest_only": True}}
B3_STRATS = [("persistent steering", {"adversary": {"kind": "passive", "frac": 0.1}}, {}),
             ("flood honest relays", {"adversary": {"kind": "passive", "frac": 0.1}}, FLOOD),
             ("bait-and-switch", {"adversary": {"kind": "bait_switch", "frac": 0.1, "D1": 720, "D2": 360, "low_mult": 0.05, "phase": 97}}, {})]


def b3_cfgs(seeds):
    e = eta_s()
    out = []
    for sn, adv, extra in B3_STRATS:
        arms = a3_arms(e) if sn == "persistent steering" else a3_arms(e)[:2]
        for nm, sc, ov in arms:
            for s in seeds:
                a = {"adversary": dict(adv["adversary"], beta_ch=0.2)}
                out.append((("B3", sn, nm, True), build(SC, base(R6H), a, extra, ov, seed=s, scheme=sc)))
        hon_arms = [x for x in arms if x[0] != "enforcement off"]
        for nm, sc, ov in hon_arms:
            for s in seeds:
                a = {"adversary": dict(adv["adversary"], beta_ch=0.0)}
                out.append((("B3", sn, nm, False), build(SC, base(R6H), a, extra, ov, seed=s, scheme=sc)))
    return out


def b3_plot(res):
    plt = plt_paper()
    cols = {"band+budget": COL[PAPER], "band, no budget": ABL2, "enforcement off": ABL, "v2": COL[V2]}
    fig, axs = plt.subplots(1, 3, figsize=(7, 2.3), sharey=True)
    rows, crow = [], []
    for ax, (sn, _, _) in zip(axs, B3_STRATS):
        for key in [k for k in res if k[0] == "B3" and k[1] == sn and k[3]]:
            nm = key[2]
            outs = res[key]
            sh = np.array([smooth((o["att_mid"] + o["att_exit"]) / 2, 30) for o in outs])
            m, _ = agg(100 * sh)
            t = (np.arange(len(m)) + 0.5) * 5 / 60
            ax.plot(t, m, color=cols[nm], label=nm)
            hon_key = ("B3", sn, "band+budget" if nm == "enforcement off" else nm, False)
            hon = {o["cfg"]["seed"]: o for o in res[hon_key]}
            s = ms([100 * tail((o["att_mid"] + o["att_exit"]) / 2) for o in outs])
            xe = ms([100 * (tail(o["excess"]) - tail(hon[o["cfg"]["seed"]]["excess"])) for o in outs])
            rows.append(dict(strategy=sn, arm=nm, share_pct=s[0], share_ci95=s[1], extra_excess_pp=xe[0], extra_ci95=xe[1],
                             share_mid_pct=ms([100 * tail(o["att_mid"]) for o in outs])[0],
                             share_exit_pct=ms([100 * tail(o["att_exit"]) for o in outs])[0], n_seeds=len(outs)))
            if nm in ("band+budget", "band, no budget"):
                for pos in ("mid", "exit"):
                    for o in outs:
                        l, r = cum_vs_bound(o, hon[o["cfg"]["seed"]], pos)
                        crow.append(dict(strategy=sn, arm=nm, position=pos, seed=o["cfg"]["seed"], final_cum_excess=float(l[-1]),
                                         final_bound=float(r[-1]), max_ratio=float(np.max(l / np.maximum(r, 1e-9))),
                                         violated=bool(np.any(l > r)), cum=l.tolist(), bound=r.tolist()))
        capsh = 100 * float(np.mean([o["c0"][o["A"]].sum() / o["c0"].sum() for o in res[("B3", sn, "band+budget", True)]]))
        ax.axhline(capsh, color=REF, ls=":", lw=0.8)
        ax.set_title(sn, fontsize=7.5); ax.set_xlabel("time (h)")
    axs[0].set_ylabel("colluders' share of selections (%)"); axs[0].legend(fontsize=5.5)
    save(fig, "pB3_capture_6h", pd.DataFrame(rows))
    cdf = pd.DataFrame(crow)
    fig, axs = plt.subplots(1, 3, figsize=(7, 2.3))
    for ax, (sn, _, _) in zip(axs, B3_STRATS):
        for nm in ("band+budget", "band, no budget"):
            g = cdf[(cdf.strategy == sn) & (cdf.arm == nm) & (cdf.position == "mid")]
            if not len(g):
                continue
            n = min(len(x) for x in g.cum)
            L = np.mean([x[:n] for x in g.cum], 0); Rb = np.mean([x[:n] for x in g.bound], 0)
            t = np.arange(1, n + 1) * 5 / 60
            ax.plot(t, L, color=cols[nm], label=f"{nm}")
            if nm == "band+budget":
                ax.plot(t, Rb, color=cols[nm], ls="--", label="Thm 6.4 bound")
        ax.set_title(f"{sn} (middle position)", fontsize=7); ax.set_xlabel("time (h)")
    axs[0].set_ylabel("cumulative excess load on A (circuits)"); axs[0].legend(fontsize=5.5)
    save(fig, "pB3_cumulative", cdf.drop(columns=["cum", "bound"]))
    STATUS["B3"] = rows
    return rows


B4_B = [50, 100, 250, 500]
B4_W = [(2.5, 15), (5, 30), (10, 60)]
B4_PS = [0.001, 0.01, 0.05]


def b4_cfgs(seeds):
    e = eta_s()
    out = []
    for B in B4_B:
        for wm, w in B4_W:
            for s in seeds:
                out.append((("B4", B, wm, 0.01), build(SC, base(), {"directory": {"mismatch_sigma": 0.67}},
                                                       pp(eta=e, probe_budget=B, w=w, accuracy_log=True), seed=s, scheme=PAPER)))
    for ps in B4_PS:
        if ps == 0.01:
            continue
        for s in seeds:
            out.append((("B4", 250, 5, ps), build(SC, base(), {"directory": {"mismatch_sigma": 0.67}},
                                                  pp(eta=e, probe_size=ps, accuracy_log=True), seed=s, scheme=PAPER)))
    return out


def _unused_user_bytes_per_message():
    """Tor Metrics-style estimate: total relay bandwidth (bytes/s, counted at each of 3 hops) ÷ users, per 10 s round."""
    from .. import data as D
    net = D.load_network()
    bw = float(net.df.observed_bandwidth.sum())
    users = float(net.clients.users.sum()) if hasattr(net, "clients") and "users" in getattr(net, "clients", pd.DataFrame()).columns else np.nan
    return bw, users


def b4_plot(res):
    plt = plt_paper()
    fig, axs = plt.subplots(1, 3, figsize=(7, 2.3))
    rows = []
    cm = plt.get_cmap("Blues")
    for i, (wm, w) in enumerate(B4_W):
        er, ex, rerr = [], [], []
        for B in B4_B:
            outs = res[("B4", B, wm, 0.01)]
            e1 = ms([np.nanmean(np.r_[wl(o, "est_mae_mid")[2:], wl(o, "est_mae_exit")[2:]]) for o in outs])
            e2 = ms([np.nanmean(np.r_[wl(o, "read_mae_mid")[2:], wl(o, "read_mae_exit")[2:]]) for o in outs])
            qm = ms([np.nanmean(np.r_[wl(o, "Q_mean_mid")[2:], wl(o, "Q_mean_exit")[2:]]) for o in outs])
            x = ms([100 * tail(o["excess"]) for o in outs])
            pl = ms([100 * np.nanmean(o["probe"][R2H // 2:]) / (3 * np.nanmean(o["N"][R2H // 2:])) for o in outs])
            ppc = ms([np.nanmean(wl(o, "probes_per_chooser_mid")[2:]) for o in outs])
            ppe = ms([np.nanmean(wl(o, "probes_per_chooser_exit")[2:]) for o in outs])
            er.append(e1); rerr.append(e2); ex.append(x)
            rows.append(dict(B=B, window_min=wm, probe_size=0.01, est_mae_s=e1[0], est_mae_ci95=e1[1], reading_mae_s=e2[0],
                             reading_mae_ci95=e2[1], mean_true_cost_to_go_s=qm[0], excess_pct=x[0], excess_ci95=x[1],
                             probe_load_pct_of_carried=pl[0], probe_load_ci95=pl[1], probes_per_guard_window=ppc[0],
                             probes_per_middle_window=ppe[0]))
        c = cm(0.45 + 0.25 * i)
        axs[0].errorbar(B4_B, [v[0] for v in rerr], yerr=[v[1] for v in rerr], color=c, marker="o", ms=3, capsize=1.5, label=f"w={wm:g} min")
        axs[0].errorbar(B4_B, [v[0] for v in er], yerr=[v[1] for v in er], color=c, marker="s", ms=3, capsize=1.5, ls="--")
        axs[1].errorbar(B4_B, [v[0] for v in ex], yerr=[v[1] for v in ex], color=c, marker="o", ms=3, capsize=1.5, label=f"w={wm:g} min")
    for ps in B4_PS:
        outs = res[("B4", 250, 5, ps)]
        pl = ms([100 * np.nanmean(o["probe"][R2H // 2:]) / (3 * np.nanmean(o["N"][R2H // 2:])) for o in outs])
        x = ms([100 * tail(o["excess"]) for o in outs])
        if ps != 0.01:
            rows.append(dict(B=250, window_min=5, probe_size=ps, excess_pct=x[0], excess_ci95=x[1], probe_load_pct_of_carried=pl[0], probe_load_ci95=pl[1]))
        axs[2].errorbar([ps], [pl[0]], yerr=[pl[1]], color=COL[PAPER], marker="o", ms=3, capsize=1.5)
    for ax in axs[:2]:
        ax.set_xscale("log"); ax.set_xlabel("probe budget B per window")
    axs[0].set_yscale("log"); axs[0].set_ylabel("abs. error vs true cost-to-go (s)")
    axs[0].set_title("(a) reading (solid) / estimate (dashed)", fontsize=7); axs[0].legend(fontsize=5.5)
    axs[1].set_ylabel("excess (%)"); axs[1].set_title("(b) efficiency", fontsize=7)
    axs[2].set_xscale("log"); axs[2].set_yscale("log"); axs[2].set_xlabel("probe size (messages)")
    axs[2].set_ylabel("probe load (% of carried)"); axs[2].set_title("(c) load (B=250, w=5 min)", fontsize=7)
    df = pd.DataFrame(rows)
    save(fig, "pB4_probes", df)
    STATUS["B4"] = rows
    return rows


def b4_bytes():
    """Probe bytes against user traffic on the real 2026-10-02 network (assumptions in the 'assumption' column)."""
    from .. import data as D
    df = D.load_network().df
    users = float(pd.read_csv(os.path.join(common.ROOT, "regretor", "data", "clients_by_country.csv"))["users"].sum())
    bw = float(df.observed_bandwidth.sum())
    cw = df.consweight.to_numpy(float)
    g = df.guard.to_numpy(bool)
    ex = df.exit.to_numpy(bool)
    B, qmin = PAPER_DEFAULTS["probe_budget"], PAPER_DEFAULTS["q_min"]
    pm = cw / cw.sum()
    pe = cw[ex] / cw[ex].sum()
    Pg = float(np.minimum(1, np.maximum(B * pm, qmin)).sum())
    Pm = float(np.minimum(1, np.maximum(B * pe, qmin)).sum())
    probe_b = 12 * 512
    crossings_per_s = (g.sum() * Pg * 2 + len(df) * Pm * 1) / 300.0
    probe_Bps = crossings_per_s * probe_b
    per_user_per_round_hop = bw * 10.0 / 3.0 / users
    rows = [dict(item="relays / guards / exits", value=f"{len(df)} / {int(g.sum())} / {int(ex.sum())}", assumption="real consensus 2026-10-02"),
            dict(item="probes per guard per window", value=Pg, assumption="Σ_u min(1, max(B π̄, q_min)), π̄ ∝ consensus weight"),
            dict(item="probes per middle per window", value=Pm, assumption="as above over exits"),
            dict(item="probe bytes per relay crossed", value=probe_b, assumption="12 cells × 512 B"),
            dict(item="probe relay-bytes per second, network-wide", value=probe_Bps, assumption="guard probes cross 2 relays, middle probes 1"),
            dict(item="total observed relay bandwidth (B/s)", value=bw, assumption="Σ observed bandwidth from descriptors"),
            dict(item="probe bytes / total observed relay bandwidth", value=probe_Bps / bw, assumption="upper bound on carried traffic; divide by utilisation for the share of carried traffic"),
            dict(item="probe bytes / carried traffic at 50 % utilisation", value=probe_Bps / (0.5 * bw), assumption="relays carry half their observed bandwidth"),
            dict(item="users (Tor Metrics, Aug–Sep 2026 mean)", value=users, assumption="userstats-relay-country"),
            dict(item="user bytes per 10 s round per hop", value=per_user_per_round_hop, assumption="total relay bandwidth ÷ 3 hops ÷ users × 10 s"),
            dict(item="probe size in simulator message units", value=probe_b / per_user_per_round_hop, assumption="6 KB ÷ user bytes per round per hop"),
            dict(item="probe bytes per second per chooser (guard)", value=Pg * 2 * probe_b / 300.0, assumption="paper says ≈ 5 KB/s at B = 250")]
    d = pd.DataFrame(rows)
    save(None, "pB4_probe_bytes", d)
    STATUS["B4_bytes"] = rows
    return rows


def b5_cfgs(seeds):
    e = eta_s()
    out = []
    for b in (0.05, 0.1, 0.15):
        for sc, ov in ((PAPER, pp(eta=e)), ("vanilla", {})):
            for s in seeds:
                out.append((("B5", b, sc), build(SC, base(), {"adversary": {"kind": "passive", "frac": b}}, ov, seed=s, scheme=sc)))
    return out


def b5_plot(res):
    plt = plt_paper()
    fig, ax = plt.subplots(figsize=(3.3, 2.4))
    rows = []
    for sc, c in ((PAPER, COL[PAPER]), ("vanilla", COL["vanilla"])):
        v = []
        for b in (0.05, 0.1, 0.15):
            outs = res[("B5", b, sc)]
            cmp_ = ms([100 * tail(o["compromise"]) for o in outs])
            v.append(cmp_)
            r = dict(beta=b, scheme=sc, compromise_pct=cmp_[0], ci95=cmp_[1],
                     guard_adv_pct=ms([100 * tail(o["att_guard"]) for o in outs])[0],
                     exit_adv_pct=ms([100 * tail(o["att_exit"]) for o in outs])[0])
            if sc == PAPER:
                bounds = []
                for o in outs:
                    w = o["scheme_stats"]["wlog"]
                    bE = np.array([r_["refA_exit"].sum() for r_ in w if "refA_exit" in r_])
                    bounds.append(100 * math.exp(PAPER_DEFAULTS["theta_middle"]) * tail(o["att_guard"]) * tail(bE))
                r["bound_pct"], r["bound_ci95"] = ms(bounds)
                r["ref_exit_share_A_pct"] = ms([100 * tail(np.array([r_["refA_exit"].sum() for r_ in o["scheme_stats"]["wlog"]])) for o in outs])[0]
            rows.append(r)
        ax.errorbar(np.array([5, 10, 15]), [x[0] for x in v], yerr=[x[1] for x in v], marker="o", ms=3, color=c, capsize=1.5, label=LAB[sc])
    bd = [r["bound_pct"] for r in rows if r["scheme"] == PAPER]
    ax.plot([5, 10, 15], bd, color=COL[PAPER], ls="--", lw=1, label="bound e^{θ₂}·P(guard∈A)·π̄_E(A)")
    ax.set_xlabel("adversary's share of guard and exit capacity (%)"); ax.set_ylabel("circuits with guard and exit in A (%)")
    ax.set_yscale("log"); ax.legend(fontsize=5.5)
    save(fig, "pB5_compromise", pd.DataFrame(rows))
    STATUS["B5"] = rows
    return rows


def b6_cfgs(seeds):
    e = eta_s()
    return [(("B6", pl), build(SC, base(), {"directory": {"mismatch_sigma": 0.67}}, pp(eta=e, list_log=True, probe_loss=pl), seed=s, scheme=PAPER))
            for pl in ("full_delay", "queueing_only") for s in seeds]


def guess_attack(o, ns=(10, 50, 200, 1000), n_clients=2000, seed=0):
    """Bayesian guard guessing by an exit that links n circuits of a client and knows all published lists."""
    ss = o["scheme_stats"]
    L = ss["lists_mid"]                       # (T, G, n) float32
    T = L.shape[0]
    from ..env import Env
    env = Env(o["cfg"])
    env.directory(0)
    g = ss["guards"]
    prior = env.wg[g] / env.wg[g].sum()
    rng = np.random.default_rng(seed)
    Lg = np.log(np.maximum(L[T // 2:].astype(float), 1e-300))
    Tw = Lg.shape[0]
    out = []
    G = len(g)
    true = rng.choice(G, size=n_clients, p=prior)
    lp = np.tile(np.log(prior), (n_clients, 1))
    done = 0
    P = np.exp(Lg)
    for n in sorted(ns):
        for _ in range(n - done):
            t = rng.integers(0, Tw, size=n_clients)
            cdf = np.cumsum(P[t, true], axis=1)
            u = rng.random(n_clients) * cdf[:, -1]
            mids = (cdf < u[:, None]).sum(1)
            lp += Lg[t, :, mids]
        done = n
        rank = np.argsort(-lp, axis=1)
        top1 = float(np.mean(rank[:, 0] == true))
        top10 = float(np.mean((rank[:, :10] == true[:, None]).any(1)))
        out.append(dict(n=n, top1=top1, top10=top10))
    pr = np.sort(prior)[::-1]
    pz = prior[prior > 0]
    Heff = -np.sum(pz * np.log(pz))
    kl_mean = float(np.mean(np.concatenate([r["kl_guard"] for r in ss["wlog"]])))
    for r in out:
        r["vanilla_top1"] = float(pr[0]); r["vanilla_top10"] = float(pr[:10].sum())
        th = PAPER_DEFAULTS["theta_guard"]
        r["fano_bound_worst"] = min(1.0, (r["n"] * th * math.tanh(th / 2) + math.log(2)) / Heff)
        r["fano_bound_realised_kl"] = min(1.0, (r["n"] * kl_mean + math.log(2)) / Heff)
        r["n_guards"] = G; r["H_prior_nats"] = Heff; r["kl_mean"] = kl_mean
    return out


def b6_analyse(res):
    rows = []
    div = []
    for pl in ("full_delay", "queueing_only"):
        for o in res[("B6", pl)]:
            for r in guess_attack(o):
                r.update(probe_loss=pl, seed=o["cfg"]["seed"])
                rows.append(r)
            L = o["scheme_stats"]["lists_mid"][-1].astype(float)
            ix = np.random.default_rng(1).choice(L.shape[0], size=(200, 2))
            a, b = L[ix[:, 0]], L[ix[:, 1]]
            kl = np.sum(np.where(a > 0, a * np.log(np.maximum(a, 1e-300) / np.maximum(b, 1e-300)), 0), 1)
            div.append(dict(probe_loss=pl, seed=o["cfg"]["seed"], pairwise_kl_mean=float(kl.mean()), pairwise_kl_max=float(kl.max())))
    df = pd.DataFrame(rows)
    agg_ = df.groupby(["probe_loss", "n"]).agg(top1=("top1", "mean"), top1_sd=("top1", "std"), top10=("top10", "mean"),
                                                 vanilla_top1=("vanilla_top1", "mean"), vanilla_top10=("vanilla_top10", "mean"),
                                                 fano_worst=("fano_bound_worst", "mean"), fano_realised=("fano_bound_realised_kl", "mean"),
                                                 kl_mean=("kl_mean", "mean"), n_guards=("n_guards", "mean")).reset_index()
    dv = pd.DataFrame(div).groupby("probe_loss").mean(numeric_only=True).reset_index()
    agg_ = agg_.merge(dv[["probe_loss", "pairwise_kl_mean", "pairwise_kl_max"]], on="probe_loss")
    plt = plt_paper()
    fig, ax = plt.subplots(figsize=(3.3, 2.5))
    for pl, c in (("full_delay", COL[PAPER]), ("queueing_only", ABL2)):
        d = agg_[agg_.probe_loss == pl]
        ax.plot(d.n, 100 * d.top1, marker="o", ms=3, color=c, label=f"top-1, {pl}")
        ax.plot(d.n, 100 * d.top10, marker="s", ms=3, color=c, ls="--", label=f"top-10, {pl}")
    d = agg_[agg_.probe_loss == "full_delay"]
    ax.plot(d.n, 100 * d.vanilla_top1, color=COL["vanilla"], lw=1, label="vanilla top-1 (prior)")
    ax.plot(d.n, 100 * d.vanilla_top10, color=COL["vanilla"], lw=1, ls="--", label="vanilla top-10")
    ax.plot(d.n, 100 * d.fano_worst, color=REF, ls=":", lw=1, label="Fano bound (worst-case KL)")
    ax.plot(d.n, 100 * d.fano_realised, color=REF, ls="-.", lw=1, label="Fano bound (realised KL)")
    ax.set_xscale("log"); ax.set_yscale("log"); ax.set_xlabel("linked circuits n"); ax.set_ylabel("guard identified (%)")
    ax.legend(fontsize=5)
    save(fig, "pB6_guard_discovery", agg_)
    STATUS["B6"] = agg_.to_dict("records")
    return agg_


def b7_cfgs(seeds):
    return [(("B7",) + k[1:], c) for k, c in a5_cfgs(SC, seeds, eta_s(), tag="B7")]


B8_GRID = [("θ₁", "theta_guard", [0.1, 0.25, 0.5]), ("θ₂", "theta_middle", [0.25, 0.5, 1.0]), ("γ", "budget_gamma", [0.02, 0.05, 0.1])]


def b8_cfgs(seeds):
    e = eta_s()
    out = []
    for lab, key, vals in B8_GRID:
        for v in vals:
            for s in seeds:
                out.append((("B8", key, v, "eff"), build(SC, base(), {"directory": {"mismatch_sigma": 0.67}}, pp(eta=e, **{key: v}), seed=s, scheme=PAPER)))
                out.append((("B8", key, v, "cap"), build(SC, base(), {"adversary": {"kind": "passive", "frac": 0.1, "beta_ch": 0.2}},
                                                        pp(eta=e, witnesses_captured_frac=0.0, **{key: v}), seed=s, scheme=PAPER)))
    return out


def b8_plot(res):
    plt = plt_paper()
    fig, axs = plt.subplots(1, 3, figsize=(7, 2.3))
    rows = []
    for ax, (lab, key, vals) in zip(axs, B8_GRID):
        ex = [ms([100 * tail(o["excess"]) for o in res[("B8", key, v, "eff")]]) for v in vals]
        sh = [ms([100 * tail((o["att_mid"] + o["att_exit"]) / 2) for o in res[("B8", key, v, "cap")]]) for v in vals]
        ax.errorbar(vals, [x[0] for x in ex], yerr=[x[1] for x in ex], marker="o", ms=3, color=COL[PAPER], capsize=1.5, label="excess (%), σ=0.67")
        ax.errorbar(vals, [x[0] for x in sh], yerr=[x[1] for x in sh], marker="s", ms=3, color=ABL, capsize=1.5, label="colluder share (%), β=0.2")
        ax.set_xlabel(lab); ax.set_xscale("log")
        for v, x, y in zip(vals, ex, sh):
            rows.append(dict(param=key, value=v, excess_pct=x[0], excess_ci95=x[1], capture_share_pct=y[0], capture_ci95=y[1]))
    axs[0].legend(fontsize=5.5)
    save(fig, "pB8_sensitivity", pd.DataFrame(rows))
    STATUS["B8"] = rows
    return rows


def phase_b(jobs, only):
    seeds = SEEDS_B
    t0 = time.time()
    if "B0" in only:
        res = run(tune_cfgs(SC), jobs)
        tune_eval(res, SC)
        print(f"B0 tuning done {time.time() - t0:.0f}s", flush=True)
    e = eta_s()
    g = []
    if "B1" in only: g += a1_cfgs(SC, seeds, schemes=A1_SCH + ["claps_cr"], tag="B1")
    if "B2" in only: g += a2_cfgs(SC, seeds, e, None, tag="B2", arms=b2_arms())
    if "B3" in only: g += b3_cfgs(seeds)
    if "B4" in only: g += b4_cfgs(seeds)
    if "B5" in only: g += b5_cfgs(seeds)
    if "B6" in only: g += b6_cfgs(seeds)
    if "B7" in only: g += b7_cfgs(SEEDS_B[:3])
    if "B8" in only: g += b8_cfgs(SEEDS_B[:3])
    t1 = time.time()
    res = run(g, jobs)
    print(f"Phase B runs: {len(g)} in {time.time() - t1:.0f}s", flush=True)
    STATUS["phaseB_runs"] = len(g)
    STATUS["phaseB_sim_wall_s"] = time.time() - t1
    steps = (("B1", lambda: a1_plot(res, tag="B1", schemes=A1_SCH + ["claps_cr"], name="pB1_excess_vs_sigma")),
             ("B1", lambda: b1_latency_cdf(res)),
             ("B2", lambda: a2_plot(res, e, None, tag="B2", name="pB2", arms=b2_arms())),
             ("B3", lambda: b3_plot(res)), ("B4", lambda: b4_plot(res)), ("B4", b4_bytes), ("B5", lambda: b5_plot(res)),
             ("B6", lambda: b6_analyse(res)), ("B7", lambda: a5_plot(res, e, tag="B7", name="pB7_ablation")),
             ("B8", lambda: b8_plot(res)))
    for k, f in steps:
        if k in only:
            t1 = time.time()
            try:
                f()
            except Exception as ex:  # keep going; record the failure
                import traceback
                STATUS[f"{k}_error"] = traceback.format_exc()
                print(f"{k} FAILED: {ex!r}", flush=True)
            print(f"{k} analysed in {time.time() - t1:.0f}s", flush=True)
    return res


def b1_latency_cdf(res):
    from ..metrics import LAT_BINS, LAT_HI, LAT_LO
    plt = plt_paper()
    fig, ax = plt.subplots(figsize=(3.3, 2.4))
    ci = [s[0] for s in SIGMAS].index("σ=0.67")
    edges = 10 ** (LAT_LO + (LAT_HI - LAT_LO) * np.arange(1, LAT_BINS + 1) / LAT_BINS)
    rows = []
    for sc in ["vanilla", "oracle", V2, PAPER, "claps_cr"]:
        h = np.sum([o["lat_hist"] for o in res[("B1", ci, sc)]], axis=0).astype(float)
        cdf = np.cumsum(h) / h.sum()
        ax.plot(edges, cdf, color=COL[sc], ls="--" if sc == "oracle" else "-", label=LAB[sc])
        for e_, c_ in zip(edges[::4], cdf[::4]):
            rows.append(dict(scheme=sc, latency_s=float(e_), cdf=float(c_)))
    ax.set_xscale("log"); ax.set_xlabel("end-to-end latency (s), σ=0.67"); ax.set_ylabel("CDF"); ax.legend(fontsize=5.5)
    save(fig, "pB1_latency_cdf", pd.DataFrame(rows))


# =============================================================================================== Phase C
C_ORDER = ["C1", "C2"]


def phase_c(jobs, only):
    from .paper_c import phase_c as _pc
    return _pc(jobs, only)


if __name__ == "__main__":
    main()
