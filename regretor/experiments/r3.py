"""Round 3 (D0-D7): latency-tail diagnosis, median-of-means against favour-new, budget scaling with pool size, 24-h
drift diagnosis, theory checks, the final version's full suite, users' circuits (exploratory).

Base version: "c-cp median" (results/data/overnight/n3b). Fresh cache results/cache_r3; outputs results/data/r3/,
results/figures/r3/. Every new parameter is chosen on tuning seeds 1000-1002 by a rule fixed in advance (printed when
applied); report seeds 3000-3009.

python -m regretor.experiments.r3 --item estimate
python -m regretor.experiments.r3 --item D1 --jobs 11
"""
import argparse
import json
import os
import pickle

import numpy as np
import pandas as pd

from . import common
from . import eval as E
from . import final as F
from . import fix as X
from . import overnight as O

common.CACHE = os.path.join(common.RESULTS, "cache_r3")
O.common.CACHE = common.CACHE
OUT = os.path.join(common.DATA_DIR, "r3")
FIGD = os.path.join(common.FIG_DIR, "r3")
TUNE, SEEDS = X.TUNE, X.SEEDS
SC = F.SC
R1H, R2H, R4H, R6H, R12H = F.R1H, F.R2H, F.R4H, F.R6H, F.R12H
R3H, R24H = 3 * R1H, 24 * R1H
STEP = F.STEP
ms = F.ms
ADV_CAP = F.ADV_CAP
STATE = os.path.join(OUT, "choices.json")
CACHE_FIX = os.path.join(common.RESULTS, "cache_fix")

BASE = ("ours_c1", {"probe_timing": "lifetime", "committee_probe": True, "cp_budget": 1000, "committee_size": 100,
                    "ref_theta_guard": 0.25, "ref_theta_middle": 0.25, "aggregate_rule": "median", "ref_period": 15,
                    "loss": "logutil", "eta": 1.0})
LATE = {"metrics": {"lat_hist_from": R3H}}         # RTT histogram of hours 3-4 (in addition to the whole run)
JOINT = {"metrics": {"joint_opt": True}}           # excess against the joint optimum (guard, middle, exit all optimised)
# start of the 'late' window per condition: static hours 3-4; switching from 30 min; drop from 30 min after the drop

def late_from(c):
    if c.startswith("σ") or c == "static":
        return R3H
    return R1H // 2 if c == "switch" else STEP + 180


