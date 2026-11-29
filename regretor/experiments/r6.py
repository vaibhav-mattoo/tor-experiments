"""Round 5: recalibration to real tor (Shadow) and the path-minimum reading. R1 queue model, R3 decision, R4 probe size,
R5 guard fairness, R6 final campaign, R7 outputs. Fresh cache results/cache_r5 (cached baseline runs with identical
configs are hard-linked from earlier caches); outputs results/data/r5/, results/figures/r5/.

python -m regretor.experiments.r6 --item rules
python -m regretor.experiments.r6 --item R3 --jobs 11
"""
import argparse
import json
import os

import numpy as np
import pandas as pd

from . import common
from . import eval as E
from . import final as F
from . import fix as X
from . import r3
from . import r4
from . import r4_report as RR
from . import r5 as C

common.CACHE = os.path.join(common.RESULTS, "cache_r5")
r4.OLD_CACHES = [os.path.join(common.RESULTS, d) for d in ("cache_final2", "cache_r3", "cache_fix", "cache_overnight", "cache_final")]
OUT = os.path.join(common.DATA_DIR, "r5")
FIGD = os.path.join(common.FIG_DIR, "r5")
STATE = os.path.join(OUT, "choices.json")
W6, R1H, R2H, R4H, R6H, R12H, STEP = r4.W6, r4.R1H, r4.R2H, r4.R4H, r4.R6H, r4.R12H, r4.STEP
TUNE, SEEDS = r4.TUNE, r4.SEEDS
S10, S5, S3, S2 = SEEDS, SEEDS[:5], SEEDS[:3], SEEDS[:2]
SC, SCO = r4.SC, r4.SCO
ms, cell, md_table, paired, osumm = r4.ms, r4.cell, r4.md_table, r4.paired, r4.osumm
WFIT = json.load(open(os.path.join(OUT, "w_fit.json")))
Q = {"queue": {"model": "shadow", "w_rho": WFIT["w_rho"], "w_s": WFIT["w_s"]}}
FIXG = {"baseline_guard_redraw": "never"}
FF1H = {"flashflow": {"stagger": True, "period_h": 1.0, "publish_h": 1.0}}
CAPACITY_ACC = 9.94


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


def report(name, lines):
    os.makedirs(OUT, exist_ok=True)
    open(os.path.join(OUT, name + ".md"), "w").write("\n".join(lines) + "\n")
    print("\n".join(lines))


def run(groups, jobs):
    return r4.run(groups, jobs)


# ---------------------------------------------------------------------------------------------- versions
def frozen_ov():
    """The frozen final version (final2, incl. the share floor)."""
    st = json.load(open(os.path.join(r4.OUT, "choices.json")))
    ov = dict(r4.D6[1])
    ov = r4.with_guard(ov, st.get("p1_guard", r4.GUARD["current"]))
    ov["cover_r"] = int(st["p2_r"])
    if st.get("p3_clip"):
        ov["ref_clip"] = True
    ov["eta"] = float(st.get("p4_eta", 1.0))
    if st.get("c5_adopt"):
        ov["share_floor"] = True
    return ov


def pathmin(E_h, cap=True):
    o = dict(frozen_ov(), reading="pathmin", pm_E=int(E_h))
    if not cap:
        o["pm_cap"] = False
    return o


def chosen_ov():
    st = state()
    if "r3_choice" not in st:
        raise SystemExit("run R3 first")
    return dict(st["r3_spec"])


def ours(ov, cond, sd, scale=SC, extra=(), logs=None):
    return r4.ours(ov, cond, sd, scale=scale, extra=tuple(extra) + (Q,), logs=logs)


INFL = {"kind": "inflate_baseline", "frac": 0.05, "D_ms": 150.0, "until": 2 * R1H}


def favp(a):
    return {"kind": "favor_probes", "frac": 0.05, "tpr": a, "fpr": 0.1}


