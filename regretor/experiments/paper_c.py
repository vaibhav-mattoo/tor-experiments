"""Phase C of the paper experiments (long simulator runs; optional mixnet check).

python -m regretor.experiments.paper --phase C [--only C1 C2]
"""
import numpy as np
import pandas as pd

from .common import agg, build, smooth
from .paper import (ABL2, COL, PAPER, REF, STATUS, SWITCH, V2, base, cum_vs_bound, eta_s, ms, plt_paper, pp, run, save,
                    tail)

R12H = 4320
SEEDS_C = [3000, 3001, 3002]


def c1_cfgs():
    e = eta_s()
    out = []
    arms = [("band+budget", PAPER, pp(eta=e)), ("band, no budget", PAPER, pp(eta=e, budget=False)), ("v2", V2, {})]
    for nm, sc, ov in arms:
        for beta in (0.2, 0.0):
            for s in SEEDS_C:
                out.append((("C1", nm, beta), build("scaled", base(R12H), SWITCH,
                                                    {"adversary": {"kind": "passive", "frac": 0.1, "beta_ch": beta}}, ov,
                                                    seed=s, scheme=sc)))
    return out


def c1_plot(res):
    plt = plt_paper()
    fig, axs = plt.subplots(1, 3, figsize=(7, 2.3))
    cols = {"band+budget": COL[PAPER], "band, no budget": ABL2, "v2": COL[V2]}
    rows = []
    for nm in ("band+budget", "band, no budget", "v2"):
        att, hon = res[("C1", nm, 0.2)], {o["cfg"]["seed"]: o for o in res[("C1", nm, 0.0)]}
        k = 180
        ex, _ = agg(np.array([smooth(o["excess"], k) for o in att]))
        t = (np.arange(len(ex)) + 0.5) * k * 10 / 3600
        axs[0].plot(t, 100 * ex, color=cols[nm], label=nm)
        sh, _ = agg(np.array([smooth((o["att_mid"] + o["att_exit"]) / 2, k) for o in att]))
        axs[1].plot(t, 100 * sh, color=cols[nm], label=nm)
        r = dict(arm=nm)
        for h0, h1 in ((0, 3), (3, 6), (6, 9), (9, 12)):
            sl = slice(h0 * 360, h1 * 360)
            r[f"excess_h{h0}_{h1}"], r[f"excess_h{h0}_{h1}_ci95"] = ms([100 * np.nanmean(o["excess"][sl]) for o in att])
            r[f"share_h{h0}_{h1}"], r[f"share_h{h0}_{h1}_ci95"] = ms([100 * np.nanmean(((o["att_mid"] + o["att_exit"]) / 2)[sl]) for o in att])
        r["extra_excess_pp"], r["extra_ci95"] = ms([100 * (tail(o["excess"]) - tail(hon[o["cfg"]["seed"]]["excess"])) for o in att])
        if nm != "v2":
            L, B = [], []
            for o in att:
                l, b = cum_vs_bound(o, hon[o["cfg"]["seed"]], "mid")
                L.append(l); B.append(b)
            n = min(len(x) for x in L)
            Lm, Bm = np.mean([x[:n] for x in L], 0), np.mean([x[:n] for x in B], 0)
            tt = np.arange(1, n + 1) * 5 / 60
            axs[2].plot(tt, Lm, color=cols[nm], label=f"{nm}")
            if nm == "band+budget":
                axs[2].plot(tt, Bm, color=cols[nm], ls="--", label="Thm 6.4 bound")
            r["final_cum_excess_mid"] = float(Lm[-1]); r["final_bound_mid"] = float(Bm[-1])
            r["bound_violated_seeds"] = int(sum(np.any(l[:n] > b[:n]) for l, b in zip(L, B)))
            # growth: cumulative excess per hour in hours 0–6 vs 6–12
            per_h = np.diff(np.r_[0, Lm[11::12]])
            r["cum_excess_per_hour_first6h"] = float(per_h[:6].mean()); r["cum_excess_per_hour_last6h"] = float(per_h[6:].mean())
        rows.append(r)
    capsh = 100 * float(np.mean([o["c0"][o["A"]].sum() / o["c0"].sum() for o in res[("C1", "v2", 0.2)]]))
    axs[1].axhline(capsh, color=REF, ls=":", lw=0.8)
    axs[0].set_ylabel("excess (%), 30-min mean"); axs[0].set_yscale("log"); axs[1].set_ylabel("colluders' share (%)")
    axs[2].set_ylabel("cumulative excess load on A (circuits)")
    for ax in axs:
        ax.set_xlabel("time (h)")
    axs[0].legend(fontsize=5.5); axs[2].legend(fontsize=5.5)
    save(fig, "pC1_long_runs", pd.DataFrame(rows))
    STATUS["C1"] = rows
    return rows


C2_ARMS = [("paper learner (probes)", dict(method="regretor", tau=0.0, lat=dict(policy="paper", w=30))),
           ("OptiMix GWR+LBA, noisy capacities (τ=0.6)", dict(method="gwr+lbacap_noisy", tau=0.6, lat=dict(policy="static", cap_noise=0.5))),
           ("LARMix (τ=0.6)", dict(method="larmix", tau=0.6, lat=dict(policy="static"))),
           ("uniform (Nym default)", dict(method="uniform", tau=0.0, lat=dict(policy="static")))]


def _c2_work(args):
    from .paper_mix import PaperMixSim
    name, cfg = args
    r = PaperMixSim(cfg).run()
    r["arm"] = name
    return r


def c2(jobs):
    from multiprocessing import get_context
    todo = []
    for cap in ("equal", "omega"):
        for name, ov in C2_ARMS:
            for s in SEEDS_C:
                todo.append((name, dict(dataset="nym", W=80, rho_bar=0.7, capacity=cap, seed=s, rounds=720, **ov)))
    with get_context("fork").Pool(jobs) as pool:
        out = pool.map(_c2_work, todo, chunksize=1)
    df = pd.DataFrame(out)
    rows = []
    for (cap, arm), g in df.groupby(["capacity", "arm"], sort=False):
        r = dict(capacity=cap, arm=arm, n_seeds=len(g))
        for m in ("lat_p50_ms", "lat_p90_ms", "lat_link_ms", "H_r", "excess", "frac_overloaded", "FCP"):
            r[m], r[m + "_ci95"] = ms(g[m].values)
        rows.append(r)
    d = pd.DataFrame(rows)
    plt = plt_paper()
    fig, axs = plt.subplots(1, 2, figsize=(7, 2.4))
    for ax, cap in zip(axs, ("equal", "omega")):
        dd = d[d.capacity == cap]
        for (_, r), c in zip(dd.iterrows(), (COL[PAPER], "#1baf7a", "#eb6834", REF)):
            ax.errorbar(r["lat_p50_ms"], r["H_r"], xerr=r["lat_p50_ms_ci95"], yerr=r["H_r_ci95"], marker="o", ms=4, color=c, label=r["arm"])
        ax.set_xlabel("median end-to-end latency (ms)"); ax.set_ylabel("anonymity H(r) (bits)")
        ax.set_title(f"Nym, 70 % load, capacities {cap}", fontsize=7.5)
    axs[0].legend(fontsize=5.5)
    save(fig, "pC2_mixnet", d)
    STATUS["C2"] = rows
    return rows


def phase_c(jobs, only):
    res = {}
    if "C1" in only:
        res = run(c1_cfgs(), jobs)
        c1_plot(res)
    if "C2" in only:
        c2(jobs)
    return res
