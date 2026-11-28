"""Tables and figures for the design-fix round (Stage C), from the reduced runs of fix.py.

python -m regretor.experiments.fix --stage C --jobs 11      (runs, then calls report())
python -m regretor.experiments.fix_report                  (re-reduces cached runs and writes the tables)
"""
import os

import numpy as np
import pandas as pd

from . import common
from . import eval as E
from . import final as F
from . import fix as X

R1H, R2H, R4H, R6H, STEP = F.R1H, F.R2H, F.R4H, F.R6H, F.STEP
ms = F.ms
LAB = {"ours_a": "(a) per-guard", "ours_b": "(b) shared middle", "ours_c1": "(c) all shared"}
COLV = {"ours_a": "#0047AB", "ours_b": "#7A3E9D", "ours_c1": "#B07AA1"}
LSV = {"ours_a": "-", "ours_b": (0, (4, 1.5)), "ours_c1": (0, (1.2, 1.2))}
MKV = {"ours_a": "o", "ours_b": "d", "ours_c1": "*"}


def h34(x):
    return float(np.nanmean(np.asarray(x)[3 * R1H:4 * R1H]))


def tail_mean(x, frac=0.25):
    x = np.asarray(x, float)
    return float(np.nanmean(x[int(len(x) * (1 - frac)):]))


def cell(v):
    m, h = v
    if m is None or np.isnan(m):
        return "–"
    return f"{m:.2f}" if (h is None or np.isnan(h)) else f"{m:.2f} ± {h:.2f}"


def md_table(df):
    cols = list(df.columns)
    out = ["| " + " | ".join(cols) + " |", "|" + "---|" * len(cols)]
    for _, r in df.iterrows():
        out.append("| " + " | ".join(str(r[c]) for c in cols) + " |")
    return "\n".join(out)


# ---------------------------------------------------------------------------------------------- drift lemma
def drift_check(o, pos="mid"):
    """Per run: windows where π̄^{t+1}(u) > max(π̄^t(u), e^θ d^t(u)) (per-step lemma), the max cumulative ratio
    π̄^t(u) / max(π̄^0(u), e^θ max_{s≤t} d^s(u)), for accomplices and for 20 random relays, and majority failures."""
    recs = o.get(f"drift_{pos}")
    if not recs:
        return None
    nA = int(recs[0]["nA"])
    P = np.array([r["pibar"] for r in recs])
    Pn = np.array([r["pinext"] for r in recs])
    D = np.array([r["d"] for r in recs], float)
    th = np.array([r["theta"] for r in recs])[:, None]
    fail = np.array([r["maj_fail"] for r in recs])
    bound = np.maximum(P, np.exp(th) * np.nan_to_num(D, nan=np.inf))
    tol = 1e-9 * np.maximum(P, 1e-12)
    step_v = Pn > bound + tol
    dmax = np.fmax.accumulate(np.nan_to_num(D, nan=-np.inf), axis=0)
    cum = P / np.maximum(np.maximum(P[:1], 1e-300), np.exp(th) * dmax)
    out = {}
    for nm, sl in (("A", slice(0, nA)), ("rand", slice(nA, None))):
        if P[:, sl].shape[1] == 0:
            continue
        out[f"step_viol_frac_{nm}"] = float(step_v[:, sl].mean())
        out[f"step_viol_any_{nm}"] = bool(step_v[:, sl].any())
        out[f"cum_ratio_max_{nm}"] = float(np.nanmax(cum[:, sl]))
        out[f"step_ratio_max_{nm}"] = float(np.nanmax(Pn[:, sl] / np.maximum(bound[:, sl], 1e-300)))
    out["maj_fail_frac"] = float(fail.mean())
    out["hon_seats_min"] = float(np.min([r["hon_seats"] for r in recs]))
    out["n_updates"] = len(recs)
    return out