# ---------------------------------------------------------------------------------------------- baselines
BASES = [("flashflow", "FlashFlow (24 h, all at once)", [X.OWN]),
         ("ff1h", "FlashFlow (hourly, staggered)", [FF1H, X.OWN]),
         ("peerflow", "PeerFlow", [X.OWN]),
         ("sbws", "Tor (sbws, 5-day averaging)", [{"sbws": {"avg_days": 5.0}}, X.OWN]),
         ("vanilla", "Tor (fixed weights)", [])]
BNAME = {k: n for k, n, _ in BASES}
BSCHEME = {"ff1h": "flashflow"}
GUARDS = {"ours": "own (learned)", "flashflow": "own", "ff1h": "own", "peerflow": "own", "sbws": "own", "vanilla": "consensus"}


def bcfg(k, cond, sd, latency, fixed_guards=False, rounds=None):
    """Baseline config. latency=False reproduces the cached configs exactly (excess reused); latency=True adds the
    Shadow queue model (only latency differs, check R1)."""
    extra = [dict(e) for e in dict((kk, ex) for kk, _, ex in BASES)[k]]
    if fixed_guards and k != "vanilla":
        extra.append(FIXG)
    sch = BSCHEME.get(k, k)
    lt = {"metrics": {"lat_hist_from": r3.late_from(cond) if cond != "switch" else C.FIRST, "joint_opt": True}}
    q = [Q] if latency else []
    if cond.startswith("σ"):
        return F.build(SC, E.base(rounds or R4H, latency=True), {"directory": {"mismatch_sigma": r3.SIG[cond]}}, lt, *q, *extra, seed=sd, scheme=sch)
    if cond == "switch":
        return F.build(SC, E.base(rounds or R2H, latency=True), C.SWITCHA, F.S067, lt, *q, *extra, seed=sd, scheme=sch)
    if cond == "drop":
        return F.build(SC, E.base(rounds or R2H, latency=True), F.STEPC, F.S067, lt, *q, *extra, seed=sd, scheme=sch)
    raise ValueError(cond)


def cached_base(k, cond, sd):
    """The exact cached baseline configs of the frozen campaign (excess identical under the new queue model)."""
    if k in ("flashflow", "peerflow"):
        return [cf for (_, _, c_), cf in r3.ff_cfgs("x", [cond], [sd], scheme=k, joint=True)][0]
    if k == "sbws":
        return [cf for (_, _, c_), cf in r4.base_cfgs("x", "sbws", [cond], [sd])][0]
    if k == "vanilla":
        return [cf for (_, _, c_), cf in r4.base_cfgs("x", "vanilla", [cond], [sd])][0]
    if k == "ff1h":
        # C3 runs exist for σ=0.67 only; other σ are run here (cheap; FlashFlow measures true capacity)
        return bcfg("ff1h", cond, sd, latency=False)
    raise ValueError(k)


# ---------------------------------------------------------------------------------------------- rules
RULES = {
    "R1": "Reuse every cached baseline excess number if a FlashFlow seed (static σ = 0.67) rerun with the Shadow queue model has "
          "identical load and excess series (only latency differs). Result: identical (results/data/r5/r1_check.json).",
    "R3": "Main arms pathmin E = 6 h and E = 24 h (Shadow queue model, tuning seeds). Choose the main arm with the lower static "
          "σ = 0.67 joint excess among those that (i) are within 1 pp of FlashFlow (own guards; cached, excess unchanged), (ii) recover "
          "(old metric, 30-min pre-drop window) in all seeds, (iii) have extreme-capture share (β = 0.2) ≤ 9.94 + 1.5 %, (iv) have no "
          "relay stuck idle-looking more than 1 h after cold start (an hour h ≥ 2 from the start of the run in which a relay's true mean "
          "utilisation is ≥ 0.9 and the committee's median ρ̂ of it is < 0.3; 0 such relay-hours in all seeds), and (v) under baseline "
          "inflation (+150 ms for the first 2 h) keep the attacker's mean middle/exit share over hours 2–8 ≤ 2× its capacity share. If "
          "neither passes, the one meeting more conditions (ties: lower joint excess).",
    "R4": "Report only (chosen arm, static σ = 0.67, tuning seeds): probe size ×1 and ×10.",
    "R5": "Report only (drop, 5 report seeds): guards fixed in the measurement phase for every scheme vs every scheme re-drawing all "
          "clients' guards hourly from its own guard weights.",
}