def win(c):
    if c.startswith("σ") or c == "static":
        return slice(R3H, R4H)
    return slice(R1H // 2, None) if c == "switch" else slice(STEP + 180, STEP + 360)
N654 = 654


def save(name, df):
    os.makedirs(OUT, exist_ok=True)
    df.to_csv(os.path.join(OUT, name + ".csv"), index=False)


def state():
    return json.load(open(STATE)) if os.path.exists(STATE) else {}


def set_state(**kw):
    s = state()
    s.update(kw)
    os.makedirs(OUT, exist_ok=True)
    json.dump(s, open(STATE, "w"), indent=1, default=str)


def cell(v, d=2):
    if v is None or (isinstance(v, tuple) and np.isnan(v[0])):
        return "–"
    if isinstance(v, tuple):
        return f"{v[0]:.{d}f} ± {v[1]:.{d}f}" if not np.isnan(v[1]) else f"{v[0]:.{d}f}"
    return f"{v:.{d}f}"


def md_table(df):
    cols = list(df.columns)
    out = ["| " + " | ".join(map(str, cols)) + " |", "|" + "---|" * len(cols)]
    for _, r in df.iterrows():
        out.append("| " + " | ".join(str(r[c]) for c in cols) + " |")
    return "\n".join(out) + "\n"


# ---------------------------------------------------------------------------------------------- reducer
_reduce1 = F._reduce          # fix.reduce_fix (installed by importing fix)


def reduce_r3(path):
    r = _reduce1(path)
    if "error" in r:
        return r
    with open(path, "rb") as f:
        o = pickle.load(f)
    if "lat_hist_late" in o:
        r["lat_hist_late"] = o["lat_hist_late"]
    if "excess_joint" in o:
        r["excess_joint"] = np.asarray(o["excess_joint"], np.float32)
        r["over_frac_late"] = np.asarray(o["over_frac_late"], np.float32)
    wl = (o.get("scheme_stats") or {}).get("wlog") or []
    if wl:
        if "load_log" in wl[-1]:
            r["load_log"] = wl[-1]["load_log"]
        if "pos_excess" in wl[0]:
            for k in ("pos_excess", "pos_mid", "pos_exit", "pos_dummy", "tv_opt_pool", "tv_opt_mid", "tv_opt_exit", "psi_real"):
                r[k] = np.array([w.get(k, np.nan) for w in wl], float)
        for pos in ("mid", "exit"):
            ps = [w[f"psi_{pos}"] for w in wl if f"psi_{pos}" in w]
            if ps:
                r[f"psi_{pos}"] = np.array(ps, float)
        for pos in ("mid", "exit"):
            if f"implied_{pos}" in wl[-1]:
                r[f"implied_{pos}"] = wl[-1][f"implied_{pos}"]
        for g in ("g1_avg", "g2_avg"):
            if g in wl[-1]:
                r[g] = np.asarray(wl[-1][g], float)
        if "cp_arrived_mid" in wl[-1]:
            r["cp_arrived"] = float(wl[-1]["cp_arrived_mid"])
    if "A" in o and o["A"].any() and "cap_share" not in r:
        r["cap_share"] = float(o["c0"][o["A"]].sum() / o["c0"].sum())
    return r


F._reduce = reduce_r3


# ---------------------------------------------------------------------------------------------- latency helpers
def lat_q(h, q):
    from ..metrics import hist_quantile
    return hist_quantile(h, q)


def frac_over(h, thr=25.0):
    from ..metrics import LAT_EDGES
    i = np.searchsorted(LAT_EDGES[1:], thr)
    return float(h[i:].sum() / max(h.sum(), 1))


def rtt_summary(os_, late=True):
    """p50/p90 RTT (s) and the share of circuits with RTT > 25 s (backlogged), whole run and hours 3-4."""
    r = {}
    for tag, key in (("whole", "lat_hist"), ("h3-4", "lat_hist_late")):
        hs = [o[key] for o in os_ if o.get(key) is not None]
        if not hs:
            continue
        r[f"p50 {tag}"] = ms([lat_q(h, .5) for h in hs])
        r[f"p90 {tag}"] = ms([lat_q(h, .9) for h in hs])
        r[f"overloaded {tag}"] = ms([100 * frac_over(h) for h in hs])
        r[f"_p50 {tag}"] = {o["cfg"]["seed"]: lat_q(o[key], .5) for o in os_}
        r[f"_p90 {tag}"] = {o["cfg"]["seed"]: lat_q(o[key], .9) for o in os_}
        r[f"_over {tag}"] = {o["cfg"]["seed"]: 100 * frac_over(o[key]) for o in os_}
    return r


def paired(a, b):
    from scipy.stats import ttest_rel
    s = sorted(set(a) & set(b))
    if len(s) < 2:
        return np.nan, np.nan
    d = [a[k] - b[k] for k in s]
    if np.allclose(d, 0):
        return 0.0, 1.0
    return float(np.mean(d)), float(ttest_rel([a[k] for k in s], [b[k] for k in s]).pvalue)


# ---------------------------------------------------------------------------------------------- own guards
SIG = {"σ=0": 0.0, "σ=0.25": 0.25, "σ=0.5": 0.5, "σ=0.67": 0.67, "switch": 0.67, "drop": 0.67}
GUARD_EMU = {"i": "whole 4-h warm-up average", "ii": "last hour of the 4-h warm-up", "iii": "last 4 h of a 12-h warm-up"}


def warm_cfg(sc, ov, sg, sd, emu):
    rounds, frm = {"i": (R4H, 0), "ii": (R4H, R3H), "iii": (R12H, 8 * R1H)}[emu]
    o = dict(ov, ref_avg_log=True)
    if frm:
        o["ref_avg_from"] = frm
    return F.build(SC, E.base(rounds, latency=False), {"directory": {"mismatch_sigma": sg}}, {"ours": o}, seed=sd, scheme=sc)


def cond_cfg(sc, ov, c, sd, extra=(), joint=False):
    if joint:
        lt = {"metrics": {"lat_hist_from": late_from(c), "joint_opt": True}}
        if c.startswith("σ"):
            return F.build(SC, E.base(R4H, latency=True), {"directory": {"mismatch_sigma": SIG[c]}}, lt, *extra, {"ours": ov}, seed=sd, scheme=sc)
        ex = F.SWITCH if c == "switch" else F.STEPC
        return F.build(SC, E.base(R2H, latency=True), ex, F.S067, lt, *extra, {"ours": ov}, seed=sd, scheme=sc)
    if c.startswith("σ"):
        return F.build(SC, E.base(R4H, latency=True), {"directory": {"mismatch_sigma": SIG[c]}}, LATE, *extra, {"ours": ov}, seed=sd, scheme=sc)
    ex = F.SWITCH if c == "switch" else F.STEPC
    return F.build(SC, E.base(R2H, latency=False), ex, F.S067, *extra, {"ours": ov}, seed=sd, scheme=sc)


def own_runs(tag, items, seeds, jobs, conds, joint=False, gkey="ref_mid_avg"):
    """items: [(label, sc, ov, emu)] -> configs with guards from the warm-up's averaged middle reference (gkey: or the
    g1 / g2 averages)."""
    wcf = [((tag, "warm", lab, SIG[c], emu), warm_cfg(sc, ov, SIG[c], sd, emu)) for lab, sc, ov, emu in items
           for c in sorted(set(conds), key=str) for sd in seeds]
    wcf = list({common._key(c): (k, c) for k, c in wcf}.values())
    wres = F.run(wcf, jobs)
    gw = {}
    for (_, _, lab, sg, emu), os_ in wres.items():
        for o in os_:
            gw[(lab, sg, emu, o["cfg"]["seed"])] = X.gw_list(o[gkey])
    out = []
    for lab, sc, ov, emu in items:
        for c in conds:
            for sd in seeds:
                o = dict(ov, guard_weights=gw[(lab, SIG[c], emu, sd)])
                out.append(((tag, lab, c), cond_cfg(sc, o, c, sd, joint=joint)))
    return out


def ff_cfgs(tag, conds, seeds, scheme="flashflow", joint=False):
    if joint:
        out = []
        for c in conds:
            lt = {"metrics": {"lat_hist_from": late_from(c), "joint_opt": True}}
            for sd in seeds:
                if c.startswith("σ"):
                    cf = F.build(SC, E.base(R4H, latency=True), {"directory": {"mismatch_sigma": SIG[c]}}, lt, X.OWN, seed=sd, scheme=scheme)
                else:
                    cf = F.build(SC, E.base(R2H, latency=True), F.SWITCH if c == "switch" else F.STEPC, F.S067, lt, X.OWN, seed=sd, scheme=scheme)
                out.append(((tag, scheme, c), cf))
        return out
    return [((tag, scheme, c), F.build(SC, E.base(R4H, latency=True), {"directory": {"mismatch_sigma": SIG[c]}}, LATE, X.OWN,
                                       seed=sd, scheme=scheme)) if c.startswith("σ") else
            ((tag, scheme, c), F.build(SC, E.base(R2H, latency=False), F.SWITCH if c == "switch" else F.STEPC, F.S067, X.OWN,
                                       seed=sd, scheme=scheme))
            for c in conds for sd in seeds]


def summ(os_, c):
    if not os_:
        return {}
    r = {}
    if c.startswith("σ"):
        r["excess"] = ms([100 * F.h34(o["excess"]) for o in os_])
        r.update(rtt_summary(os_))
    elif c == "switch":
        r["excess"] = ms([100 * float(np.nanmean(o["excess"][R1H // 2:])) for o in os_])
    else:
        r.update(X.summarize(os_, "drop"))
    if "excess_joint" in os_[0]:
        w = win(c)
        r["excess_j"] = ms([100 * float(np.nanmean(o["excess_joint"][w])) for o in os_])
        r["_seeds_j"] = {o["cfg"]["seed"]: 100 * float(np.nanmean(o["excess_joint"][w])) for o in os_}
        r["over_relays"] = ms([float(np.sum(o["over_frac_late"] >= 0.25)) for o in os_])
        r["_over_relays"] = {o["cfg"]["seed"]: float(np.sum(o["over_frac_late"] >= 0.25)) for o in os_}
        if not c.startswith("σ"):
            r.update(rtt_summary(os_))
    r["_seeds"] = {o["cfg"]["seed"]: 100 * (F.h34(o["excess"]) if c.startswith("σ") else
                                          float(np.nanmean(o["excess"][R1H // 2:] if c == "switch" else o["excess"][STEP + 180:STEP + 360])))
                   for o in os_}
    return r


# ---------------------------------------------------------------------------------------------- D0 non-regression
def d0_check(jobs):
    """Re-run cached configs from earlier rounds with the current code (defaults and every earlier opt-in) and compare
    the outputs bit for bit."""
    import glob
    import tempfile
    picks = []
    for cdir, want in ((os.path.join(common.RESULTS, "cache_overnight"), 4), (CACHE_FIX, 4), (os.path.join(common.RESULTS, "cache_final"), 3)):
        fs = sorted(glob.glob(os.path.join(cdir, "*.pkl")))
        seen = set()
        for f in fs:
            if len(picks) and sum(1 for p in picks if p[0] == cdir) >= want:
                break
            try:
                o = pickle.load(open(f, "rb"))
            except Exception:
                continue
            c = o.get("cfg")
            if not c or "error" in o or c["time"]["rounds"] > R4H or "version_params" not in c and c.get("scheme", "").startswith("ours_"):
                continue
            kind = (c["scheme"], (c.get("ours") or {}).get("committee_probe"), (c.get("ours") or {}).get("aggregate_rule"),
                    (c.get("ours") or {}).get("loss"), c["metrics"]["latency"])
            if kind in seen:
                continue
            seen.add(kind)
            picks.append((cdir, f, c, kind))
    print(f"D0: {len(picks)} cached configs to re-run")
    from multiprocessing import get_context
    with get_context("fork").Pool(jobs) as pool:
        outs = pool.map(_rerun, [c for _, _, c, _ in picks])
    rows = []
    for (cdir, f, c, kind), new in zip(picks, outs):
        old = pickle.load(open(f, "rb"))
        same = all(np.array_equal(np.asarray(old[k]), np.asarray(new[k]), equal_nan=True) for k in ("excess", "att_mid", "lat_hist", "probe")
                   if k in old and k in new)
        rows.append({"cache": os.path.basename(cdir), "scheme": kind[0], "committee_probe": kind[1], "aggregate": kind[2],
                     "loss": kind[3], "latency": kind[4], "identical": same})
    df = pd.DataFrame(rows)
    save("tab_d0_nonregression", df)
    print(df.to_string(index=False))
    return bool(df.identical.all())


def _rerun(cfg):
    from ..sim import run_config
    o = run_config(cfg)
    return {k: o[k] for k in ("excess", "att_mid", "lat_hist", "probe") if k in o}


# ---------------------------------------------------------------------------------------------- D1
def d1_items(ov=None):
    sc, base = BASE
    ov = ov or base
    log = dict(ov, load_log_from=R3H)
    return [(f"({e}) {GUARD_EMU[e]}", sc, log, e) for e in ("i", "ii", "iii")] + \
           [(f"({e}) + ρ̂>1, T={T:g} s", sc, dict(log, rho_over=T), e) for e in ("i", "iii") for T in (10.0, 150.0)]


def overloaded_relays(o, thr=0.25):
    """Relays with ρ > 1 in at least thr of the rounds of hours 3-4, with their mean load split by position."""
    L = o.get("load_log")
    if L is None:
        return pd.DataFrame()
    c = L["c"]
    sel = np.flatnonzero(L["over"] >= thr)
    rows = []
    wg = L["gw"] if L["gw"] is not None else L["wg"]
    wg = wg / wg.sum()
    for u in sel:
        tot = L["gl"][u] + L["ml"][u] + L["el"][u] + L["bg"][u] + L["dummy"][u]
        rows.append({"relay": int(u), "frac rounds ρ>1": L["over"][u], "mean ρ": L["rho"][u], "mean queueing (s)": L["qd"][u],
                     "guard load / c": L["gl"][u] / c[u], "middle load / c": L["ml"][u] / c[u], "exit load / c": L["el"][u] / c[u],
                     "background / c": L["bg"][u] / c[u], "probes / c": L["dummy"][u] / c[u],
                     "guard share of load": L["gl"][u] / tot, "guard weight / capacity share": wg[u] / (c[u] / c.sum()),
                     "middle ref / capacity share": L["ref_mid"][u] / (c[u] / c.sum())})
    return pd.DataFrame(rows)


def d1_run(jobs):
    conds = ["σ=0.67"]
    items = d1_items()
    groups = own_runs("D1", items, SEEDS, jobs, conds) + ff_cfgs("D1ff", conds, SEEDS)
    res = F.run(groups, jobs)
    rows = []
    ff = res.get(("D1ff", "flashflow", "σ=0.67"), [])
    S = {lab: summ(res.get(("D1", lab, "σ=0.67"), []), "σ=0.67") for lab, *_ in items}
    S["FlashFlow, own guards"] = summ(ff, "σ=0.67")
    for lab, s in S.items():
        r = {"guard weights / variant": lab, "excess σ=0.67 (%)": cell(s.get("excess"))}
        for tag in ("whole", "h3-4"):
            for q in ("p50", "p90"):
                r[f"{q} {tag} (s)"] = cell(s.get(f"{q} {tag}"), 2)
            r[f"overloaded {tag} (%)"] = cell(s.get(f"overloaded {tag}"))
        if lab != "FlashFlow, own guards":
            for tag in ("whole", "h3-4"):
                d, p = paired(s.get(f"_p90 {tag}", {}), S["FlashFlow, own guards"].get(f"_p90 {tag}", {}))
                r[f"p90 {tag} vs FlashFlow"] = f"{1000 * d:+.0f} ms, p = {p:.3f}"
                d, p = paired(s.get(f"_over {tag}", {}), S["FlashFlow, own guards"].get(f"_over {tag}", {}))
                r[f"overloaded {tag} vs FlashFlow"] = f"{d:+.2f} pp, p = {p:.3f}"
        rows.append(r)
    df = pd.DataFrame(rows)
    save("tab_d1_tail", df)
    # overloaded relays, split by position (hours 3-4)
    ol = []
    for lab, *_ in items[:3]:
        for o in res.get(("D1", lab, "σ=0.67"), []):
            t = overloaded_relays(o)
            if len(t):
                t.insert(0, "seed", o["cfg"]["seed"])
                t.insert(0, "guard weights", lab)
                ol.append(t)
    old = pd.concat(ol) if ol else pd.DataFrame()
    save("tab_d1_overloaded_relays", old)
    agg = pd.DataFrame()
    if len(old):
        agg = old.groupby("guard weights", sort=False).agg(
            overloaded_relays_per_seed=("relay", lambda x: len(x) / len(SEEDS)),
            guard_load_over_c=("guard load / c", "mean"), middle_load_over_c=("middle load / c", "mean"),
            exit_load_over_c=("exit load / c", "mean"), background_over_c=("background / c", "mean"),
            probes_over_c=("probes / c", "mean"), guard_share_of_load=("guard share of load", "mean"),
            guard_weight_over_capacity_share=("guard weight / capacity share", "median"),
            middle_ref_over_capacity_share=("middle ref / capacity share", "median")).reset_index()
    save("tab_d1_overloaded_split", agg)
    md = ["# D1: latency-tail diagnosis (σ = 0.67, own guards, seeds 3000–3009)\n",
          "Overloaded = share of circuits whose RTT exceeds 25 s (backlogged). 'whole' = the whole 4-h run, as in N3; "
          "'h3-4' = hours 3–4 (the headline window). Paired t-tests against FlashFlow (own guards).\n",
          md_table(df), "\n## Relays with ρ > 1 in ≥ 25 % of the rounds of hours 3–4, mean load split by position (per capacity)\n",
          md_table(agg.round(3)) if len(agg) else "none\n"]
    open(os.path.join(OUT, "D1_REPORT.md"), "w").write("\n".join(md))
    print("\n".join(md))


# ---------------------------------------------------------------------------------------------- D2
FAV = (0.2, 0.5, 0.8)
D2K = (1, 2, 4, 8)
D2FLOOR = (0.02, 0.1, 0.2)


def d2_cond(kind):
    adv = lambda a: {"adversary": a}
    if kind.startswith("favour"):
        f = float(kind.split("=")[1])
        return R4H, [F.S067, adv({"kind": "favor_new", "frac": 0.05, "favor_f": f})]
    return {"static": (R4H, [F.S067]), "drop": (R2H, [F.S067, F.STEPC]),
            "geo": (R4H, [F.S067, adv({"kind": "passive", "frac": 0.05, "geo_spoof_ms": 50.0})]),
            "none": (R4H, [F.S067, adv({"kind": "passive", "frac": 0.05})])}[kind]


D2KINDS = ["static", "drop", "geo", "none"] + [f"favour f={f:g}" for f in FAV]


def d2_cfg(sc, ov, kind, sd, joint=False):
    r, ex = d2_cond(kind)
    if joint and kind in ("static", "drop"):
        c = "σ=0.67" if kind == "static" else "drop"
        return F.build(SC, E.base(r, latency=True), *ex, {"metrics": {"lat_hist_from": late_from(c), "joint_opt": True}}, {"ours": ov},
                       seed=sd, scheme=sc)
    return F.build(SC, E.base(r, latency=False), *ex, {"ours": ov}, seed=sd, scheme=sc)


def d2_arms():
    sc, base = BASE
    arms = [("c-cp median (base)", (sc, base))]
    for k in D2K:
        for fl in D2FLOOR:
            arms.append((f"k={k}, ρ̂ floor={fl:g}", (sc, dict(base, mom_k=k, rho_floor=fl))))
    return arms


def overhead(K, B, k=1):
    ao = O.analytic_overhead(K, B)
    for key in ("network_share_pct", "total_MBps", "KBps_sent_per_member_mid", "KBps_sent_per_member_exit",
                "KBps_received_per_relay_mean", "KBps_received_per_relay_max", "probes_per_member_mid", "probes_per_member_exit"):
        ao[key] = round(ao[key] * k, 4)
    return ao


def d2_metrics(res, nm):
    g = lambda k: res.get(("D2", nm, k), [])
    m = {"static": ms([100 * F.h34(o["excess"]) for o in g("static")]),
         "drop": ms([100 * float(np.nanmean(o["excess"][STEP + 180:STEP + 360])) for o in g("drop")]),
         "probe_share": ms([100 * o["probe_frac"] for o in g("static")])}
    if g("static") and "excess_joint" in g("static")[0]:
        m["static_j"] = ms([100 * float(np.nanmean(o["excess_joint"][R3H:R4H])) for o in g("static")])
        m["drop_j"] = ms([100 * float(np.nanmean(o["excess_joint"][STEP + 180:STEP + 360])) for o in g("drop")])
        st = rtt_summary(g("static"))
        m["p90"] = st.get("p90 h3-4"); m["over"] = st.get("overloaded h3-4")
        m["over_relays"] = ms([float(np.sum(o["over_frac_late"] >= 0.25)) for o in g("static")])
    for k in ["geo", "none"] + [f"favour f={f:g}" for f in FAV]:
        os_ = g(k)
        m[k + " mid"] = ms([100 * float(np.nanmean(o["att_mid"][3 * R1H:])) for o in os_])
        m[k + " exit"] = ms([100 * float(np.nanmean(o["att_exit"][3 * R1H:])) for o in os_])
        m[k + " excess"] = ms([100 * F.h34(o["excess"]) for o in os_])
        m["cap"] = F.cap_of(os_) if os_ else m.get("cap", np.nan)
    return m


D2_RULE = ("hold: for every f in {0.2, 0.5, 0.8}, the attacker's mean middle AND exit share (hours 3-4) <= 1.2 x its "
           "capacity share; cost: static and 30-60-min-after-drop excess each <= base + 0.2 pp; among settings meeting "
           "both, the cheapest (lowest k, i.e. probe load), then the lowest mean of static and drop excess. If none holds "
           "the attacker, the setting with the lowest worst-case attacker share among those meeting the cost limit "
           "(reported as a contradiction).")


def d2_run(jobs):
    arms = d2_arms()
    res = F.run([(("D2", nm, k), d2_cfg(sc, ov, k, sd)) for nm, (sc, ov) in arms for k in D2KINDS for sd in TUNE], jobs)
    M = {nm: d2_metrics(res, nm) for nm, _ in arms}
    base = M["c-cp median (base)"]
    rows = []
    for nm, (sc, ov) in arms:
        m = M[nm]
        cap = m["cap"]
        worst = max(max(m[f"favour f={f:g} mid"][0], m[f"favour f={f:g} exit"][0]) for f in FAV)
        hold = worst <= 1.2 * cap
        cost_ok = (m["static"][0] <= base["static"][0] + 0.2) and (m["drop"][0] <= base["drop"][0] + 0.2)
        k = ov.get("mom_k", 1)
        ao = overhead(100, 1000, k)
        r = {"setting": nm, "k": k, "ρ̂ floor": ov.get("rho_floor", 0.02), "static σ=0.67 (%)": cell(m["static"]), "drop 30–60 (%)": cell(m["drop"])}
        for f in FAV:
            r[f"favour f={f:g} mid/exit (%)"] = f"{m[f'favour f={f:g} mid'][0]:.2f} / {m[f'favour f={f:g} exit'][0]:.2f}"
        r["geo +50 ms mid/exit (%)"] = f"{m['geo mid'][0]:.2f} / {m['geo exit'][0]:.2f}"
        r["no attack mid/exit (%)"] = f"{m['none mid'][0]:.2f} / {m['none exit'][0]:.2f}"
        r["attacker capacity (%)"] = f"{cap:.2f}"
        r["worst favour share (%)"] = round(worst, 2)
        r["holds"] = hold
        r["cost ok"] = cost_ok
        r["probe share sim (%)"] = cell(m["probe_share"], 3)
        r["probe share real (%)"] = ao["network_share_pct"]
        r["_score"] = (m["static"][0] + m["drop"][0]) / 2
        rows.append(r)
    df = pd.DataFrame(rows)
    cand = df[(df.setting != "c-cp median (base)") & df.holds & df["cost ok"]].sort_values(["k", "_score"])
    contradiction = ""
    if len(cand):
        best = cand.iloc[0].setting
    else:
        c2 = df[(df.setting != "c-cp median (base)") & df["cost ok"]].sort_values(["worst favour share (%)", "k"])
        if not len(c2):
            c2 = df[df.setting != "c-cp median (base)"].sort_values(["worst favour share (%)", "k"])
        best = c2.iloc[0].setting
        contradiction = "NO setting holds the attacker at its capacity share for every f within the cost limit; fallback rule applied."
    spec = dict(arms)[best]
    print("D2 rule:", D2_RULE)
    print("D2 choice:", best, contradiction)
    save("tab_d2_mom", df.drop(columns=["_score"]))
    set_state(d2_best=best, d2_spec=list(spec), d2_rule=D2_RULE, d2_contradiction=contradiction)
    md = ["# D2: median-of-means against favour-new (tuning seeds 1000–1002, consensus guards as in N1/N2)\n",
          f"Rule (fixed before the run): {D2_RULE}\n", f"**Choice: {best}.** {contradiction}\n",
          "Each member takes k probe slots per relay per window (each with the B_c = 1000 allocation q(u)), averages the "
          "raw geo-corrected residuals of the readings that arrive, and forms ρ̂ and its log from the average. "
          "Probe load grows linearly in k.\n", md_table(df.drop(columns=["_score"]))]
    open(os.path.join(OUT, "D2_REPORT.md"), "w").write("\n".join(md))
    print("\n".join(md))


def d2_spec():
    st = state()
    if "d2_spec" in st:
        return tuple(st["d2_spec"])
    raise SystemExit("run D2 first")


# ---------------------------------------------------------------------------------------------- D3
def bc_for(n):
    return int(round(1000 * n / N654))


D3_SIZES, D3_SEEDS = (1500, 3000), (3000, 3001, 3002)


def d3_arms(n):
    sc, ov = d2_spec()
    return [("Final setting, B_c = 1000", sc, dict(ov, cp_budget=1000)), (f"Final setting, B_c = {bc_for(n)} (∝ pool)", sc, dict(ov, cp_budget=bc_for(n)))]


def d3_run(jobs):
    """Scaling with own guards for every scheme (Ours: (iii) emulation at that size), joint-optimum excess and tails."""
    warm = []
    for n in D3_SIZES:
        scale, sov = O.scale_ov(n)
        for nm, sc, ov in d3_arms(n):
            for sd in D3_SEEDS:
                warm.append((("D3w", n, nm), F.build(scale, E.base(R12H, latency=False), sov, F.S067,
                                                     {"ours": dict(ov, ref_avg_log=True, ref_avg_from=8 * R1H)}, seed=sd, scheme=sc)))
    wres = F.run(warm, jobs)
    gw = {(k[1], k[2], o["cfg"]["seed"]): X.gw_list(o["ref_mid_avg"]) for k, os_ in wres.items() for o in os_}
    out = []
    for n in D3_SIZES:
        scale, sov = O.scale_ov(n)
        arms = [(nm, sc, lambda sd, ov=ov, nm=nm: {"ours": dict(ov, guard_weights=gw[(n, nm, sd)])}, {}) for nm, sc, ov in d3_arms(n)]
        arms.append(("FlashFlow, own guards", "flashflow", lambda sd: {}, X.OWN))
        for nm, s_, o, extra in arms:
            for sd in D3_SEEDS:
                out.append((("D3", n, nm, "σ=0.67"), F.build(scale, E.base(R4H, latency=True), sov, F.S067, {"metrics": {"lat_hist_from": R3H, "joint_opt": True}},
                                                         o(sd), extra, seed=sd, scheme=s_)))
                out.append((("D3", n, nm, "drop"), F.build(scale, E.base(R2H, latency=True), sov, F.S067, F.STEPC,
                                                       {"metrics": {"lat_hist_from": STEP + 180, "joint_opt": True}}, o(sd), extra, seed=sd, scheme=s_)))
    res = F.run(out, jobs)
    sc, ov = d2_spec()
    k = ov.get("mom_k", 1)
    rows = []
    for n in D3_SIZES:
        for nm in [a[0] for a in d3_arms(n)] + ["FlashFlow, own guards"]:
            for c in ("σ=0.67", "drop"):
                x = summ(res.get(("D3", n, nm, c), []), c)
                if not x:
                    continue
                rows.append({"relays": n, "scheme": nm, "condition": "static σ=0.67" if c != "drop" else "30–60 min after drop",
                             "excess, joint optimum (%)": cell(x.get("excess_j")), "p90 RTT, late (s)": cell(x.get("p90 h3-4")),
                             "RTT > 25 s, late (%)": cell(x.get("overloaded h3-4")), "overloaded relays / seed": cell(x.get("over_relays"), 1),
                             "excess, current metric (%)": cell(x.get("excess")), "recovered": x.get("recovered", "")})
    df = pd.DataFrame(rows)
    save("tab_d3_scaling", df)
    ao = pd.DataFrame([dict(setting=f"9,357 relays, B_c = {bc_for(9357)} (∝ pool), k = {k}", **overhead(100, bc_for(9357), k)),
                       dict(setting=f"B_c = 1000, k = {k}", **overhead(100, 1000, k)),
                       dict(setting="c-cp median (B_c = 1000, k = 1)", **overhead(100, 1000, 1))])
    save("tab_d3_overhead", ao)
    md = ["# D3: B_c proportional to pool size (seeds 3000–3002, own guards for every scheme)\n",
          f"B_c = 1000 × n / 654 (c = 1000/654 ≈ 1.53 per relay; the exit pool scales in proportion), with the D2 setting "
          f"({state()['d2_best']}). Ours' guards: emulation (iii) at each size. Excess against the joint optimum first, the current "
          "metric second; 'late' = hours 3–4 (static) or from 30 min after the drop.\n",
          md_table(df), "\n## Analytic real-network overhead (2026-10-02 consensus; at 9,357 relays the B_c ∝ pool rule gives "
          f"B_c = {bc_for(9357)})\n", md_table(ao)]
    open(os.path.join(OUT, "D3_REPORT.md"), "w").write("\n".join(md))
    print("\n".join(md))


# ---------------------------------------------------------------------------------------------- D4
D4_ARMS = [("SWITCH, guards never expire", F.SWITCH, None), ("SWITCH, guards rotate every 4 h", F.SWITCH, 4 * R1H),
           ("SWITCH, guards rotate every 1 h", F.SWITCH, R1H), ("static capacity, guards never expire", {}, None)]


def d4_cfgs():
    sc, ov = BASE
    out = []
    for nm, cap, life in D4_ARMS:
        cl = {"clients": {"guard_lifetime_rounds": life}} if life else {}
        for sd in range(3000, 3005):
            out.append((("D4", nm), F.build(SC, E.base(R24H, latency=False), cap, F.S067, cl, JOINT, {"ours": dict(ov, pos_log=True)}, seed=sd, scheme=sc)))
    for nm, cap, life in D4_ARMS[:2]:
        cl = {"clients": {"guard_lifetime_rounds": life}} if life else {}
        for sd in range(3000, 3005):
            out.append((("D4ff", nm), F.build(SC, E.base(R24H, latency=False), cap, F.S067, cl, JOINT, X.OWN, seed=sd, scheme="flashflow")))
    return out


def d4_run(jobs):
    res = F.run(d4_cfgs(), jobs)
    rows, srows = [], []
    for tag in ("D4", "D4ff"):
        for nm, *_ in D4_ARMS:
            os_ = res.get((tag, nm), [])
            if not os_:
                continue
            lab = ("c-cp median, " if tag == "D4" else "FlashFlow (own guards), ") + nm
            for met, key in (("joint optimum", "excess_joint"), ("current metric", "excess")):
                r = {"run": lab, "metric": met}
                for h in range(0, 24, 3):
                    r[f"{h}–{h + 3} h"] = cell(ms([100 * np.nanmean(o[key][h * R1H:(h + 3) * R1H]) for o in os_]))
                rows.append(r)
            if tag == "D4":
                W = R1H // 15        # windows per hour
                for h0, h1 in ((0, 3), (3, 6), (9, 12), (21, 24)):
                    sl = slice(h0 * W, h1 * W)
                    srows.append({"run": nm, "hours": f"{h0}–{h1}",
                                  "excess (window avg, %)": cell(ms([100 * np.nanmean(o["pos_excess"][sl]) for o in os_])),
                                  "middle: water-fill middles (%)": cell(ms([100 * np.nanmean(o["pos_mid"][sl]) for o in os_])),
                                  "exit: water-fill exits (%)": cell(ms([100 * np.nanmean(o["pos_exit"][sl]) for o in os_])),
                                  "probe load (%)": cell(ms([100 * np.nanmean(o["pos_dummy"][sl]) for o in os_])),
                                  "TV(middle ref, optimum)": cell(ms([np.nanmean(o["tv_opt_mid"][sl]) for o in os_]), 3),
                                  "TV(exit ref, optimum)": cell(ms([np.nanmean(o["tv_opt_exit"][sl]) for o in os_]), 3),
                                  "TV(pool load, optimum)": cell(ms([np.nanmean(o["tv_opt_pool"][sl]) for o in os_]), 3)})
    df, sp = pd.DataFrame(rows), pd.DataFrame(srows)
    save("tab_d4_24h", df)
    save("tab_d4_split", sp)
    md = ["# D4: 24-h drift diagnosis (c-cp median, σ = 0.67, seeds 3000–3004; no fix)\n",
          "Excess by 3-h block (%), against the joint optimum (guard, middle, exit all optimised) and the current metric "
          "(optimum given guard load):\n", md_table(df),
          "\n## Excess split by position and distance to the optimum (window averages)\n",
          "'middle' = cost removed by water-filling the middle load given the actual guard, exit and probe loads (over F*); "
          "'exit' likewise for exits; the two are counterfactuals and need not add up to the total.\n", md_table(sp)]
    open(os.path.join(OUT, "D4_REPORT.md"), "w").write("\n".join(md))
    print("\n".join(md))
    return res


def d4x_run(jobs):
    """D4 diagnostic (not a fix): is the 24-h drift a starvation trap? Per relay at hours 21-24: middle reference share vs
    the water-filling optimum's middle share; and the same runs with q_min raised 10x (0.02)."""
    from ..waterfill import optimum
    sc, ov = BASE
    arms = [("c-cp median", ov), ("c-cp median, q_min = 0.02", dict(ov, q_min=0.02))]
    cf = [(("D4x", nm), F.build(SC, E.base(R24H, latency=False), F.SWITCH, F.S067, JOINT, {"ours": dict(o, pos_log=True, load_log_from=21 * R1H)},
                                seed=sd, scheme=sc)) for nm, o in arms for sd in (3000, 3001, 3002)]
    res = F.run(cf, jobs)
    rows = []
    for nm, _ in arms:
        os_ = res.get(("D4x", nm), [])
        st = []
        for o in os_:
            L = o["load_log"]
            c = L["c"]; gl = L["gl"]; N = float(L["ml"].sum())
            xm, xe, _, _ = optimum(c, gl + L["bg"], N, N, xe_mask(o))
            opt = (xm + xe) / max((xm + xe).sum(), 1e-300)
            pool = L["ml"] + L["el"]
            ref = pool / max(pool.sum(), 1e-300)
            starved = (opt > 1e-4) & (ref < 0.1 * opt)
            st.append(dict(starved_relays=int(starved.sum()), starved_opt_share=100 * float(opt[starved].sum()),
                           starved_cap_share=100 * float(c[starved].sum() / c.sum())))
        W = R1H // 15
        rows.append({"arm": nm,
                     "joint excess 21–24 h (%)": cell(ms([100 * np.nanmean(o["excess_joint"][21 * R1H:]) for o in os_])),
                     "current excess 21–24 h (%)": cell(ms([100 * np.nanmean(o["excess"][21 * R1H:]) for o in os_])),
                     "current excess 3–6 h (%)": cell(ms([100 * np.nanmean(o["excess"][3 * R1H:6 * R1H]) for o in os_])),
                     "TV(middle ref, opt) 21–24 h": cell(ms([np.nanmean(o["tv_opt_mid"][21 * W:]) for o in os_]), 3),
                     "starved relays (pool load share < 0.1 × optimal)": cell(ms([x["starved_relays"] for x in st]), 1),
                     "optimal share on starved relays (%)": cell(ms([x["starved_opt_share"] for x in st]), 1),
                     "probe share sim (%)": cell(ms([100 * o["probe_frac"] for o in os_]), 3)})
    df = pd.DataFrame(rows)
    save("tab_d4x_starvation", df)
    md = ["\n\n## D4x diagnostic (seeds 3000–3002, SWITCH, σ = 0.67; not a fix)\n",
          "Starved relay: the optimum (water-filling given guard load, hours 21–24 average capacities) gives it ≥ 0.01 % of pool "
          "traffic but its actual pool (middle + exit) load share is below a tenth of that. The q_min arm raises every relay's per-window probe "
          "probability floor 10×.\n", md_table(df)]
    with open(os.path.join(OUT, "D4_REPORT.md"), "a") as f:
        f.write("\n".join(md))
    print("\n".join(md))


def xe_mask(o):
    from ..env import Env
    return Env(o["cfg"]).exit


# ---------------------------------------------------------------------------------------------- D5
def psi_stats(os_):
    out = {}
    for pos in ("mid", "exit"):
        ps = [o[f"psi_{pos}"] for o in os_ if f"psi_{pos}" in o]
        if ps:
            d = np.concatenate([p[:, 1] - p[:, 0] for p in ps])
            rel = np.concatenate([(p[:, 1] - p[:, 0]) / np.abs(p[:, 0]) for p in ps])
            out[f"Ψ rises ({pos}) (% of updates)"] = 100 * float(np.mean(d > 0))
            out[f"median relative change ({pos})"] = float(np.median(rel))
            out[f"rises after hour 1 ({pos}) (%)"] = 100 * float(np.mean(np.concatenate([(p[R1H // 15:, 1] - p[R1H // 15:, 0]) > 0 for p in ps])))
    return out


def d5_report(d4res, d6res):
    rows = []
    for lab, os_ in [("D6 static σ=0.67 (own guards, headline)", d6res.get("own_static", [])),
                     ("D6 static σ=0 (own guards, headline)", d6res.get("own_static0", []))] + \
                    [(f"D4 24 h: {nm}", d4res.get(("D4", nm), [])) for nm, *_ in D4_ARMS]:
        if not os_:
            continue
        r = {"runs": lab, "n": len(os_)}
        r.update({k: round(v, 4) for k, v in psi_stats(os_).items()})
        if "tv_opt_mid" in os_[0]:
            W = R1H // 15
            sl = slice(3 * W, 4 * W)
            for k in ("tv_opt_mid", "tv_opt_exit", "tv_opt_pool"):
                r[k.replace("tv_opt_", "TV to optimum, ") + " (h3–4)"] = cell(ms([np.nanmean(o[k][sl]) for o in os_]), 3)
        rows.append(r)
    df = pd.DataFrame(rows)
    save("tab_d5_theory", df)
    return df


def d5x_cfgs():
    """Implied vs true loss: c-cp median with and without median-of-means; no attack, favour-new f=0.5, extreme capture
    (β = 0.2, unprojected). Report seeds, consensus guards; logged from hour 3 on."""
    out = []
    for vn, (sc, ov) in (("c-cp median (no median-of-means)", BASE), ("Final (median-of-means)", d6_spec())):
        o = dict(ov, implied_log_from=R3H)
        for kind in ("none", "favour f=0.5"):
            r, ex = d2_cond(kind if kind != "none" else "static")
            out += [(("D5x", vn, kind), F.build(SC, E.base(r, latency=False), *ex, {"ours": o}, seed=sd, scheme=sc)) for sd in SEEDS]
        out += [(("D5x", vn, "extreme capture β=0.2"), F.build(SC, E.base(R6H, latency=False), F.S067,
                                                               {"adversary": dict(ADV_CAP, byz_strategy="extreme")},
                                                               {"ours": dict(o, capture_log=True)}, seed=sd, scheme=sc)) for sd in SEEDS]
    return out


def implied_stats(os_, pos):
    """Per relay, E ℓ̃ and E ℓ are time averages over the logged updates; |E ℓ̃ − ℓ| summarised over relays (mean, reference-
    weighted mean, max), averaged over seeds; also the per-update mean |ℓ̃ − ℓ| and the accomplices' / attacker's gap."""
    rows = {k: [] for k in ("mean", "wmean", "max", "maxc", "meanc", "upd", "updc", "A")}
    for o in os_:
        I = o.get(f"implied_{pos}")
        if I is None:
            continue
        n = np.maximum(I["n"], 1)
        ok = I["n"] > 0
        d = np.abs(I["lt"] / n - I["lv"] / n)[ok]
        dc = np.abs(I["lt"] / n - I["lc"] / n)[ok]
        w = (I["ref"] / n)[ok]; w = w / w.sum()
        rows["mean"].append(d.mean()); rows["wmean"].append(float(np.sum(w * d))); rows["max"].append(d.max())
        rows["meanc"].append(dc.mean()); rows["maxc"].append(dc.max())
        rows["upd"].append(float(I["abs"][ok].sum() / I["n"][ok].sum())); rows["updc"].append(float(I["absc"][ok].sum() / I["n"][ok].sum()))
        if "A" in I and len(I["A"]):
            a = np.asarray(I["A"])
            rows["A"].append(float(np.mean(I["lt"][a] / n[a] - I["lv"][a] / n[a])))
    return {k: ms(v) if v else (np.nan, np.nan) for k, v in rows.items()}


def d5x_run(jobs):
    res = F.run(d5x_cfgs(), jobs)
    rows = []
    for (_, vn, kind) in sorted(res, key=str):
        for pos in ("mid", "exit"):
            st = implied_stats(res[("D5x", vn, kind)], pos)
            rows.append({"version": vn, "condition": kind, "position": "middle" if pos == "mid" else "exit",
                         "mean |Eℓ̃ − ℓ|": cell(st["mean"], 3), "share-weighted mean": cell(st["wmean"], 3), "max |Eℓ̃ − ℓ|": cell(st["max"], 3),
                         "mean / max vs band-clipped ℓ": f"{st['meanc'][0]:.3f} / {st['maxc'][0]:.3f}",
                         "per-update mean |ℓ̃ − ℓ|": cell(st["upd"], 3), "per-update, band-clipped": cell(st["updc"], 3),
                         "attacker relays: mean (Eℓ̃ − ℓ)": cell(st["A"], 3)})
    df = pd.DataFrame(rows)
    save("tab_d5_implied_loss", df)
    md = ["# D5 addition: the committee's implied loss vs the true loss (seeds 3000–3009, consensus guards, hours 3–4; capture runs hours 3–6)\n",
          "ℓ̃_t(u) = −(1/η) ln(π̄_{t+1}(u)/π̄_t(u)), centred (reference-weighted mean 0). True loss ℓ_t(u) = ln(ρ(u)/ρ̄) with ρ(u) the "
          "utilisation estimate of u's true window-average queueing delay (no geo error, no probe noise, clipped as members clip), "
          "centred. Eℓ̃ and Eℓ are per-relay time averages over the logged updates. Because proposals are projected into "
          "±θ_p, |ℓ̃| ≤ θ_p/η = 0.25 per step, so the gap is also shown against ℓ clipped to that band. Negative 'attacker "
          "relays' values mean the committee treats the attacker's relays as better than they are (it grows their share).\n",
          md_table(df)]
    open(os.path.join(OUT, "D5_IMPLIED_LOSS.md"), "w").write("\n".join(md))
    print("\n".join(md))


PSCALE_REAL = 0.0235 / 0.253          # real-network probe share / simulated probe share (c-cp, k = 1; D2 table)


def d2_select(df, base_name):
    cand = df[(df.setting != base_name) & df.holds & df["cost ok"]].sort_values(["k", "_score"])
    if len(cand):
        return cand.iloc[0].setting, ""
    c2 = df[(df.setting != base_name) & df["cost ok"]].sort_values(["worst favour share (%)", "k"])
    if not len(c2):
        c2 = df[df.setting != base_name].sort_values(["worst favour share (%)", "k"])
    return c2.iloc[0].setting, "NO setting holds the attacker at its capacity share for every f within the cost limit; fallback rule applied."


def d2_rows(arms, M, base_name):
    base = M[base_name]
    rows = []
    for nm, (sc, ov) in arms:
        m = M[nm]
        cap = m["cap"]
        worst = max(max(m[f"favour f={f:g} mid"][0], m[f"favour f={f:g} exit"][0]) for f in FAV)
        k = ov.get("mom_k", 1)
        r = {"setting": nm, "k": k, "static σ=0.67, joint (%)": cell(m.get("static_j")), "drop 30–60, joint (%)": cell(m.get("drop_j")),
             "p90 RTT h3–4 (s)": cell(m.get("p90")), "RTT > 25 s h3–4 (%)": cell(m.get("over")), "overloaded relays / seed": cell(m.get("over_relays"), 1),
             "static σ=0.67, current (%)": cell(m["static"]), "drop 30–60, current (%)": cell(m["drop"]),
             "static cost vs base (pp)": round(m["static"][0] - base["static"][0], 2), "drop cost vs base (pp)": round(m["drop"][0] - base["drop"][0], 2)}
        for f in FAV:
            r[f"favour f={f:g} mid/exit (%)"] = f"{m[f'favour f={f:g} mid'][0]:.2f} / {m[f'favour f={f:g} exit'][0]:.2f}"
        r["geo +50 ms mid/exit (%)"] = f"{m['geo mid'][0]:.2f} / {m['geo exit'][0]:.2f}"
        r["attacker capacity (%)"] = f"{cap:.2f}"
        r["worst favour share (%)"] = round(worst, 2)
        r["holds"] = worst <= 1.2 * cap
        r["cost ok"] = (m["static"][0] <= base["static"][0] + 0.2) and (m["drop"][0] <= base["drop"][0] + 0.2)
        r["probe share sim (%)"] = cell(m["probe_share"], 3)
        r["probe share real (%)"] = overhead(100, 1000, k)["network_share_pct"]
        r["_score"] = (m["static"][0] + m["drop"][0]) / 2
        rows.append(r)
    return pd.DataFrame(rows)


def d2b_run(jobs):
    """D2 with probes at the real network's share (probe_size × 0.093); k is chosen HERE (user instruction after D2), by
    the D2 rule against the base at the same probe share. Unscaled costs are reported from D2. If k = 8 costs more than
    0.5 pp (static or drop) even when scaled, grouped median-of-means is tested next (state: grouped_needed)."""
    sc, base = BASE
    ps = 0.0366 * PSCALE_REAL
    bn = "c-cp median (base), real probe share"
    arms = [(bn, (sc, dict(base, probe_size=ps)))]
    for k in D2K:
        arms.append((f"k={k}, ρ̂ floor=0.02, real probe share", (sc, dict(base, mom_k=k, rho_floor=0.02, probe_size=ps))))
    res = F.run([(("D2", nm, kd), d2_cfg(s_, o, kd, sd, joint=True)) for nm, (s_, o) in arms for kd in D2KINDS for sd in TUNE], jobs)
    M = {nm: d2_metrics(res, nm) for nm, _ in arms}
    df = d2_rows(arms, M, bn)
    best, contradiction = d2_select(df, bn)
    spec = dict(arms)[best]
    r8 = df[df.k == 8].iloc[0]
    grouped = bool(max(r8["static cost vs base (pp)"], r8["drop cost vs base (pp)"]) > 0.5)
    st = state()
    set_state(d2_best_unscaled=st.get("d2_best_unscaled", st.get("d2_best")), d2_spec_unscaled=st.get("d2_spec_unscaled", st.get("d2_spec")),
              d2_best=best, d2_spec=list(spec), d2_contradiction=contradiction, d2_scaled=True, grouped_needed=grouped)
    save("tab_d2b_real_probe_share", df.drop(columns=["_score"]))
    un = pd.read_csv(os.path.join(OUT, "tab_d2_mom.csv"))
    un = un[(un["ρ̂ floor"] == 0.02)]
    b0 = un[un.setting == "c-cp median (base)"].iloc[0]
    cost = []
    for k in D2K:
        u = un[(un.k == k) & (un.setting != "c-cp median (base)")].iloc[0]
        sr = df[(df.k == k) & (df.setting != bn)].iloc[0]
        cost.append({"k": k, "unscaled: static cost (pp)": round(parse(u["static σ=0.67 (%)"]) - parse(b0["static σ=0.67 (%)"]), 2),
                     "unscaled: drop cost (pp)": round(parse(u["drop 30–60 (%)"]) - parse(b0["drop 30–60 (%)"]), 2),
                     "scaled: static cost (pp)": sr["static cost vs base (pp)"], "scaled: drop cost (pp)": sr["drop cost vs base (pp)"],
                     "probe share real (%)": sr["probe share real (%)"]})
    cdf = pd.DataFrame(cost)
    save("tab_d2_costs_scaled_vs_unscaled", cdf)
    md = ["\n\n# D2b: probes at the real network's share — k is chosen here\n",
          f"probe_size × {PSCALE_REAL:.3f} (simulated probe share ≈ the real network's 0.024 % per unit of k). Same rule as D2, "
          f"against the base at the same probe share; tuning seeds 1000–1002, consensus guards. Efficiency: excess against the "
          f"joint optimum (guard, middle and exit all optimised) first, the current metric (optimum given guard load) second.\n",
          f"**Choice: {best}.** {contradiction}\n",
          f"k = 8 cost when scaled: static {r8['static cost vs base (pp)']:+.2f} pp, drop {r8['drop cost vs base (pp)']:+.2f} pp -> "
          + ("grouped median-of-means is tested next (D2c).\n" if grouped else "within 0.5 pp; grouped median-of-means not needed.\n"),
          md_table(df.drop(columns=["_score"])), "\n## Costs of k (current metric, vs the base at the same probe share), unscaled (D2) and scaled (D2b)\n",
          md_table(cdf)]
    with open(os.path.join(OUT, "D2_REPORT.md"), "a") as f:
        f.write("\n".join(md))
    print("\n".join(md))


# ---------------------------------------------------------------------------------------------- D2c: grouped median-of-means
D2C_RULE = ("Grouped median-of-means (groups of g seated members pool their raw residuals per relay; the median is "
            "across members, i.e. across groups weighted by seats; a dishonest member injects fake readings into its group: "
            "residual 0 on the accomplices, X_max elsewhere). A grouped setting replaces the D2b choice only if that choice "
            "does not hold favour-new at f = 0.8 AND the grouped setting (i) holds favour-new at f = 0.5 and 0.8 (middle and "
            "exit share ≤ 1.2 × capacity), (ii) keeps extreme-capture share at β = 0.2 and 0.3 ≤ the base's + 0.5 pp, and "
            "(iii) costs ≤ 0.2 pp static and drop excess vs the base (real probe share); the cheapest (k, then g) wins.")


def d2c_cond(kind):
    if kind.startswith("extreme"):
        beta = float(kind.split("=")[1])
        return R4H, [F.S067, {"adversary": dict(ADV_CAP, byz_strategy="extreme", beta_ch=beta)}]
    return d2_cond(kind)


D2C_KINDS = ["static", "drop", "favour f=0.5", "favour f=0.8", "extreme β=0.2", "extreme β=0.3"]


def d2c_run(jobs):
    st = state()
    sc, base = BASE
    ps = 0.0366 * PSCALE_REAL
    bn = "c-cp median (base), real probe share"
    arms = [(bn, (sc, dict(base, probe_size=ps))), ("D2b choice: " + st["d2_best"], tuple(st["d2_spec"]))]
    arms.append(("k=8 ungrouped, real probe share", (sc, dict(base, mom_k=8, rho_floor=0.02, probe_size=ps))))
    for g in (2, 4):
        for k in (1, 2, 4):
            arms.append((f"groups of {g}, k={k}, real probe share", (sc, dict(base, mom_k=k, mom_group=g, rho_floor=0.02, probe_size=ps))))
    def cf(s_, o, kd, sd):
        r, ex = d2c_cond(kd)
        o2 = dict(o, capture_log=True) if kd.startswith("extreme") else o
        return F.build(SC, E.base(r, latency=False), *ex, {"ours": o2}, seed=sd, scheme=s_)
    res = F.run([(("D2c", nm, kd), cf(s_, o, kd, sd)) for nm, (s_, o) in arms for kd in D2C_KINDS for sd in TUNE], jobs)
    rows = []
    M = {}
    for nm, (s_, o) in arms:
        g = lambda kd: res.get(("D2c", nm, kd), [])
        m = {"static": ms([100 * F.h34(x["excess"]) for x in g("static")]),
             "drop": ms([100 * float(np.nanmean(x["excess"][STEP + 180:STEP + 360])) for x in g("drop")])}
        for f in (0.5, 0.8):
            os_ = g(f"favour f={f:g}")
            m[f"fav{f}"] = (float(np.mean([100 * np.nanmean(x["att_mid"][3 * R1H:]) for x in os_])),
                            float(np.mean([100 * np.nanmean(x["att_exit"][3 * R1H:]) for x in os_])))
            m["cap"] = F.cap_of(os_)
        for b in (0.2, 0.3):
            m[f"ext{b}"] = ms([F.share(x, slice(R1H, None)) for x in g(f"extreme β={b:g}")])
        M[nm] = m
    b0 = M[bn]
    for nm, (s_, o) in arms:
        m = M[nm]
        hold = all(max(m[f"fav{f}"]) <= 1.2 * m["cap"] for f in (0.5, 0.8))
        capok = all(m[f"ext{b}"][0] <= b0[f"ext{b}"][0] + 0.5 for b in (0.2, 0.3))
        cost = (m["static"][0] <= b0["static"][0] + 0.2) and (m["drop"][0] <= b0["drop"][0] + 0.2)
        rows.append({"setting": nm, "k": o.get("mom_k", 1), "g": o.get("mom_group", 1), "static (%)": cell(m["static"]), "drop 30–60 (%)": cell(m["drop"]),
                     "favour f=0.5 mid/exit (%)": "%.2f / %.2f" % m["fav0.5"], "favour f=0.8 mid/exit (%)": "%.2f / %.2f" % m["fav0.8"],
                     "extreme β=0.2 share (%)": cell(m["ext0.2"]), "extreme β=0.3 share (%)": cell(m["ext0.3"]),
                     "holds favour": hold, "capture ok": capok, "cost ok": cost, "real probe share (%)": overhead(100, 1000, o.get("mom_k", 1))["network_share_pct"]})
    df = pd.DataFrame(rows)
    d2b_holds08 = max(M[arms[1][0]]["fav0.8"]) <= 1.2 * M[arms[1][0]]["cap"]
    cand = df[df.g.astype(int) > 1]
    cand = cand[cand["holds favour"] & cand["capture ok"] & cand["cost ok"]].sort_values(["k", "g"])
    msg = ""
    if not d2b_holds08 and len(cand):
        best = cand.iloc[0].setting
        set_state(d2_best=best + " (grouped, D2c)", d2_spec=list(dict(arms)[best]), d2c_replaced=True)
        msg = f"**The grouped setting {best} replaces the D2b choice for D6.**"
    else:
        set_state(d2c_replaced=False)
        msg = ("**The D2b choice stays**: " + ("it already holds f = 0.8." if d2b_holds08 else "no grouped setting meets all three conditions."))
    save("tab_d2c_grouped", df)
    md = ["\n\n# D2c: grouped median-of-means (tuning seeds 1000–1002, real probe share, consensus guards)\n", f"Rule (fixed before the run): {D2C_RULE}\n",
          msg + "\n", md_table(df)]
    with open(os.path.join(OUT, "D2_REPORT.md"), "a") as f:
        f.write("\n".join(md))
    print("\n".join(md))


# ---------------------------------------------------------------------------------------------- G: guard-weight fixes
G_ITEMS = [("current rule: averaged middle reference", {}, "ref_mid_avg"),
           ("g1: averaged expected total load", {}, "g1_avg"),
           ("g2: averaged capacity estimate (expected load / ρ̂, ρ̂ > 1 allowed)", {"rho_over": 10.0}, "g2_avg")]
G_RULE = ("g2 removes the guard overload if, at σ = 0.67, overloaded relays (ρ > 1 in ≥ 25 % of the rounds of hours 3-4) "
          "average ≤ 1 per seed AND circuits with RTT > 25 s in hours 3-4 are ≤ 1 %; then drop and hourly switching are rerun "
          "with g2 (and with the current rule and FlashFlow for comparison).")


def g_groups(jobs, conds):
    sc, base = BASE
    out = []
    for lab, extra, gkey in G_ITEMS:
        ov = dict(base, guard_avg_log=True, **extra)
        out += own_runs("G", [(lab, sc, ov, "iii")], SEEDS, jobs, conds, joint=True, gkey=gkey)
    out += ff_cfgs("Gff", conds, SEEDS, joint=True)
    return out


def eff_long(S, FF, conds, labels):
    """Long-format efficiency table: joint-optimum excess first, tail metrics, the current metric second; paired tests
    against FlashFlow (own guards) on the joint excess and on p90."""
    rows = []
    for lab in labels + ["FlashFlow, own guards"]:
        for c in conds:
            x = FF.get(c, {}) if lab == "FlashFlow, own guards" else S.get((lab, c), {})
            if not x:
                continue
            r = {"scheme": lab, "condition": c, "excess, joint optimum (%)": cell(x.get("excess_j")),
                 "p90 RTT, late window (s)": cell(x.get("p90 h3-4")), "RTT > 25 s, late window (%)": cell(x.get("overloaded h3-4")),
                 "overloaded relays / seed": cell(x.get("over_relays"), 1), "excess, current metric (%)": cell(x.get("excess"))}
            if c == "drop":
                r["recovery (min) [seeds]"] = f"{cell(x.get('recovery'))} [{x.get('recovered', '–')}]"
            if lab != "FlashFlow, own guards":
                d, p = paired(x.get("_seeds_j", {}), FF[c].get("_seeds_j", {}))
                r["joint excess − FlashFlow"] = f"{d:+.2f} pp, p = {p:.3f}"
                d, p = paired(x.get("_p90 h3-4", {}), FF[c].get("_p90 h3-4", {}))
                r["p90 − FlashFlow"] = f"{1000 * d:+.0f} ms, p = {p:.3f}"
            rows.append(r)
    return pd.DataFrame(rows).fillna("")


def g_run(jobs):
    conds = ["σ=0", "σ=0.67"]
    res = F.run(g_groups(jobs, conds), jobs)
    labels = [lab for lab, *_ in G_ITEMS]
    S = {(lab, c): summ(res.get(("G", lab, c), []), c) for lab in labels for c in conds}
    FF = {c: summ(res.get(("Gff", "flashflow", c), []), c) for c in conds}
    g2 = S[(labels[2], "σ=0.67")]
    ok = g2.get("over_relays", (np.inf,))[0] <= 1.0 and g2.get("overloaded h3-4", (np.inf,))[0] <= 1.0
    md = ["# G: guard-weight fixes (EXPLORATORY, kept out of D6)\n",
          "Base version c-cp median; guards from each candidate's 30-day average, emulated as in (iii) (last 4 h of a 12-h "
          "warm-up on the same seed); seeds 3000–3009. g1 = expected total load N·(guard share + middle reference + exit "
          "reference) from public shares; g2 = g1 / ρ̂, ρ̂ = median of the committee's latest readings per relay with the "
          "backlog option (ρ̂ up to 4, T = 10 s; also used by the members' loss in that arm). Both restricted to Guard-flag relays.\n",
          f"Rule (fixed before the run): {G_RULE}\n", f"**g2 removes the guard overload: {'YES' if ok else 'NO'}.**\n"]
    allc = conds
    if ok:
        dyn = ["switch", "drop"]
        res2 = F.run([x for x in g_groups(jobs, dyn) if x[0][0] in ("G", "Gff") and x[0][-1] in dyn], jobs)
        for lab in labels:
            for c in dyn:
                S[(lab, c)] = summ(res2.get(("G", lab, c), []), c)
        for c in dyn:
            FF[c] = summ(res2.get(("Gff", "flashflow", c), []), c)
        allc = conds + dyn
    df = eff_long(S, FF, allc, labels)
    save("tab_g_guard_weights", df)
    md += [md_table(df)]
    open(os.path.join(OUT, "G_REPORT.md"), "w").write("\n".join(md))
    set_state(g2_removes_overload=ok)
    print("\n".join(md))


def parse(x):
    try:
        return float(str(x).split("±")[0])
    except ValueError:
        return np.nan


# ---------------------------------------------------------------------------------------------- D6
GAMES6 = X.GAMEC + [(f"favour-new f={f:g}", {"kind": "favor_new", "frac": 0.05, "favor_f": f}) for f in FAV] + \
         [("geo spoof +50 ms", {"kind": "passive", "frac": 0.05, "geo_spoof_ms": 50.0}),
          ("geo spoof +100 ms", {"kind": "passive", "frac": 0.05, "geo_spoof_ms": 100.0}),
          ("none (fair share)", {"kind": "passive", "frac": 0.05})]
CAP6 = [("honest", {"beta_ch": 0.0}), ("persistent", {"byz_strategy": "persistent"}), ("bait-and-switch", {"byz_strategy": "bait_switch"}),
        ("extreme β=0.2", {"byz_strategy": "extreme"}), ("extreme β=0.3", {"byz_strategy": "extreme", "beta_ch": 0.3})]


def d6_spec():
    sc, ov = d2_spec()
    return sc, dict(ov, cp_budget=bc_for(N654))     # D3 rule: B_c = 1000 × n/654 (= 1000 at 654 relays)


def d6_headline():
    return state().get("d6_emu", "iii")


def d6_cfgs(jobs):
    sc, ov = d6_spec()
    tag = "D6"
    out = []
    for lab, sg in F.SIGMAS:
        for sd in SEEDS:
            o = dict(ov, list_log=True) if lab == "0.67" else dict(ov)
            out.append(((tag, "eff", lab), F.build(SC, E.base(R4H), {"directory": {"mismatch_sigma": sg}}, {"metrics": {"lat_hist_from": R3H, "joint_opt": True}},
                                                   {"ours": o}, seed=sd, scheme=sc)))
    for cond, c_ in (("drop", {**F.STEPC, **F.S067}), ("switch", {**F.SWITCH, **F.S067})):
        out += [((tag, cond), F.build(SC, E.base(latency=False), c_, JOINT, {"ours": ov}, seed=sd, scheme=sc)) for sd in SEEDS]
    for beta in (0.0, 0.2):
        out += [((tag, "long", beta), F.build(SC, E.base(R12H, latency=False), F.SWITCH, F.S067, {"adversary": dict(ADV_CAP, beta_ch=beta)},
                                              {"ours": dict(ov, drift_log=True)}, seed=sd, scheme=sc)) for sd in SEEDS]
    for st_, sov in CAP6:
        out += [((tag, "cap", st_), F.build(SC, E.base(R6H, latency=False), F.S067, {"adversary": dict(ADV_CAP, **sov)},
                                            {"ours": dict(ov, capture_log=True, drift_log=True)}, seed=sd, scheme=sc)) for sd in SEEDS]
    for n in E.CLUSTER:
        out += [((tag, "mf", n), F.build(SC, E.base(R4H, latency=False), F.S067, {"adversary": {"kind": "mirageflow", "frac": 0.05, "cluster_n": n}},
                                         {"ours": ov}, seed=sd, scheme=sc)) for sd in SEEDS]
    for nm, adv in GAMES6:
        out += [((tag, "game", nm), F.build(SC, E.base(R4H, latency=False), F.S067, {"adversary": adv}, {"ours": dict(ov, att_lat_log=True)},
                                            seed=sd, scheme=sc)) for sd in SEEDS]
    conds = ["σ=0", "σ=0.25", "σ=0.5", "σ=0.67", "switch", "drop"]
    for emu in ("iii", "i"):
        out += own_runs(f"D6own-{emu}", [(f"own ({emu})", sc, dict(ov, pos_log=True), emu)], SEEDS, jobs, conds, joint=True)
    if ov.get("probe_size") is not None:
        # secondary: the same version with unscaled (6 KB, simulator-share) probes
        ov_u = {k_: v for k_, v in ov.items() if k_ != "probe_size"}
        out += own_runs("D6own-unscaled", [("own (iii), unscaled probes", sc, ov_u, "iii")], SEEDS, jobs, ["σ=0.67", "drop"], joint=True)
    for b in ("flashflow", "peerflow", "sbws"):
        out += ff_cfgs("D6base", conds, SEEDS, scheme=b, joint=True)
    return out


def d6_run(jobs):
    from . import fix_report as R
    sc, ov = d6_spec()
    res = F.run(d6_cfgs(jobs), jobs)
    conds = ["σ=0", "σ=0.25", "σ=0.5", "σ=0.67", "switch", "drop"]
    head = d6_headline()
    other = "i" if head == "iii" else "iii"
    md = [f"# D6: full suite for the final version\n", f"Spec: `{sc}` + `{ov}`\n",
          f"= c-cp median + D2 ({state().get('d2_best')}) + D3 (B_c = 1000 × n/654).\n",
          f"**Headline guard emulation: ({head}) {GUARD_EMU[head]}.** The other emulation, ({other}) {GUARD_EMU[other]}, is reported "
          f"next to it. Probes at the real network's share (probe_size × {PSCALE_REAL:.3f}) unless marked 'unscaled'.\n",
          "**Efficiency metric:** excess against the JOINT optimum (guard, middle and exit loads all optimised) first; the tail "
          "metrics (p90 RTT, circuits with RTT > 25 s, overloaded relays = ρ > 1 in ≥ 25 % of the late window's rounds) next; "
          "the current metric (optimum given each scheme's guard load) last. Late window: hours 3–4 (static), from 30 min "
          "(switching), from 30 min after the drop (drop).\n"]
    labH, labO = f"Final, own guards ({head}) — headline", f"Final, own guards ({other})"
    S = {}
    for emu, lab in ((head, labH), (other, labO)):
        for c in conds:
            S[(lab, c)] = summ(res.get((f"D6own-{emu}", f"own ({emu})", c), []), c)
    labU = "Final, own guards (iii), unscaled probes"
    for c in ("σ=0.67", "drop"):
        S[(labU, c)] = summ(res.get(("D6own-unscaled", "own (iii), unscaled probes", c), []), c)
    FF = {c: summ(res.get(("D6base", "flashflow", c), []), c) for c in conds}
    for b, lab in (("peerflow", "PeerFlow, own guards"), ("sbws", "Tor (sbws), own guards")):
        for c in conds:
            S[(lab, c)] = summ(res.get(("D6base", b, c), []), c)
    eff = eff_long(S, FF, conds, [labH, labO, labU, "PeerFlow, own guards", "Tor (sbws), own guards"])
    save("tab_d6_efficiency_own_guards", eff)
    md += ["## Efficiency, every scheme with guards from its own weights (paired tests vs FlashFlow over seeds 3000–3009)\n", md_table(eff)]
    rows = []
    for lab, sg in F.SIGMAS:
        os_ = res.get(("D6", "eff", lab), [])
        x = summ(os_, "σ=" + lab)
        rows.append({"sigma": lab, "excess, joint optimum (%)": cell(x.get("excess_j")), "p90 RTT h3–4 (s)": cell(x.get("p90 h3-4")),
                     "RTT > 25 s h3–4 (%)": cell(x.get("overloaded h3-4")), "overloaded relays / seed": cell(x.get("over_relays"), 1),
                     "excess, current metric (%)": cell(x.get("excess"))})
    cons = pd.DataFrame(rows)
    save("tab_d6_efficiency_consensus_guards", cons)
    md += ["\n## Final version with consensus guards (secondary)\n", md_table(cons)]
    # dynamics (consensus guards)
    d = res.get(("D6", "drop"), [])
    s_ = X.summarize(d, "drop")
    sw = res.get(("D6", "switch"), [])
    dyn = pd.DataFrame([{"30–60 min after drop, joint (%)": cell(ms([100 * float(np.nanmean(o["excess_joint"][STEP + 180:STEP + 360])) for o in d])),
                         "30–60 min after drop, current (%)": cell(s_["excess"]), "recovery (min) [seeds]": f"{cell(s_['recovery'])} [{s_['recovered']}]",
                         "hourly switching, joint (%)": cell(ms([100 * float(np.nanmean(o["excess_joint"][R1H // 2:])) for o in sw])),
                         "hourly switching, current (%)": cell(ms([100 * float(np.nanmean(o["excess"][R1H // 2:])) for o in sw]))}])
    md += ["\n## Drop and switching (consensus guards)\n", md_table(dyn)]
    lng, dr = [], []
    for beta in (0.0, 0.2):
        os_ = res.get(("D6", "long", beta), [])
        r = {"dishonest": beta}
        for h in (0, 3, 6, 9):
            r[f"{h}–{h + 3} h"] = cell(ms([100 * np.nanmean(o["excess"][h * R1H:(h + 3) * R1H]) for o in os_]))
        lng.append(r)
        for o in os_:
            x = R.drift_check(o)
            if x:
                dr.append(dict(run=f"12 h β={beta}", seed=o["cfg"]["seed"], **x))
    md += ["\n## 12-hour runs (excess %)\n", md_table(pd.DataFrame(lng))]
    hon = {o["cfg"]["seed"]: o for o in res.get(("D6", "cap", "honest"), [])}
    cap = []
    for st_, _ in CAP6:
        os_ = res.get(("D6", "cap", st_), [])
        r = {"strategy": st_ + (" (unprojected)" if st_.startswith("extreme") else ""),
             "share h1–6 (%)": cell(ms([F.share(o, slice(R1H, None)) for o in os_])),
             "excess (%)": cell(ms([100 * float(np.nanmean(o["excess"][R1H:])) for o in os_]))}
        if st_ != "honest":
            dec = [R.decompose_lemma(o, hon[o["cfg"]["seed"]], 0.0) for o in os_ if o["cfg"]["seed"] in hon]
            r["Thm 6.4 violated"] = f"{sum(bool(np.any(x['lhs'] > x['bound'])) for x in dec)}/{len(dec)}"
            if dec and all("bound_lemma" in x for x in dec):
                r["lemma-corrected bound violated"] = f"{sum(bool(np.any(x['lhs'] > x['bound_lemma'])) for x in dec)}/{len(dec)}"
        for o in os_:
            x = R.drift_check(o)
            if x:
                dr.append(dict(run=f"capture {st_}", seed=o["cfg"]["seed"], **x))
        cap.append(r)
    capdf = pd.DataFrame(cap).fillna("")
    save("tab_d6_capture", capdf)
    md += ["\n## Capture by dishonest choosers (6 h; β = 0.2 unless stated; accomplices' capacity ≈ 9.94 %)\n", md_table(capdf)]
    mf = pd.DataFrame([{"cluster n": n, "attacker share (%)": cell(ms([F.share(o, slice(3 * R1H, R4H)) for o in res.get(("D6", "mf", n), [])]))}
                       for n in E.CLUSTER])
    md += ["\n## MirageFlow (attacker capacity 4.97 %)\n", md_table(mf)]
    gm = []
    for gn, _ in GAMES6:
        os_ = res.get(("D6", "game", gn), [])
        gm.append({"attack": gn, "middle share (%)": cell(ms([100 * np.nanmean(o["att_mid"][3 * R1H:]) for o in os_])),
                   "exit share (%)": cell(ms([100 * np.nanmean(o["att_exit"][3 * R1H:]) for o in os_])),
                   "excess (%)": cell(ms([100 * F.h34(o["excess"]) for o in os_])),
                   "users' queueing at attacker (ms)": cell(ms([1000 * R.tail_mean(o["userlat_A"]) for o in os_])) if os_ and "userlat_A" in os_[0] else "–"})
    gmdf = pd.DataFrame(gm)
    save("tab_d6_gaming", gmdf)
    md += ["\n## Gaming (5 % of capacity adversarial)\n", md_table(gmdf)]
    e67 = res.get(("D6", "eff", "0.67"), [])
    if e67 and "guess" in e67[0]:
        gd = pd.DataFrame([{"linked circuits": n, "guard guessed (%)": cell(ms([100 * o["guess"].loc[n, "top1"] for o in e67])),
                            "Tor (%)": f"{100 * np.mean([o['guess'].loc[n, 'vanilla_top1'] for o in e67]):.2f}"} for n in (10, 50, 200, 1000)])
        md += ["\n## Guard discovery (σ = 0.67, consensus guards)\n", md_table(gd)]
    k = ov.get("mom_k", 1)
    ovh = pd.DataFrame([dict(setting="654 relays (simulated)", **{"probe share of simulated traffic (%)": cell(ms([100 * o["probe_frac"] for o in e67]), 3)}),
                        dict(setting=f"real network, B_c = 1000, k = {k}", **overhead(100, 1000, k)),
                        dict(setting=f"real network, 9,357 relays, B_c = {bc_for(9357)} (∝ pool), k = {k}", **overhead(100, bc_for(9357), k))]).fillna("")
    save("tab_d6_overhead", ovh)
    md += ["\n## Overhead\n", md_table(ovh)]
    if os.path.exists(os.path.join(OUT, "tab_d3_scaling.csv")):
        md += ["\n## Scaling (from D3, seeds 3000–3002, own guards for every scheme)\n", md_table(pd.read_csv(os.path.join(OUT, "tab_d3_scaling.csv")).fillna(""))]
    if dr:
        d = pd.DataFrame(dr)
        agg = d.groupby("run", sort=False).agg(seeds=("seed", "size"), step_viol_seeds_A=("step_viol_any_A", "sum"),
                                                cum_ratio_max_A=("cum_ratio_max_A", "max"), step_viol_seeds_rand=("step_viol_any_rand", "sum"),
                                                cum_ratio_max_rand=("cum_ratio_max_rand", "max"), maj_fail_frac=("maj_fail_frac", "max"),
                                                hon_seats_min=("hon_seats_min", "min")).reset_index()
        save("tab_d6_drift", agg)
        md += ["\n## Drift-lemma check (median aggregate)\n", md_table(agg.round(4))]
    # D5 on the headline static runs
    d5in = {"own_static": res.get((f"D6own-{head}", f"own ({head})", "σ=0.67"), []),
            "own_static0": res.get((f"D6own-{head}", f"own ({head})", "σ=0"), [])}
    with open(os.path.join(OUT, "D6_REPORT.md"), "w") as f:
        f.write("\n".join(md) + "\n")
    print("\n".join(md))
    return d5in


# ---------------------------------------------------------------------------------------------- D7
def d7_run(jobs):
    sc, ov = d6_spec()
    arms = [("Final (probes)", (sc, ov)), ("Final, users' circuits (no probes)", (sc, dict(ov, feedback="users")))]
    res = F.run([(("D2", nm, k), d2_cfg(s_, o, k, sd, joint=True)) for nm, (s_, o) in arms for k in D2KINDS for sd in TUNE], jobs)
    rows = []
    for nm, _ in arms:
        m = d2_metrics(res, nm)
        r = {"version": nm, "static σ=0.67, joint (%)": cell(m.get("static_j")), "drop 30–60, joint (%)": cell(m.get("drop_j")),
             "p90 RTT h3–4 (s)": cell(m.get("p90")), "RTT > 25 s h3–4 (%)": cell(m.get("over")), "overloaded relays / seed": cell(m.get("over_relays"), 1),
             "static σ=0.67, current (%)": cell(m["static"]), "drop 30–60, current (%)": cell(m["drop"])}
        for f in FAV:
            r[f"favour f={f:g} mid/exit (%)"] = f"{m[f'favour f={f:g} mid'][0]:.2f} / {m[f'favour f={f:g} exit'][0]:.2f}"
        r["geo +50 ms mid/exit (%)"] = f"{m['geo mid'][0]:.2f} / {m['geo exit'][0]:.2f}"
        r["probe share sim (%)"] = cell(m["probe_share"], 3)
        rows.append(r)
    df = pd.DataFrame(rows)
    save("tab_d7_users", df)
    md = ["# D7 (EXPLORATORY, tuning seeds 1000–1002): users' own circuits as feedback\n",
          "**Requires a measurement primitive Tor does not have**: a relay that chooses a circuit's next hop would have to time "
          "that circuit's cells through the rest of the path (see shadow/DELTA_AGENT_PROMPT_4.md). Not a deployable result.\n",
          md_table(df)]
    open(os.path.join(OUT, "D7_REPORT.md"), "w").write("\n".join(md))
    print("\n".join(md))


# ---------------------------------------------------------------------------------------------- estimate
def estimate(jobs=11):
    """Single-core seconds per run measured in the overnight round (ours_c1 at 654 relays: 4 h ≈ 30 s, 12 h ≈ 87 s,
    24 h ≈ 176 s; 3,000 relays 4 h ≈ 130 s; FlashFlow ≈ 1/3 of that); median-of-means with k slots multiplies the
    probe work, assumed ≈ (1 + 0.15 (k − 1)) of the runtime."""
    s4, s12, s24 = 30.0, 87.0, 176.0
    d0 = 11 * s4
    d1 = 10 * (2 * s4 + s12) + 7 * 10 * s4 + 10 * s4 / 3
    d2 = 13 * 3 * 7 * s4 * 1.4
    d3 = 3 * 2 * (60 + 130) * 1.6 * 2
    d4 = 20 * s24 * 1.1 + 10 * s24 / 3
    d6 = (40 + 20 + 20 * 3 + 50 * 1.5 + 50 + 100) * s4 * 1.5 + 2 * (40 * s12 + 60 * s4) * 1.5 + 60 * s4 / 3
    d7 = 2 * 7 * 3 * s4 * 1.5
    tot = {"D0": d0, "D1": d1, "D2": d2, "D3": d3, "D4": d4, "D6": d6, "D7": d7}
    for k, v in tot.items():
        print(f"  {k}: ≈ {v / jobs / 60:.0f} min")
    print(f"  total ≈ {sum(tot.values()) / jobs / 3600:.1f} h on {jobs} workers (+ reports)")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--item", required=True)
    ap.add_argument("--jobs", type=int, default=11)
    a = ap.parse_args()
    os.makedirs(OUT, exist_ok=True)
    it = a.item
    if it == "estimate":
        estimate(a.jobs)
    elif it == "D0":
        ok = d0_check(a.jobs)
        print("D0 non-regression:", "ALL IDENTICAL" if ok else "MISMATCH")
    elif it == "D1":
        d1_run(a.jobs)
    elif it == "D2":
        d2_run(a.jobs)
    elif it == "D3":
        d3_run(a.jobs)
    elif it == "D4":
        d4_run(a.jobs)
    elif it == "D6":
        d5in = d6_run(a.jobs)
        d4res = F.run(d4_cfgs(), a.jobs)
        df = d5_report(d4res, d5in)
        print(df.to_string(index=False))
    elif it == "D7":
        d7_run(a.jobs)
    elif it == "D2b":
        d2b_run(a.jobs)
    elif it == "D2c":
        if state().get("grouped_needed"):
            d2c_run(a.jobs)
        else:
            print("D2c skipped: k = 8 costs <= 0.5 pp when scaled")
    elif it == "D4x":
        d4x_run(a.jobs)
    elif it == "G":
        g_run(a.jobs)
    elif it == "D5x":
        d5x_run(a.jobs)


if __name__ == "__main__":
    main()
