"""Design-fix round: guard fairness for central baselines (Stage 0), fixes for favour-new and geo spoofing,
drift-lemma logging, tuning-seed sanity (Stage B) and the report-seed campaign (Stage C).

Fresh cache results/cache_fix; figures results/figures/fix/; CSVs results/data/fix/.

python -m regretor.experiments.fix --stage 0 --estimate
python -m regretor.experiments.fix --stage 0 --jobs 11
"""
import argparse
import os

import numpy as np
import pandas as pd

from . import common
from . import eval as E
from . import final as F

common.CACHE = os.path.join(common.RESULTS, "cache_fix")
E.FIGD = os.path.join(common.FIG_DIR, "fix")
E.DATAD = os.path.join(common.DATA_DIR, "fix")
DATAD = E.DATAD
SEEDS = F.SEEDS
TUNE = [1000, 1001, 1002]
SC = F.SC
R1H, R2H, R4H, R12H = F.R1H, F.R2H, F.R4H, F.R12H
STEP = F.STEP
ms = F.ms
CENTRAL = ["sbws", "flashflow", "peerflow"]
OWN = {"baseline_guards": "own"}


def save(name, df):
    os.makedirs(DATAD, exist_ok=True)
    df.to_csv(os.path.join(DATAD, name + ".csv"), index=False)


# ============================================================================================== Stage 0
def s0_cfgs():
    out = []
    for lab, s in F.SIGMAS:
        for sc in CENTRAL:
            for sd in SEEDS:
                out.append((("S0", "eff", lab, sc), F.build(SC, E.base(R4H), {"directory": {"mismatch_sigma": s}}, OWN,
                                                            seed=sd, scheme=sc)))
    for cond, ov in (("drop", {**F.STEPC, **F.S067}), ("switch", {**F.SWITCH, **F.S067})):
        for sc in CENTRAL:
            for sd in SEEDS:
                out.append((("S0", cond, sc), F.build(SC, E.base(latency=False), ov, OWN, seed=sd, scheme=sc)))
    return out