# ---------------------------------------------------------------------------------------------- R3
R3_TESTS = ["σ=0.67", "drop", "cap", "infl", "favp0.8", "favp0.95"]


def r3_cfg(ov, test, sd):
    if test == "σ=0.67":
        return ours(ov, "σ=0.67", sd, logs={"idle_log": True})
    if test == "drop":
        return ours(ov, "drop", sd)
    if test == "cap":
        return ours(ov, ("cap", {"byz_strategy": "extreme"}), sd)
    if test == "infl":
        return ours(ov, ("adv", INFL), sd)
    if test.startswith("favp"):
        return ours(ov, ("adv", favp(float(test[4:]))), sd)
    raise ValueError(test)


def idle_stuck(o):
    wl = o.get("_idle")
    if not wl:
        return np.nan, np.nan
    n = 0
    tot_first = 0
    for h, (tr, med) in enumerate(wl):
        tr, med = np.asarray(tr, float), np.asarray(med, float)
        if h >= 1:
            n += int(np.sum((tr >= 0.9) & np.isfinite(med) & (med < 0.3)))
        if h == 0:
            tot_first = int(np.sum(tr >= 1.0))
    return n, tot_first


def r3_run(jobs):
    set_state(rules=RULES)
    arms = [("pathmin E = 6 h", pathmin(6)), ("pathmin E = 24 h", pathmin(24))]
    groups = [(("R3", nm, t), r3_cfg(ov, t, sd)) for nm, ov in arms for t in R3_TESTS for sd in TUNE]
    groups += [(("R3", "coordinate reading", "σ=0.67"), r3_cfg(frozen_ov(), "σ=0.67", sd)) for sd in TUNE]
    groups += [(("R3", "pathmin E = 24 h, no cap", "σ=0.67"), r3_cfg(pathmin(24, cap=False), "σ=0.67", sd)) for sd in TUNE]
    groups += [(("R3ff", sd), cached_base("flashflow", "σ=0.67", sd)) for sd in TUNE]
    res = run(groups, jobs)
    ff = ms([100 * F.h34(o["excess_joint"]) if False else 100 * float(np.nanmean(o["excess_joint"][3 * R1H:R4H])) for sd in TUNE for o in res.get(("R3ff", sd), [])])
    rows, M = [], {}
    for nm in ["pathmin E = 6 h", "pathmin E = 24 h", "coordinate reading", "pathmin E = 24 h, no cap"]:
        g = lambda t: res.get(("R3", nm, t), [])
        s67 = osumm(g("σ=0.67"), "σ=0.67")
        r = {"arm": nm, "static σ=0.67 joint (%)": cell(s67.get("excess_j")), "p90 RTT (s)": cell(s67.get("p90 h3-4"), 3),
             "RTT > 25 s (%)": cell(s67.get("overloaded h3-4")), "static old (%)": cell(s67.get("excess"))}
        st = [idle_stuck(o) for o in g("σ=0.67")]
        r["stuck idle-looking relay-hours (h ≥ 2), per seed"] = str([x[0] for x in st])
        r["relays overloaded in hour 1, per seed"] = str([x[1] for x in st])
        m = {"j": s67.get("excess_j", (np.nan,))[0], "stuck": sum(x[0] for x in st if np.isfinite(x[0])) if st else np.nan}
        if g("drop"):
            d = g("drop")
            r["drop 30–60 joint / old (%)"] = f"{cell(ms([100 * np.nanmean(o['excess_joint'][W6 + STEP + 180:W6 + STEP + 360]) for o in d]))} / " \
                                              f"{cell(ms([100 * np.nanmean(o['excess'][W6 + STEP + 180:W6 + STEP + 360]) for o in d]))}"
            r["recovery old (min) [seeds]"] = C.rec_cell(d, W6 + STEP, "excess")
            m["rec_all"] = all(np.isfinite(C.recovery(np.asarray(o["excess"], float), W6 + STEP)) for o in d)
        if g("cap"):
            cp = ms([F.share(o, slice(W6 + R1H, None)) for o in g("cap")])
            r["extreme capture β=0.2 (%)"] = cell(cp)
            m["cap"] = cp[0]
        if g("infl"):
            os_ = g("infl")
            capA = F.cap_of(os_)
            sh = ms([100 * float(np.nanmean(o["att"][2 * R1H:])) for o in os_])
            r["baseline inflation: attacker share h2–8 / capacity (%)"] = f"{cell(sh)} / {capA:.2f}"
            m["infl"] = sh[0] / capA
        for a in ("0.8", "0.95"):
            os_ = g("favp" + a)
            if os_:
                r[f"favour probes a={a}: middle / exit share (%)"] = f"{cell(ms([100 * np.nanmean(o['att_mid'][W6:]) for o in os_]))} / " \
                                                                   f"{cell(ms([100 * np.nanmean(o['att_exit'][W6:]) for o in os_]))}"
                r[f"favour probes a={a}: joint excess (%)"] = cell(ms([100 * np.nanmean(o["excess_joint"][W6:]) for o in os_]))
        rows.append(r)
        M[nm] = m
    df = pd.DataFrame(rows).fillna("")
    save("tab_r3_decision", df)
    passes = {}
    for nm in ("pathmin E = 6 h", "pathmin E = 24 h"):
        m = M[nm]
        c = [m["j"] <= ff[0] + 1.0, bool(m.get("rec_all")), m.get("cap", np.inf) <= CAPACITY_ACC + 1.5, m.get("stuck", 1) == 0, m.get("infl", np.inf) <= 2.0]
        passes[nm] = c
    ok = [nm for nm, c in passes.items() if all(c)]
    if ok:
        choice = min(ok, key=lambda n: M[n]["j"])
        why = "passes all five conditions" + (" (both pass; lower joint excess)" if len(ok) == 2 else "")
    else:
        choice = max(passes, key=lambda n: (sum(passes[n]), -M[n]["j"]))
        why = f"neither passes all five; the one meeting more ({sum(passes[choice])}/5; ties by joint excess)"
    spec = dict(dict(arms)[choice])
    set_state(r3_choice=choice, r3_spec=spec, r3_why=why, r3_conditions={k: [bool(x) for x in v] for k, v in passes.items()}, r3_ff_joint=ff[0])
    lines = ["# R3: reading decision (tuning seeds 1000–1002; Shadow queue model)\n", f"Rule (pre-registered): {RULES['R3']}\n",
             f"FlashFlow (own guards) static σ = 0.67 joint excess: {ff[0]:.2f} % (cached; unchanged under the new queue model).\n",
             "Conditions (i)–(v): " + "; ".join(f"{k}: {['yes' if x else 'no' for x in v]}" for k, v in passes.items()) + "\n",
             f"**Choice: {choice}** — {why}.\n", md_table(df)]
    report("R3_REPORT", lines)