def decompose_lemma(att, hon, theta):
    """Theorem 6.4 with the poisoning term bounded through the drift lemma instead of Prop. 6.3: in force during
    window t, π̄(u) <= π̂_t(u) = max(π̄^0(u), e^θ' max_{updates k before t} d^k(u)) (θ' = the proposals' band), which does
    not compound. Returns the decomposition plus bound_lemma = theorem bound + Σ K_H (e^{-θ} π̂_t(A) - y*-share)^+."""
    d = F.decompose(att, hon, theta=theta)
    recs, idx = att.get("drift_mid"), att.get("drift_mid_idx")
    if not recs or idx is None:
        return d
    wa, wh = att["scheme_stats"]["wlog"], hon["scheme_stats"]["wlog"]
    n = min(len(wa), len(wh))
    nA = int(recs[0]["nA"])
    g = lambda W, k: np.array([np.nan if w.get(k) is None else w[k] for w in W[:n]], float)
    K, KD = g(wa, "K_mid"), g(wa, "KD_mid")
    ys_share = g(wh, "capH_mid") / np.maximum(g(wh, "K_mid"), 1)
    pi0 = np.asarray(recs[0]["pibar"][:nA], float)
    env = np.empty((n, nA))
    cur = pi0.copy()
    dmax = np.full(nA, -np.inf)
    j = 0
    for t in range(n):
        env[t] = cur                       # envelope in force during window t (updates strictly before t)
        while j < len(idx) and idx[j] <= t:
            dk = np.asarray(recs[j]["d"][:nA], float)
            dmax = np.fmax(dmax, np.nan_to_num(dk, nan=np.inf))
            cur = np.maximum(pi0, np.exp(float(recs[j]["theta"])) * dmax)
            j += 1
    pois_lem = np.cumsum((K - KD) * np.maximum(np.exp(-theta) * env.sum(1) - ys_share, 0.0))
    d["bound_lemma"] = d["bound"] + pois_lem
    d["env_over_ref"] = float(env[-1].sum() / max(np.asarray(att["scheme_stats"]["wlog"][n - 1]["refA_mid"]).sum(), 1e-12))
    return d