def s0_report(res):
    old_e = pd.read_csv(os.path.join(common.DATA_DIR, "final", "tab_efficiency.csv"))
    old_d = pd.read_csv(os.path.join(common.DATA_DIR, "final", "tab_dynamics.csv"))
    rows = []
    for sc in CENTRAL:
        for lab, s in F.SIGMAS:
            os_ = res.get(("S0", "eff", lab, sc), [])
            new, nci = ms([100 * F.h34(o["excess"]) for o in os_])
            new2 = ms([100 * float(np.nanmean(o["excess"][R1H:R2H])) for o in os_])[0]
            o_ = old_e[(old_e.key == sc) & np.isclose(old_e.sigma.astype(float), s)]
            rows.append(dict(scheme=F.LAB[sc], key=sc, metric=f"excess σ={lab}", consensus_guards=float(o_.excess_pct.iloc[0]),
                             consensus_guards_ci=float(o_.excess_pct_ci.iloc[0]), own_guards=new, own_guards_ci=nci,
                             own_guards_2h=new2, n=len(os_)))
        for cond in ("drop", "switch"):
            os_ = res.get(("S0", cond, sc), [])
            if cond == "drop":
                pre = [float(np.nanmean(o["excess"][STEP - 72:STEP])) for o in os_]
                v = ms([100 * float(np.nanmean(o["excess"][STEP + 180:STEP + 360])) for o in os_])
                rec = [F.recovery_min(np.asarray(o["excess"]), p) for o, p in zip(os_, pre)]
                o_ = old_d[(old_d.condition == "drop") & (old_d.key == sc)]
                rows.append(dict(scheme=F.LAB[sc], key=sc, metric="30–60 min after drop", consensus_guards=float(o_["30_60_pct"].iloc[0]),
                                 consensus_guards_ci=float(o_["30_60_ci"].iloc[0]), own_guards=v[0], own_guards_ci=v[1], n=len(os_)))
                rows.append(dict(scheme=F.LAB[sc], key=sc, metric="before drop", consensus_guards=float(o_["pre_pct"].iloc[0]),
                                 consensus_guards_ci=float(o_["pre_ci"].iloc[0]), own_guards=ms([100 * p for p in pre])[0],
                                 own_guards_ci=ms([100 * p for p in pre])[1], n=len(os_)))
                rr = [r for r in rec if not np.isnan(r)]
                rows.append(dict(scheme=F.LAB[sc], key=sc, metric="recovery (min) [seeds]", consensus_guards=float(o_["recovery_min"].iloc[0]),
                                 own_guards=ms(rr)[0] if rr else np.nan, own_guards_ci=ms(rr)[1] if rr else np.nan, n=len(rr)))
            else:
                v = ms([100 * float(np.nanmean(o["excess"][R1H // 2:])) for o in os_])
                o_ = old_d[(old_d.condition == "switch") & (old_d.key == sc)]
                rows.append(dict(scheme=F.LAB[sc], key=sc, metric="hourly switching", consensus_guards=float(o_["excess_pct"].iloc[0]),
                                 consensus_guards_ci=float(o_["excess_ci"].iloc[0]), own_guards=v[0], own_guards_ci=v[1], n=len(os_)))
    df = pd.DataFrame(rows)
    save("tab_s0_guards", df)
    pd.set_option("display.width", 250)
    print(df.round(2).to_string(index=False))


# ============================================================================================== Stage B
V3 = ["ours_a", "ours_b", "ours_c1"]
VL = {"ours_a": "(a) per-guard", "ours_b": "(b) shared middle", "ours_c1": "(c) all shared"}
A1 = {"probe_timing": "lifetime"}
A2 = {"geo_cap": True}
FIXSETS = {"off": {}, "A1+A2": {**A1, **A2}, "A1+A2 (1 h min)": {**A1, **A2, "geo_cap_h": 1}, "A1 only": A1, "A2 only": A2}
# after Stage B: A2 per pair hurt (exit variation of middle probes enters the cap); per-leg variant
A2L = {"geo_cap": True, "geo_cap_mode": "leg"}
FIXSETS.update({"A1+A2leg": {**A1, **A2L}, "A1+A2leg (1 h min)": {**A1, **A2L, "geo_cap_h": 1}})
SB2_SETS = ["A1 only", "A1+A2", "A1+A2 (1 h min)", "A1+A2leg", "A1+A2leg (1 h min)"]
SB2_COND = {"static σ=0.67": (R4H, [F.S067]), "drop": (R2H, [F.S067, F.STEPC]),
            "geo +50 ms": (R4H, [F.S067, {"adversary": {"kind": "passive", "frac": 0.05, "geo_spoof_ms": 50.0}}])}
SB_COND = {"static σ=0": (R4H, [{"directory": {"mismatch_sigma": 0.0}}]),
           "static σ=0.67": (R4H, [F.S067]),
           "drop": (R2H, [F.S067, F.STEPC])}


def sb_cfgs():
    return [(("SB", v, fx, cn), F.build(SC, E.base(r, latency=False), *ex, {"ours": ov}, seed=sd, scheme=v))
            for v in V3 for fx, ov in FIXSETS.items() for cn, (r, ex) in SB_COND.items() for sd in TUNE]


def sb_report(res):
    rows = []
    for v in V3:
        for fx in FIXSETS:
            r = dict(version=VL[v], fixes=fx)
            for cn in ("static σ=0", "static σ=0.67"):
                os_ = res.get(("SB", v, fx, cn), [])
                r[f"{cn} h3–4"], r[f"{cn} ci"] = ms([100 * F.h34(o["excess"]) for o in os_])
            os_ = res.get(("SB", v, fx, "drop"), [])
            r["drop 30–60"], r["drop ci"] = ms([100 * float(np.nanmean(o["excess"][STEP + 180:STEP + 360])) for o in os_])
            r["n"] = len(os_)
            rows.append(r)
    df = pd.DataFrame(rows)
    save("tab_stageB", df)
    pd.set_option("display.width", 250)
    print("tuning seeds 1000-1002 (n = 3), mean ± 95% CI")
    print(df.round(2).to_string(index=False))


# ============================================================================================== reducer
_reduce0 = F._reduce


def reduce_fix(path):
    """final._reduce plus the drift-lemma records and users' latency at the attacker's relays."""
    import pickle
    r = _reduce0(path)
    if "error" in r:
        return r
    with open(path, "rb") as f:
        o = pickle.load(f)
    wl = (o.get("scheme_stats") or {}).get("wlog") or []
    if wl and "userlat_A" in wl[0]:
        r["userlat_A"] = np.array([w.get("userlat_A", np.nan) for w in wl], float)
        r["userlat_all"] = np.array([w.get("userlat_all", np.nan) for w in wl], float)
    for pos in ("mid", "exit"):
        d = [w[f"drift_{pos}"] for w in wl if f"drift_{pos}" in w]
        if d:
            r[f"drift_{pos}"] = d
            r[f"drift_{pos}_idx"] = [i for i, w in enumerate(wl) if f"drift_{pos}" in w]
    if "guess" in o and "guess" not in r:
        r["guess"] = o["guess"]
    if wl and "ref_mid_avg" in wl[-1]:
        r["ref_mid_avg"] = np.asarray(wl[-1]["ref_mid_avg"], float)
    if "lat_hist" in o and "lat_hist" not in r:
        r["lat_hist"] = o["lat_hist"]
    return r


F._reduce = reduce_fix


# ============================================================================================== Stage C
BEST = "ours_a"          # unused: the full suite runs for all three versions (the decision table needs (a), (b), (c))
FIXKEY = "A1 only"       # Stages B/B2 (tuning seeds): A1 costs nothing; every geo-cap variant costs 0.7-4 points of
                         # static excess and leaves most of the spoofing gain, so A2 is not in the fix set
GEOCAP = A2L             # the strongest cap against spoofing in Stage B2 (per leg, 24 h), used in C1 only
LOGS = {"drift_log": True, "att_lat_log": True}
CLUSTER = E.CLUSTER
ADV_CAP = F.ADV_CAP
PSCALE = 0.44 / 1.02                                # probe load scaled to the real network's share (analytic, Stage 0)


def fx(extra=None):
    return dict(FIXSETS[FIXKEY], **LOGS, **(extra or {}))


def C1_ATT():
    out = [("none (fair share)", {"kind": "passive", "frac": 0.05}, fx()),
           ("none (fair share), geo cap", {"kind": "passive", "frac": 0.05}, fx(GEOCAP)),
           ("favour-new, worst case (first exchange)", {"kind": "favor_new", "frac": 0.05}, fx({"probe_timing": "first_exchange"}))]
    for f in (0.05, 0.2, 0.5):
        out.append((f"favour-new f={f:g}, lifetime timing", {"kind": "favor_new", "frac": 0.05, "favor_f": f}, fx()))
    for sp in (50.0, 100.0):
        out.append((f"geo spoof +{sp:g} ms, geo cap", {"kind": "passive", "frac": 0.05, "geo_spoof_ms": sp}, fx(GEOCAP)))
        out.append((f"geo spoof +{sp:g} ms, no geo cap", {"kind": "passive", "frac": 0.05, "geo_spoof_ms": sp}, fx()))
    return out


def c1_cfgs():
    return [(("C1", v, nm), F.build(SC, E.base(R4H, latency=False), F.S067, {"adversary": adv}, {"ours": ov}, seed=sd, scheme=v))
            for nm, adv, ov in C1_ATT() for v in V3 for sd in SEEDS]


STRAT = dict(F.STRAT)
GAMEC = [("drop φ=0.05", {"kind": "drop_fraction", "frac": 0.05, "phi": 0.05}),
         ("drop φ=0.2", {"kind": "drop_fraction", "frac": 0.05, "phi": 0.2}),
         ("drop φ=0.5", {"kind": "drop_fraction", "frac": 0.05, "phi": 0.5}),
         ("selective DoS", {"kind": "selective_dos", "frac": 0.05})]


def c2_versions():
    return list(V3)


def c2_cfgs():
    out = []
    for v in c2_versions():
        for lab, sg in F.SIGMAS:
            for sd in SEEDS:
                ov = fx({"list_log": True}) if lab == "0.67" else fx()
                out.append((("C2", v, "eff", lab), F.build(SC, E.base(R4H), {"directory": {"mismatch_sigma": sg}}, {"ours": ov},
                                                           seed=sd, scheme=v)))
        for cond, ov in (("drop", {**F.STEPC, **F.S067}), ("switch", {**F.SWITCH, **F.S067})):
            for sd in SEEDS:
                out.append((("C2", v, cond), F.build(SC, E.base(latency=False), ov, {"ours": fx()}, seed=sd, scheme=v)))
        for beta in (0.0, 0.2):
            for sd in SEEDS:
                out.append((("C2", v, "long", beta), F.build(SC, E.base(R12H, latency=False), F.SWITCH, F.S067,
                                                             {"adversary": dict(ADV_CAP, beta_ch=beta)}, {"ours": fx()}, seed=sd, scheme=v)))
        for st, sov in [("honest", {"beta_ch": 0.0})] + list(STRAT.items()):
            for sd in SEEDS:
                out.append((("C2", v, "cap", st), F.build(SC, E.base(F.R6H, latency=False), F.S067, {"adversary": dict(ADV_CAP, **sov)},
                                                          {"ours": fx({"capture_log": True})}, seed=sd, scheme=v)))
        for n in CLUSTER:
            for sd in SEEDS:
                out.append((("C2", v, "mf", n), F.build(SC, E.base(R4H, latency=False), F.S067,
                                                        {"adversary": {"kind": "mirageflow", "frac": 0.05, "cluster_n": n}},
                                                        {"ours": fx()}, seed=sd, scheme=v)))
        for nm, adv in GAMEC:
            for sd in SEEDS:
                out.append((("C2", v, "game", nm), F.build(SC, E.base(R4H, latency=False), F.S067, {"adversary": adv},
                                                           {"ours": fx()}, seed=sd, scheme=v)))
    return out


def c3_cfgs():
    out = []
    for v in c2_versions():
        for lab, sg in (("0", 0.0), ("0.67", 0.67)):
            for sd in SEEDS:
                out.append((("C3", v, lab), F.build(SC, E.base(R4H, latency=False), {"directory": {"mismatch_sigma": sg}},
                                                    {"ours": fx({"probe_size": 0.0366 * PSCALE})}, seed=sd, scheme=v)))
    return out


SBWS_AVG = {"sbws": {"avg_days": 5.0}}


def c4_cfgs():
    out = []
    for g, gov in (("consensus guards", {}), ("own guards", OWN)):
        for lab, sg in F.SIGMAS:
            for sd in SEEDS:
                out.append((("C4", g, "eff", lab), F.build(SC, E.base(R4H), {"directory": {"mismatch_sigma": sg}}, SBWS_AVG, gov,
                                                           seed=sd, scheme="sbws")))
        for cond, ov in (("drop", {**F.STEPC, **F.S067}), ("switch", {**F.SWITCH, **F.S067})):
            for sd in SEEDS:
                out.append((("C4", g, cond), F.build(SC, E.base(latency=False), ov, SBWS_AVG, gov, seed=sd, scheme="sbws")))
    for sd in SEEDS:
        out.append((("C4", "consensus guards", "long"), F.build(SC, E.base(R12H, latency=False), F.SWITCH, F.S067,
                                                                {"adversary": dict(ADV_CAP, beta_ch=0.0)}, SBWS_AVG, seed=sd, scheme="sbws")))
    for n in CLUSTER:
        for sd in SEEDS:
            out.append((("C4", "consensus guards", "mf", n), F.build(SC, E.base(R4H, latency=False), F.S067,
                                                                     {"adversary": {"kind": "mirageflow", "frac": 0.05, "cluster_n": n}},
                                                                     SBWS_AVG, seed=sd, scheme="sbws")))
    return out


def c5_cfgs():
    out = []
    for v in c2_versions():
        for arm, ov in (("probes", fx()), ("self-report", fx({"readings": "self_report"}))):
            for sd in SEEDS:
                out.append((("C5", v, arm), F.build(SC, E.base(R4H, latency=False), F.S067,
                                                    {"adversary": {"kind": "internal_buffer", "frac": 0.05}}, {"ours": ov},
                                                    seed=sd, scheme=v)))
    return out


def c_cfgs():
    return c1_cfgs() + c2_cfgs() + c3_cfgs() + c4_cfgs() + c5_cfgs()


def c_report(res):
    from . import fix_report
    fix_report.report(res)


def sb2_cfgs():
    return [(("SB2", v, fx_, cn), F.build(SC, E.base(r, latency=False), *ex, {"ours": FIXSETS[fx_]}, seed=sd, scheme=v))
            for v in V3 for fx_ in SB2_SETS for cn, (r, ex) in SB2_COND.items() for sd in TUNE]


def sb2_report(res):
    rows = []
    for v in V3:
        for fx_ in SB2_SETS:
            r = dict(version=VL[v], fixes=fx_)
            os_ = res.get(("SB2", v, fx_, "static σ=0.67"), [])
            r["static σ=0.67 h3–4"], r["ci"] = ms([100 * F.h34(o["excess"]) for o in os_])
            os_ = res.get(("SB2", v, fx_, "drop"), [])
            r["drop 30–60"], r["drop ci"] = ms([100 * float(np.nanmean(o["excess"][STEP + 180:STEP + 360])) for o in os_])
            os_ = res.get(("SB2", v, fx_, "geo +50 ms"), [])
            r["geo+50 mid share"], r["mid ci"] = ms([100 * float(np.nanmean(o["att_mid"][3 * R1H:])) for o in os_])
            r["geo+50 exit share"] = ms([100 * float(np.nanmean(o["att_exit"][3 * R1H:])) for o in os_])[0]
            r["capacity"] = F.cap_of(os_) if os_ else np.nan
            rows.append(r)
    df = pd.DataFrame(rows)
    save("tab_stageB2", df)
    pd.set_option("display.width", 250)
    print("tuning seeds 1000-1002 (n = 3), mean ± 95% CI")
    print(df.round(2).to_string(index=False))


# ============================================================================================== C6 / C8: own guards for Ours
COND4 = {"σ=0": (R4H, [{"directory": {"mismatch_sigma": 0.0}}], True), "σ=0.67": (R4H, [F.S067], True),
         "switch": (R2H, [F.SWITCH, F.S067], False), "drop": (R2H, [F.STEPC, F.S067], False)}
WARM_SIG = {"σ=0": 0.0, "σ=0.25": 0.25, "σ=0.5": 0.5, "σ=0.67": 0.67, "switch": 0.67, "drop": 0.67}


def gw_list(v):
    return [float(f"{x:.6g}") for x in v]


def warm_cfg(v, ov, sg, sd):
    """4-h static run on the same seed whose time-averaged middle reference becomes Ours' guard weights (the design's
    30-day average in steady state)."""
    return F.build(SC, E.base(R4H, latency=False), {"directory": {"mismatch_sigma": sg}}, {"ours": dict(ov, ref_avg_log=True)},
                   seed=sd, scheme=v)


def own_guard_runs(tag, items, seeds, jobs, conds):
    """items: [(version, label, ov)]; runs warm-ups, then each condition with guards from the warm-up average."""
    wcf = [((tag, "warm", v, nm, sg), warm_cfg(v, ov, sg, sd)) for v, nm, ov in items for sg in sorted(set(WARM_SIG[c] for c in conds))
           for sd in seeds]
    wres = F.run(wcf, jobs)
    gw = {}
    for (t_, _, v, nm, sg), os_ in wres.items():
        for o in os_:
            gw[(v, nm, sg, o["cfg"]["seed"])] = gw_list(o["ref_mid_avg"])
    out = []
    for v, nm, ov in items:
        for c in conds:
            sg = WARM_SIG[c]
            r, ex, lat = COND4[c] if c in COND4 else (R4H, [{"directory": {"mismatch_sigma": sg}}], True)
            for sd in seeds:
                out.append(((tag, v, nm, c), F.build(SC, E.base(r, latency=lat), *ex, {"ours": dict(ov, guard_weights=gw[(v, nm, sg, sd)])},
                                                     seed=sd, scheme=v)))
    return out


def summarize(os_, cond):
    if not os_:
        return {}
    r = {}
    if cond.startswith("σ"):
        r["excess"] = ms([100 * F.h34(o["excess"]) for o in os_])
        if "lat_hist" in os_[0] and os_[0]["lat_hist"] is not None:
            r["p50"] = ms([E.lat_q(o, .5) for o in os_])
            r["p90"] = ms([E.lat_q(o, .9) for o in os_])
            r["overloaded"] = ms([100 * E.frac_slow(o, 25.0) for o in os_])
            r["_p50s"] = {o["cfg"]["seed"]: E.lat_q(o, .5) for o in os_}
            r["_p90s"] = {o["cfg"]["seed"]: E.lat_q(o, .9) for o in os_}
    elif cond == "switch":
        r["excess"] = ms([100 * float(np.nanmean(o["excess"][R1H // 2:])) for o in os_])
    elif cond == "drop":
        r["excess"] = ms([100 * float(np.nanmean(o["excess"][STEP + 180:STEP + 360])) for o in os_])
        pre = [float(np.nanmean(o["excess"][STEP - 72:STEP])) for o in os_]
        rec = [F.recovery_min(np.asarray(o["excess"]), p) for o, p in zip(os_, pre)]
        rr = [x for x in rec if not np.isnan(x)]
        r["recovery"] = ms(rr) if rr else (np.nan, np.nan)
        r["recovered"] = f"{len(rr)}/{len(os_)}"
    return r


def c6_run(jobs):
    """C6: Ours with guards from its own averaged middle reference, report seeds, all three versions."""
    conds = ["σ=0", "σ=0.25", "σ=0.5", "σ=0.67", "switch", "drop"]
    items = [(v, "own guards", fx()) for v in V3]
    res = F.run(own_guard_runs("C6", items, SEEDS, jobs, conds), jobs)
    return {(v, c): summarize(res.get(("C6", v, "own guards", c), []), c) for v in V3 for c in conds}


HL = [None, 2, 5, 10]


def c8_items(v, hl, own, scaled):
    ov = fx()
    if hl is not None:
        ov["baseline_halflife"] = hl
    if scaled:
        ov["probe_size"] = 0.0366 * PSCALE
    return ov


def c8_score(d):
    return float(np.mean([d[c]["excess"][0] for c in COND4]))


def c8_eval(tag, combos, seeds, jobs):
    """combos: [(version, hl, own, scaled)] -> {combo: {cond: summary}}"""
    cons = [((tag, v, f"hl={hl},own={own},scaled={sc_}", c), F.build(SC, E.base(COND4[c][0], latency=COND4[c][2]), *COND4[c][1],
                                                                      {"ours": c8_items(v, hl, own, sc_)}, seed=sd, scheme=v))
            for v, hl, own, sc_ in combos if not own for c in COND4 for sd in seeds]
    owns = own_guard_runs(tag, [(v, f"hl={hl},own={own},scaled={sc_}", c8_items(v, hl, own, sc_)) for v, hl, own, sc_ in combos if own],
                          seeds, jobs, list(COND4))
    res = F.run(cons + owns, jobs)
    return {(v, hl, own, sc_): {c: summarize(res.get((tag, v, f"hl={hl},own={own},scaled={sc_}", c), []), c) for c in COND4}
            for v, hl, own, sc_ in combos}


def c8_run(jobs):
    import json
    log = {}
    # (a) half-life sweep on tuning seeds
    ra = c8_eval("C8a", [(v, hl, False, False) for v in V3 for hl in HL], TUNE, jobs)
    best = {v: min(HL, key=lambda hl: c8_score(ra[(v, hl, False, False)])) for v in V3}
    print("C8a tuning: mean of (σ0, σ0.67, switch, drop) excess per half-life:")
    for v in V3:
        print("  ", VL[v], {str(hl): round(c8_score(ra[(v, hl, False, False)]), 2) for hl in HL}, "-> best", best[v])
    # (b) combos on tuning seeds with the best half-life
    combos = [(v, best[v], own, sc_) for v in V3 for own in (False, True) for sc_ in (False, True)]
    rb = c8_eval("C8b", combos, TUNE, jobs)
    rb.update(ra)
    base = {v: c8_score(ra[(v, None, False, False)]) for v in V3}
    helpful = []
    print("C8b tuning: combos (best half-life, own guards, probe load 0.44 %):")
    for k in combos:
        sc = c8_score(rb[k])
        print("  ", VL[k[0]], k[1:], round(sc, 2), "(A1-only baseline", round(base[k[0]], 2), ")")
        if sc < base[k[0]] - 1e-9:
            helpful.append(k)
    # levers that help on tuning seeds -> report seeds (always include the plain A1 setting for the paired comparison)
    rep_combos = sorted(set(helpful) | {(v, None, False, False) for v in V3}, key=str)
    rc = c8_eval("C8c", rep_combos, SEEDS, jobs)
    return dict(tune_a=ra, tune_b=rb, best=best, helpful=helpful, report=rc)


# ============================================================================================== main
STAGES = {"0": (s0_cfgs, s0_report), "B": (sb_cfgs, sb_report), "B2": (sb2_cfgs, sb2_report), "C": (c_cfgs, c_report)}
SEC2H = dict(F.SEC2H, sbws=6, flashflow=6, peerflow=6, ours_c1=26, ours_a=26, ours_b=26)


def estimate(stage, jobs):
    cs = [c for _, c in STAGES[stage][0]()]
    todo = [c for c in cs if not os.path.exists(os.path.join(common.CACHE, common._key(c) + ".pkl"))]
    sec = sum(c["time"]["rounds"] / R2H * SEC2H.get(c["scheme"], 6) for c in todo)
    print(f"stage {stage}: {len(todo)} of {len(cs)} runs to do, ≈ {sec / jobs / 60:.0f} min on {jobs} workers")


def main_c68(jobs):
    import pickle
    os.makedirs(DATAD, exist_ok=True)
    out = {"C6": c6_run(jobs), "C8": c8_run(jobs)}
    with open(os.path.join(DATAD, "c6_c8_summary.pkl"), "wb") as f:
        pickle.dump(out, f)
    from . import fix_report
    fix_report.report_c68(out)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--stage", required=True)
    ap.add_argument("--jobs", type=int, default=11)
    ap.add_argument("--estimate", action="store_true")
    a = ap.parse_args()
    if a.stage == "C68":
        main_c68(a.jobs)
        return
    estimate(a.stage, a.jobs)
    if a.estimate:
        return
    cfgs, rep = STAGES[a.stage]
    res = F.run(cfgs(), a.jobs)
    rep(res)


if __name__ == "__main__":
    main()