# ---------------------------------------------------------------------------------------------- R4
def r4_run(jobs):
    ov = chosen_ov()
    ps = ov.get("probe_size", 0.0366 * r4.PSCALE_REAL if hasattr(r4, "PSCALE_REAL") else 0.0034)
    arms = [("probe size ×1", ov), ("probe size ×10", dict(ov, probe_size=10 * ps))]
    res = run([(("R4", nm), ours(o, "σ=0.67", sd)) for nm, o in arms for sd in TUNE], jobs)
    rows = []
    for nm, o in arms:
        s = osumm(res.get(("R4", nm), []), "σ=0.67")
        rows.append({"arm": nm, "probe_size": o["probe_size"], "static σ=0.67 joint (%)": cell(s.get("excess_j")), "old (%)": cell(s.get("excess")),
                     "probe share of simulated traffic (%)": cell(ms([100 * x["probe_frac"] for x in res.get(("R4", nm), [])]), 3)})
    df = pd.DataFrame(rows)
    save("tab_r4_probe_size", df)
    report("R4_REPORT", ["# R4: probe-size sensitivity (chosen arm, static σ = 0.67, tuning seeds)\n", f"Rule: {RULES['R4']}\n", md_table(df)])


# ---------------------------------------------------------------------------------------------- R5
def r5_cfgs():
    ov = chosen_ov()
    out = []
    for sd in S5:
        out.append((("R5", "ours", "fixed"), ours(ov, "drop", sd)))
        out.append((("R5", "ours", "hourly"), ours(dict(ov, guard_warm=10 ** 9), "drop", sd)))
        for k in ("flashflow", "ff1h", "peerflow"):
            for var, g in (("fixed", FIXG), ("hourly", {"baseline_guard_redraw": "hourly"})):
                ex = [dict(e) for e in dict((kk, e_) for kk, _, e_ in BASES)[k]] + [g]
                out.append((("R5", k, var), F.build(SC, E.base(R4H, latency=False), F.STEPC, F.S067, {"metrics": {"joint_opt": True}}, *ex,
                                                    seed=sd, scheme=BSCHEME.get(k, k))))
    return out