# ---------------------------------------------------------------------------------------------- report
def report(res):
    os.makedirs(X.DATAD, exist_ok=True)
    md = ["# Design-fix round: tables (654 relays, report seeds 3000–3009, mean ± 95 % CI, headline = hours 3–4 of 4 h)\n",
          f"Fix set: **{X.FIXKEY}** = `{X.FIXSETS[X.FIXKEY]}`; geo cap in C1 = `{X.GEOCAP}`; full suite for (a), (b), (c).\n"]

    # ---- C1 attacks
    rows = []
    for nm, _, _ in X.C1_ATT():
        for v in X.V3:
            os_ = res.get(("C1", v, nm), [])
            if not os_:
                continue
            r = dict(attack=nm, version=LAB[v], n=len(os_))
            r["middle share (%)"] = cell(ms([100 * np.nanmean(o["att_mid"][3 * R1H:]) for o in os_]))
            r["exit share (%)"] = cell(ms([100 * np.nanmean(o["att_exit"][3 * R1H:]) for o in os_]))
            r["excess (%)"] = cell(ms([100 * h34(o["excess"]) for o in os_]))
            if "userlat_A" in os_[0]:
                r["users' queueing at attacker (ms)"] = cell(ms([1000 * tail_mean(o["userlat_A"]) for o in os_]))
                r["users' queueing, all hops (ms)"] = cell(ms([1000 * tail_mean(o["userlat_all"]) for o in os_]))
            r["capacity (%)"] = f"{F.cap_of(os_):.2f}"
            rows.append(r)
    c1 = pd.DataFrame(rows)
    c1.to_csv(os.path.join(X.DATAD, "tab_c1_attacks.csv"), index=False)
    md += ["## C1 Attacks with fixes (5 % of capacity adversarial; shares and excess over hours 3–4; users' queueing per hop, "
           "last hour)\n", md_table(c1)]

    # ---- C2 full suite
    vers = X.c2_versions()
    eff, dyn, lng, cap, mf, gm, gd, ov, dr = [], [], [], [], [], [], [], [], []
    for v in vers:
        for lab, _ in F.SIGMAS:
            os_ = res.get(("C2", v, "eff", lab), [])
            if not os_:
                continue
            r = dict(version=LAB[v], sigma=lab, n=len(os_))
            r["excess h3–4 (%)"] = cell(ms([100 * h34(o["excess"]) for o in os_]))
            r["excess h2 (%)"] = cell(ms([100 * F.hour2(o["excess"]) for o in os_]))
            if lab == "0.67":
                r["median RTT (s)"] = cell(ms([E.lat_q(o, .5) for o in os_]))
                r["> 1 s (%)"] = cell(ms([100 * E.frac_slow(o) for o in os_]))
                r["overloaded (%)"] = cell(ms([100 * E.frac_slow(o, 25.0) for o in os_]))
                r["TV mid (%)"] = cell(ms([100 * np.nanmean(o["tv_mid"][len(o["tv_mid"]) // 2:]) for o in os_]))
                for gn in (10, 50, 200, 1000):
                    if "guess" in os_[0]:
                        gd.append(dict(version=LAB[v], n_linked=gn, guessed=cell(ms([100 * o["guess"].loc[gn, "top1"] for o in os_])),
                                       tor=f"{100 * np.mean([o['guess'].loc[gn, 'vanilla_top1'] for o in os_]):.2f}"))
                ppg = ms([np.nanmean(o["ppc_mid"]) for o in os_])
                ppm = ms([np.nanmean(o["ppc_exit"]) for o in os_])
                ov.append(dict(version=LAB[v], probes_per_guard_window=f"{ppg[0]:.0f}", probes_per_middle_window=f"{ppm[0]:.0f}",
                               KBps_per_guard=f"{ppg[0] * F.PROBE_KB / 150:.1f}", KBps_per_middle=f"{ppm[0] * F.PROBE_KB / 150:.1f}",
                               probe_share_sim_pct=cell(ms([100 * o["probe_frac"] for o in os_]))))
            eff.append(r)
        d = res.get(("C2", v, "drop"), [])
        if d:
            pre = [float(np.nanmean(o["excess"][STEP - 72:STEP])) for o in d]
            rec = [F.recovery_min(np.asarray(o["excess"]), p) for o, p in zip(d, pre)]
            rr = [x for x in rec if not np.isnan(x)]
            dyn.append({"version": LAB[v], "before (%)": cell(ms([100 * p for p in pre])),
                        "0–30 min (%)": cell(ms([100 * np.nanmean(o["excess"][STEP:STEP + 180]) for o in d])),
                        "30–60 min (%)": cell(ms([100 * np.nanmean(o["excess"][STEP + 180:STEP + 360]) for o in d])),
                        "recovery (min)": cell(ms(rr)) if rr else "–", "seeds recovered": f"{len(rr)}/{len(d)}",
                        "hourly switching (%)": cell(ms([100 * np.nanmean(o["excess"][R1H // 2:]) for o in res.get(("C2", v, "switch"), [])]))})
        for beta in (0.0, 0.2):
            os_ = res.get(("C2", v, "long", beta), [])
            if os_:
                r = dict(version=LAB[v], dishonest=beta)
                for h in (0, 3, 6, 9):
                    r[f"{h}–{h + 3} h"] = cell(ms([100 * np.nanmean(o["excess"][h * R1H:(h + 3) * R1H]) for o in os_]))
                lng.append(r)
                for o in os_:
                    dd = drift_check(o)
                    if dd:
                        dr.append(dict(version=LAB[v], run=f"12 h, β={beta}", seed=o["cfg"]["seed"], **dd))
        hon = {o["cfg"]["seed"]: o for o in res.get(("C2", v, "cap", "honest"), [])}
        for st in ["honest"] + list(X.STRAT):
            os_ = res.get(("C2", v, "cap", st), [])
            if not os_:
                continue
            r = dict(version=LAB[v], strategy=st + (" (unprojected)" if st == "extreme" and v == "ours_c1" else ""), n=len(os_))
            r["share h1–6 (%)"] = cell(ms([F.share(o, slice(R1H, None)) for o in os_]))
            r["hour 6 (%)"] = cell(ms([F.share(o, slice(5 * R1H, None)) for o in os_]))
            r["excess (%)"] = cell(ms([100 * float(np.nanmean(o["excess"][R1H:])) for o in os_]))
            r["capacity (%)"] = f"{F.cap_of(os_):.2f}"
            if st != "honest":
                th = 0.25 if v == "ours_a" else 0.0
                dec = [decompose_lemma(o, hon[o["cfg"]["seed"]], th) for o in os_ if o["cfg"]["seed"] in hon]
                if dec:
                    r["Thm 6.4 violated (seeds)"] = f"{sum(bool(np.any(x['lhs'] > x['bound'])) for x in dec)}/{len(dec)}"
                    if all("bound_lemma" in x for x in dec):
                        r["lemma-corrected bound violated (seeds)"] = f"{sum(bool(np.any(x['lhs'] > x['bound_lemma'])) for x in dec)}/{len(dec)}"
                        r["LHS / lemma-corrected bound (max over t, mean)"] = f"{np.mean([np.nanmax(x['lhs'] / x['bound_lemma']) for x in dec]):.2f}"
                        r["envelope / actual ref(A) at 6 h"] = f"{np.mean([x['env_over_ref'] for x in dec]):.2f}"
                    r["LHS/(bound+measured poisoning)"] = f"{np.mean([x['lhs'][-1] / x['bound_measured_ref'][-1] for x in dec]):.2f}"
                    r["poisoning share of LHS"] = f"{np.mean([x['poisoning'][-1] / max(x['lhs'][-1], 1) for x in dec]):.2f}"
            cap.append(r)
            for o in os_:
                dd = drift_check(o)
                if dd:
                    dr.append(dict(version=LAB[v], run=f"capture, {st}", seed=o["cfg"]["seed"], **dd))
        for n in X.CLUSTER:
            os_ = res.get(("C2", v, "mf", n), [])
            if os_:
                mf.append(dict(version=LAB[v], cluster_n=n, share=cell(ms([F.share(o, slice(3 * R1H, R4H)) for o in os_])),
                               capacity=f"{F.cap_of(os_):.2f}"))
        for nm, _ in X.GAMEC:
            os_ = res.get(("C2", v, "game", nm), [])
            if os_:
                gm.append({"attack": nm, "version": LAB[v],
                           "middle share (%)": cell(ms([100 * np.nanmean(o["att_mid"][3 * R1H:]) for o in os_])),
                           "exit share (%)": cell(ms([100 * np.nanmean(o["att_exit"][3 * R1H:]) for o in os_])),
                           "excess (%)": cell(ms([100 * h34(o["excess"]) for o in os_]))})
    for nm, df in (("tab_c2_efficiency", eff), ("tab_c2_dynamics", dyn), ("tab_c2_long", lng), ("tab_c2_capture", cap),
                   ("tab_c2_mirageflow", mf), ("tab_c2_gaming", gm), ("tab_c2_guard_discovery", gd), ("tab_c2_overhead", ov),
                   ("tab_c2_drift_per_run", dr)):
        pd.DataFrame(df).to_csv(os.path.join(X.DATAD, nm + ".csv"), index=False)
    md += ["\n## C2 Efficiency vs σ\n", md_table(pd.DataFrame(eff).fillna("")),
           "\n## C2 Capacity drop at 37 min and hourly switching\n", md_table(pd.DataFrame(dyn)),
           "\n## C2 12-hour runs, 30 % of relays change capacity hourly (excess %)\n", md_table(pd.DataFrame(lng)),
           "\n## C2 Capture by 20 % dishonest choosers (6 h), Theorem 6.4 check\n", md_table(pd.DataFrame(cap).fillna("")),
           "\n## C2 MirageFlow (attacker's share of choices, %, hours 3–4)\n", md_table(pd.DataFrame(mf)),
           "\n## C2 Dropping and selective DoS\n", md_table(pd.DataFrame(gm)),
           "\n## C2 Guard discovery (σ = 0.67, 4 h)\n", md_table(pd.DataFrame(gd)),
           "\n## C2 Overhead\n", md_table(pd.DataFrame(ov))]
    if dr:
        d = pd.DataFrame(dr)
        agg = d.groupby(["version", "run"], sort=False).agg(
            seeds=("seed", "size"), step_viol_seeds_A=("step_viol_any_A", "sum"), step_viol_frac_A=("step_viol_frac_A", "mean"),
            cum_ratio_max_A=("cum_ratio_max_A", "max"), step_viol_seeds_rand=("step_viol_any_rand", "sum"),
            cum_ratio_max_rand=("cum_ratio_max_rand", "max"), maj_fail_frac=("maj_fail_frac", "max"),
            hon_seats_min=("hon_seats_min", "min")).reset_index()
        agg.to_csv(os.path.join(X.DATAD, "tab_c2_drift.csv"), index=False)
        md += ["\n## A4 Drift-lemma check (middle position; per-step: π̄ᵗ⁺¹ ≤ max(π̄ᵗ, e^θ dᵗ); cumulative: max π̄ᵗ / "
               "max(π̄⁰, e^θ max_{s≤t} dˢ))\n", md_table(agg.round(4))]

    # ---- C3 probe load scaled
    c3 = []
    for v in vers:
        for lab in ("0", "0.67"):
            sc_ = res.get(("C3", v, lab), [])
            un = res.get(("C2", v, "eff", lab), [])
            if sc_:
                c3.append({"version": LAB[v], "sigma": lab, "excess, probe load scaled to 0.44 % (%)": cell(ms([100 * h34(o["excess"]) for o in sc_])),
                           "excess, unscaled (%)": cell(ms([100 * h34(o["excess"]) for o in un])),
                           "probe share, scaled (%)": cell(ms([100 * o["probe_frac"] for o in sc_]))})
    pd.DataFrame(c3).to_csv(os.path.join(X.DATAD, "tab_c3_probe_scaled.csv"), index=False)
    md += ["\n## C3 Probe load scaled to the real network's share\n", md_table(pd.DataFrame(c3))]

    # ---- C4 sbws with averaging
    old_e = pd.read_csv(os.path.join(common.DATA_DIR, "final", "tab_efficiency.csv"))
    s0 = pd.read_csv(os.path.join(X.DATAD, "tab_s0_guards.csv"))
    c4 = []
    for g in ("consensus guards", "own guards"):
        for lab, sg in F.SIGMAS:
            os_ = res.get(("C4", g, "eff", lab), [])
            if os_:
                old = old_e[(old_e.key == "sbws") & np.isclose(old_e.sigma.astype(float), sg)] if g == "consensus guards" else \
                    s0[(s0.key == "sbws") & (s0.metric == f"excess σ={lab}")]
                oldv = float(old.excess_pct.iloc[0]) if g == "consensus guards" else float(old.own_guards.iloc[0])
                c4.append({"guards": g, "metric": f"excess σ={lab}, h3–4", "averaged (%)": cell(ms([100 * h34(o["excess"]) for o in os_])),
                           "averaged, h2 (%)": f"{ms([100 * F.hour2(o['excess']) for o in os_])[0]:.2f}", "hourly, no averaging (%)": f"{oldv:.2f}"})
        d = res.get(("C4", g, "drop"), [])
        if d:
            c4.append({"guards": g, "metric": "30–60 min after drop", "averaged (%)": cell(ms([100 * np.nanmean(o["excess"][STEP + 180:STEP + 360]) for o in d]))})
        sw = res.get(("C4", g, "switch"), [])
        if sw:
            c4.append({"guards": g, "metric": "hourly switching", "averaged (%)": cell(ms([100 * np.nanmean(o["excess"][R1H // 2:]) for o in sw]))})
    lo = res.get(("C4", "consensus guards", "long"), [])
    if lo:
        for h in (0, 3, 6, 9):
            c4.append({"guards": "consensus guards", "metric": f"12 h, {h}–{h + 3} h",
                       "averaged (%)": cell(ms([100 * np.nanmean(o["excess"][h * R1H:(h + 3) * R1H]) for o in lo]))})
    for n in X.CLUSTER:
        os_ = res.get(("C4", "consensus guards", "mf", n), [])
        if os_:
            c4.append({"guards": "consensus guards", "metric": f"MirageFlow n={n}, attacker share",
                       "averaged (%)": cell(ms([F.share(o, slice(3 * R1H, R4H)) for o in os_]))})
    pd.DataFrame(c4).to_csv(os.path.join(X.DATAD, "tab_c4_sbws_avg.csv"), index=False)
    md += ["\n## C4 sbws with 5-day measurement averaging\n", md_table(pd.DataFrame(c4).fillna(""))]

    # ---- C5 self-report reference
    c5 = []
    for v in vers:
        for arm in ("probes", "self-report"):
            os_ = res.get(("C5", v, arm), [])
            if os_:
                c5.append({"version": LAB[v], "readings": arm,
                           "middle share (%)": cell(ms([100 * np.nanmean(o["att_mid"][3 * R1H:]) for o in os_])),
                           "exit share (%)": cell(ms([100 * np.nanmean(o["att_exit"][3 * R1H:]) for o in os_])),
                           "selections (%)": cell(ms([F.share(o, slice(3 * R1H, R4H)) for o in os_])),
                           "excess (%)": cell(ms([100 * h34(o["excess"]) for o in os_])), "capacity (%)": f"{F.cap_of(os_):.2f}"})
    pd.DataFrame(c5).to_csv(os.path.join(X.DATAD, "tab_c5_self_report.csv"), index=False)
    md += ["\n## C5 Internal buffering: probes vs self-reported utilisation (attacker reports 10 % utilisation)\n",
           md_table(pd.DataFrame(c5))]
    with open(os.path.join(X.DATAD, "TABLES.md"), "w") as f:
        f.write("\n".join(md) + "\n")
    print("\n".join(md))
    plots(res)


# ---------------------------------------------------------------------------------------------- figures
def plots(res):
    """Single-panel figures at the final size (3.15 × 1.25 in), for the fixed versions."""
    E.FIGD = os.path.join(common.FIG_DIR, "fix")
    vers = X.c2_versions()
    # attacks with fixes: middle share per attack and version
    plt, fig, ax = F.fig1()
    fig.axes[0].set_position([0.40, 0.27, 0.57, 0.61])
    names = [nm for nm, _, _ in X.C1_ATT()]
    short = {"none (fair share)": "no attack", "none (fair share), geo cap": "no attack, cap", "favour-new, worst case (first exchange)": "favour-new, 1st exch.",
             "favour-new f=0.05, lifetime timing": "favour-new f=0.05", "favour-new f=0.2, lifetime timing": "favour-new f=0.2",
             "favour-new f=0.5, lifetime timing": "favour-new f=0.5", "geo spoof +50 ms, geo cap": "geo +50 ms, cap",
             "geo spoof +50 ms, no geo cap": "geo +50 ms, no cap", "geo spoof +100 ms, geo cap": "geo +100 ms, cap",
             "geo spoof +100 ms, no geo cap": "geo +100 ms, no cap"}
    y = np.arange(len(names))
    hgt = 0.8 / len(X.V3)
    cap = None
    over = {}
    for i, v in enumerate(X.V3):
        m, h = [], []
        for nm in names:
            os_ = res.get(("C1", v, nm), [])
            cap = F.cap_of(os_) if os_ else cap
            a, b = ms([100 * np.nanmean(o["att_mid"][3 * R1H:]) for o in os_]) if os_ else (np.nan, np.nan)
            m.append(a); h.append(b)
        m = np.array(m)
        ax.barh(y + (i - 1) * hgt, np.minimum(m, 30), height=hgt, color=COLV[v], xerr=np.where(m > 30, 0, h),
                error_kw=dict(lw=0.5, capsize=0.8), label=LAB[v])
        for j, mi in enumerate(m):
            if mi > 30:
                over.setdefault(j, []).append(f"{mi:.0f}")
    for j, vals in over.items():      # one label per row: (a)/(b)/(c) values beyond the axis
        ax.text(29.5, y[j] + hgt * 1.9, " / ".join(vals) + " % →", ha="right", va="center", fontsize=5, color="#111111")
    if cap:
        ax.axvline(cap, color="#444444", lw=0.6, ls=":")
    ax.set_yticks(y, [short.get(n, n) for n in names], fontsize=5.5)
    ax.invert_yaxis()
    ax.set_xlim(0, 30)
    ax.set_xlabel("attacker's middle share (%)")
    ax.legend(loc="lower center", bbox_to_anchor=(0.35, 1.0), ncol=3, frameon=False, fontsize=5.5, handlelength=1.0,
              columnspacing=0.8)
    F.savef(fig, "fig_fix_attacks")
    # efficiency vs σ for the fixed versions, with FlashFlow/PeerFlow using their own guard weights
    s0 = pd.read_csv(os.path.join(X.DATAD, "tab_s0_guards.csv"))
    plt, fig, ax = F.fig1(legend_w=1.12)
    x = np.arange(len(F.SIGMAS))
    for k, lab in (("flashflow", "FlashFlow, own guards"), ("peerflow", "PeerFlow, own guards")):
        d = s0[(s0.key == k) & s0.metric.str.startswith("excess σ=")]
        ax.errorbar(x, d.own_guards.values, yerr=d.own_guards_ci.values, color=F.COL[k], lw=1.0, marker=F.MK[k], ms=2.6,
                    capsize=1.2, elinewidth=0.6, label=lab)
    for v in vers:
        m, h = zip(*[ms([100 * h34(o["excess"]) for o in res.get(("C2", v, "eff", lab), [])]) for lab, _ in F.SIGMAS])
        ax.errorbar(x, m, yerr=h, color=COLV[v], lw=1.7, ls=LSV[v], marker=MKV[v], ms=2.6, capsize=1.2, elinewidth=0.6,
                    label=LAB[v] + ", A1")
    ax.set_xticks(x, [s for s, _ in F.SIGMAS])
    ax.set_ylim(bottom=0)
    ax.set_xlabel("error of the consensus weights (σ)")
    ax.set_ylabel("excess cost (%)")
    F.legend_right(ax, 1.12)
    F.savef(fig, "fig_fix_efficiency")
    # 12-h runs
    plt, fig, ax = F.fig1(legend_w=1.12)
    for v in vers:
        for beta, ls in ((0.0, "-"), (0.2, ":")):
            os_ = res.get(("C2", v, "long", beta), [])
            if not os_:
                continue
            k = 180
            t = (np.arange(len(os_[0]["excess"]) // k) + 1) * k * 10 / 3600
            m = 100 * np.nanmean([np.nanmean(np.asarray(o["excess"])[:len(t) * k].reshape(-1, k), 1) for o in os_], 0)
            ax.plot(t, m, color=COLV[v], lw=1.5 if beta == 0 else 1.0, ls=ls, label=f"{LAB[v]}, β={beta:g}")
    ax.set_ylim(bottom=0)
    ax.set_xlabel("time (h), 30 % of relays change capacity hourly")
    ax.set_ylabel("excess cost (%)")
    F.legend_right(ax, 1.12)
    F.savef(fig, "fig_fix_long")


def main():
    res = F.run(X.c_cfgs(), 11)
    report(res)


if __name__ == "__main__":
    main()


# ---------------------------------------------------------------------------------------------- C6 / C8
def report_c68(out):
    from scipy.stats import ttest_rel
    s0 = F.run(X.s0_cfgs(), 11)
    c4 = F.run(X.c4_cfgs(), 11)
    md = ["# C6 / C8: efficiency with each scheme choosing guards from its own weights\n",
          "Ours: guards drawn from its middle reference averaged over a 4-h warm-up run on the same seed (the design's 30-day "
          "average in steady state), fixed for the run. FlashFlow / PeerFlow / sbws: guards from their own weights, re-drawn "
          "at every weight update (generous to them under change). Report seeds 3000–3009, mean ± 95 % CI.\n"]
    sig = ["σ=0", "σ=0.25", "σ=0.5", "σ=0.67"]
    rows = []
    for v in X.V3:
        r = {"scheme": LAB[v] + ", A1"}
        for c in sig:
            r[c + " (h3–4)"] = cell(out["C6"][(v, c)]["excess"])
        r["hourly switching"] = cell(out["C6"][(v, "switch")]["excess"])
        r["30–60 min after drop"] = cell(out["C6"][(v, "drop")]["excess"])
        r["recovery (min) [seeds]"] = f"{cell(out['C6'][(v, 'drop')]['recovery'])} [{out['C6'][(v, 'drop')]['recovered']}]"
        rows.append(r)
    for k, lab in (("flashflow", "FlashFlow"), ("peerflow", "PeerFlow"), ("sbws", "Tor (sbws), hourly")):
        r = {"scheme": lab}
        for c, (s_, _) in zip(sig, F.SIGMAS):
            r[c + " (h3–4)"] = cell(ms([100 * h34(o["excess"]) for o in s0.get(("S0", "eff", s_, k), [])]))
        r["hourly switching"] = cell(ms([100 * float(np.nanmean(o["excess"][R1H // 2:])) for o in s0.get(("S0", "switch", k), [])]))
        r["30–60 min after drop"] = cell(ms([100 * float(np.nanmean(o["excess"][STEP + 180:STEP + 360])) for o in s0.get(("S0", "drop", k), [])]))
        rows.append(r)
    r = {"scheme": "Tor (sbws), 5-day average"}
    for c, (s_, _) in zip(sig, F.SIGMAS):
        r[c + " (h3–4)"] = cell(ms([100 * h34(o["excess"]) for o in c4.get(("C4", "own guards", "eff", s_), [])]))
    r["hourly switching"] = cell(ms([100 * float(np.nanmean(o["excess"][R1H // 2:])) for o in c4.get(("C4", "own guards", "switch"), [])]))
    r["30–60 min after drop"] = cell(ms([100 * float(np.nanmean(o["excess"][STEP + 180:STEP + 360])) for o in c4.get(("C4", "own guards", "drop"), [])]))
    rows.append(r)
    main = pd.DataFrame(rows).fillna("")
    main.to_csv(os.path.join(X.DATAD, "tab_c6_main_efficiency_own_guards.csv"), index=False)
    md += ["## Main efficiency comparison: every scheme picks guards from its own weights (excess cost, %)\n", md_table(main)]

    # C8
    c8 = out["C8"]
    md += ["\n## C8 tuning (seeds 1000–1002): score = mean excess over static σ=0, σ=0.67, hourly switching, 30–60 min after drop\n"]
    tr = []
    for k, d in sorted(c8["tune_b"].items(), key=lambda kv: str(kv[0])):
        v, hl, own, sc_ = k
        tr.append({"version": LAB[v], "half-life (windows)": "last reading" if hl is None else hl, "own guards": own,
                   "probe load 0.44 %": sc_, "score": f"{X.c8_score(d):.2f}",
                   **{c: cell(d[c]["excess"]) for c in X.COND4}})
    tdf = pd.DataFrame(tr)
    tdf.to_csv(os.path.join(X.DATAD, "tab_c8_tuning.csv"), index=False)
    md += [md_table(tdf), f"\nBest half-life per version: { {LAB[v]: c8['best'][v] for v in X.V3} }; levers that helped on tuning "
           f"seeds: {[(LAB[k[0]],) + k[1:] for k in c8['helpful']]}\n"]
    ff = {c: X.summarize(s0.get(("S0", "eff", "0" if c == "σ=0" else "0.67", "flashflow"), []), c) for c in ("σ=0", "σ=0.67")}
    rr = []
    for k, d in sorted(c8["report"].items(), key=lambda kv: str(kv[0])):
        v, hl, own, sc_ = k
        r = {"scheme": LAB[v], "half-life": "last" if hl is None else hl, "own guards": own, "probes 0.44 %": sc_}
        for c in X.COND4:
            r[f"excess {c}"] = cell(d[c]["excess"])
        for c in ("σ=0", "σ=0.67"):
            if "p50" in d[c]:
                r[f"p50 {c} (s)"] = cell(d[c]["p50"])
                r[f"p90 {c} (s)"] = cell(d[c]["p90"])
                r[f"overloaded {c} (%)"] = cell(d[c]["overloaded"])
                for q in ("p50", "p90"):
                    a = d[c][f"_{q}s"]; b = ff[c][f"_{q}s"]
                    sd = sorted(set(a) & set(b))
                    t = ttest_rel([a[s] for s in sd], [b[s] for s in sd])
                    diff = np.mean([a[s] - b[s] for s in sd])
                    r[f"{q} {c} vs FlashFlow"] = f"{diff * 1000:+.0f} ms, p={t.pvalue:.3f}{' *' if t.pvalue < 0.05 else ''}"
        rr.append(r)
    r = {"scheme": "FlashFlow, own guards", "half-life": "", "own guards": True, "probes 0.44 %": ""}
    for c in X.COND4:
        key = {"σ=0": ("S0", "eff", "0", "flashflow"), "σ=0.67": ("S0", "eff", "0.67", "flashflow"),
               "switch": ("S0", "switch", "flashflow"), "drop": ("S0", "drop", "flashflow")}[c]
        r[f"excess {c}"] = cell(X.summarize(s0.get(key, []), c)["excess"])
    for c in ("σ=0", "σ=0.67"):
        r[f"p50 {c} (s)"] = cell(ff[c]["p50"]); r[f"p90 {c} (s)"] = cell(ff[c]["p90"]); r[f"overloaded {c} (%)"] = cell(ff[c]["overloaded"])
    rr.append(r)
    rdf = pd.DataFrame(rr).fillna("")
    rdf.to_csv(os.path.join(X.DATAD, "tab_c8_report.csv"), index=False)
    md += ["\n## C8 on report seeds, next to FlashFlow with own guards (paired t-test over seeds; * = significant at 95 %)\n",
           md_table(rdf)]
    with open(os.path.join(X.DATAD, "TABLES_C6_C8.md"), "w") as f:
        f.write("\n".join(md) + "\n")
    print("\n".join(md))