def r5_run(jobs):
    res = run(r5_cfgs(), jobs)
    rows = []
    for k in ("ours", "flashflow", "ff1h", "peerflow"):
        for var in ("fixed", "hourly"):
            os_ = res.get(("R5", k, var), [])
            st = W6 + STEP if k == "ours" else STEP
            w = slice(st + 180, st + 360)
            rows.append({"scheme": "Ours" if k == "ours" else BNAME[k], "guards in the measurement phase": "fixed" if var == "fixed" else "re-drawn hourly",
                         "30–60 min after drop, joint / old (%)": f"{cell(ms([100 * np.nanmean(o['excess_joint'][w]) for o in os_]))} / "
                                                                 f"{cell(ms([100 * np.nanmean(o['excess'][w]) for o in os_]))}",
                         "recovery joint (min) [seeds]": C.rec_cell(os_, st, "excess_joint"), "recovery old (min) [seeds]": C.rec_cell(os_, st, "excess")})
    df = pd.DataFrame(rows)
    save("tab_r5_guard_fairness", df)
    report("R5_REPORT", ["# R5: guard fairness (drop, 5 report seeds; Ours: measurement phase after the 6-h warm-up; baselines: 4-h runs)\n",
                         f"Rule: {RULES['R5']}\n", md_table(df)])


# ---------------------------------------------------------------------------------------------- main
_red = F._reduce


def reduce_r6(path):
    import pickle
    r = _red(path)
    if "error" in r:
        return r
    with open(path, "rb") as f:
        o = pickle.load(f)
    wl = (o.get("scheme_stats") or {}).get("wlog") or []
    il = [w["idle_h"] for w in wl if "idle_h" in w]
    if il:
        r["_idle"] = il
    return r


F._reduce = reduce_r6


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--item", required=True)
    ap.add_argument("--jobs", type=int, default=11)
    a = ap.parse_args()
    os.makedirs(OUT, exist_ok=True)
    if a.item == "rules":
        set_state(rules=RULES)
        print(json.dumps(RULES, indent=1, ensure_ascii=False))
        return
    {"R3": r3_run, "R4": r4_run, "R5": r5_run}[a.item](a.jobs)


if __name__ == "__main__":
    main()
