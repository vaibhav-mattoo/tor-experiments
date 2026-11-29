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
from . import r4_report as RR  # noqa: F401  (helpers: aligned_switch, regret_seq, cap_seq, savefig, real_ratio)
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


# ---------------------------------------------------------------------------------------------- R6 campaign
REG = dict(r4.REG)
GAMES = [("drop φ=0.2", {"kind": "drop_fraction", "frac": 0.05, "phi": 0.2}), ("drop φ=0.5", {"kind": "drop_fraction", "frac": 0.05, "phi": 0.5}),
         ("selective DoS", {"kind": "selective_dos", "frac": 0.05}),
         ("favour-new f=0.5", {"kind": "favor_new", "frac": 0.05, "favor_f": 0.5}), ("favour-new f=0.8", {"kind": "favor_new", "frac": 0.05, "favor_f": 0.8}),
         ("geo spoof +50 ms", {"kind": "passive", "frac": 0.05, "geo_spoof_ms": 50.0}),
         ("baseline inflation +150 ms (first 2 h)", INFL), ("favour probes a=0.8", favp(0.8)), ("favour probes a=0.95", favp(0.95)),
         ("none (fair share)", {"kind": "passive", "frac": 0.05})]
CAPS10 = [("honest", {"beta_ch": 0.0}), ("persistent", {"byz_strategy": "persistent"}), ("extreme β=0.2", {"byz_strategy": "extreme"})]
CAPS5 = [("bait-and-switch", {"byz_strategy": "bait_switch"}), ("extreme β=0.3", {"byz_strategy": "extreme", "beta_ch": 0.3})]
SIGS = ["σ=0", "σ=0.25", "σ=0.67"]


def ablations(ov):
    return [("final", ov),
            ("− band (no step limit)", dict({k: v for k, v in ov.items() if k != "ref_clip"}, ref_theta_guard=20.0, ref_theta_middle=20.0)),
            ("− median-of-means (k = 1)", dict(ov, mom_k=1)),
            ("− per-path baseline (coordinates)", {k: v for k, v in ov.items() if k not in ("reading", "pm_E", "pm_cap")}),
            ("− coverage", {k: v for k, v in ov.items() if k != "cover_r"}),
            ("− committee-only probing (all relays probe)", dict(ov, committee_size=20000)),
            ("− log-utilisation (delay loss, η = 10)", dict({k: v for k, v in ov.items() if k != "loss"}, eta=10.0))]


def campaign_groups():
    ov = chosen_ov()
    g = []
    # ---- headline, 10 seeds
    for c in SIGS:
        logs = dict(REG, list_log=True, load_log_from=W6, implied_log_from=W6, idle_log=True) if c == "σ=0.67" else \
            (dict(REG, load_log_from=W6, idle_log=True) if c == "σ=0" else {"idle_log": True})
        g += [(("F1", "ours", c), ours(ov, c, sd, logs=logs)) for sd in S10]
        for k, _, _ in BASES:
            g += [(("F1b", k, c), cached_base(k, c, sd)) for sd in S10]
    for k, _, _ in BASES:                                       # latency with the Shadow queue model
        g += [(("F1lat", k, "σ=0.67"), bcfg(k, "σ=0.67", sd, latency=True)) for sd in S10]
    g += [(("F1lat", "flashflow", "σ=0"), bcfg("flashflow", "σ=0", sd, latency=True)) for sd in S10]
    for c in ("switch", "drop"):
        g += [(("F2", "ours", c), ours(ov, c, sd, logs=REG)) for sd in S10]
        for k, _, _ in BASES:
            g += [(("F2b", k, c), bcfg(k, c, sd, latency=True, fixed_guards=True, rounds=R4H if c == "drop" else None)) for sd in S10]
    for nm, a in CAPS10:
        logs = dict(REG, drift_log=True, implied_log_from=W6) if nm == "extreme β=0.2" else {"drift_log": True}
        g += [(("F4", nm), ours(ov, ("cap", a), sd, logs=logs)) for sd in S10]
    # ---- 5 seeds
    for nm, a in CAPS5:
        g += [(("F4", nm), ours(ov, ("cap", a), sd, logs={"drift_log": True})) for sd in S5]
    for nm, a in GAMES:
        g += [(("F7", nm), ours(ov, ("adv", a), sd, logs={"implied_log_from": W6})) for sd in S5]
    mf = {"kind": "mirageflow", "frac": 0.05, "cluster_n": 20}
    g += [(("F8", "ours"), ours(ov, ("adv", mf), sd)) for sd in S5]
    for b, extra in (("flashflow", [X.OWN]), ("sbws", [{"sbws": {"avg_days": 5.0}}, X.OWN])):
        g += [(("F8", b), F.build(SC, E.base(R4H, latency=False), F.S067, {"adversary": mf}, *extra, seed=sd, scheme=b)) for sd in S5]
    g += [(("F3", "ours"), ours(ov, "long12", sd, logs=REG)) for sd in S5]
    for b in ("flashflow", "peerflow"):
        g += [(("F3", b), cf) for (_, bb, _), cf in C.c2_cfgs() if bb == b and cf["time"]["rounds"] == R12H and cf["seed"] in S5]
    # ---- ablation (3 seeds), scaling (2 seeds)
    for nm, a in ablations(ov):
        g += [(("F9", nm, c), ours(a, c, sd)) for c in ("σ=0.67", "drop") for sd in S3]
    for n in (1500, 3000):
        scale, sov = r4.O.scale_ov(n)
        g += [(("F10", n, "ours"), ours(ov, "σ=0.67", sd, scale=scale, extra=(sov,))) for sd in S2]
        g += [(("F10", n, "flashflow"), cf) for c_, cf in r4.r3_d3_ff(n) if c_ == "σ=0.67" and cf["seed"] in S2]
    return g


def campaign_run(jobs):
    """Compute only (in the order headline → 5-seed items → ablation/scaling, by group order within F.run's cost order)."""
    g = campaign_groups()
    order = ["F1", "F1b", "F1lat", "F2", "F2b", "F4", "F7", "F8", "F3", "F9", "F10"]
    for tag in order:
        sub = [x for x in g if x[0][0] == tag]
        print(f"--- {tag}: {len(sub)} configs", flush=True)
        run(sub, jobs)
        os.system("git add results/data/r5/ >/dev/null 2>&1")


# ---------------------------------------------------------------------------------------------- R6 reports
MD = []


def add(title, df, note=""):
    MD.append(f"\n## {title}\n")
    if note:
        MD.append(note + "\n")
    MD.append(md_table(df))


def bwin(cond):
    return slice(3 * R1H, R4H) if cond.startswith("σ") else (slice(C.FIRST, R2H) if cond == "switch" else slice(STEP + 180, STEP + 360))


def bsum(os_, cond, lat=None):
    """Baseline summary: excess (joint, old) from the cached/excess runs; tails from the latency reruns."""
    if not os_:
        return {}
    w = bwin(cond)
    r = {"excess_j": ms([100 * float(np.nanmean(o["excess_joint"][w])) for o in os_]),
         "excess": ms([100 * float(np.nanmean(o["excess"][w])) for o in os_]),
         "_seeds_j": {o["cfg"]["seed"]: 100 * float(np.nanmean(o["excess_joint"][w])) for o in os_}}
    src = lat if lat else os_
    if src and src[0].get("lat_hist_late") is not None and (lat or cond in ("switch", "drop")):
        r.update(r3.rtt_summary(src))
        r["over_relays"] = ms([float(np.sum(o["over_frac_late"] >= 0.25)) for o in src]) if "over_frac_late" in src[0] else None
    if cond == "drop":
        r["rec_j"] = C.rec_cell(os_, STEP, "excess_joint")
        r["rec_o"] = C.rec_cell(os_, STEP, "excess")
    return r


def osum(os_, cond):
    if not os_:
        return {}
    if cond == "switch":
        r = RR.aligned_switch(os_, W6)
    else:
        r = osumm(os_, cond)
    if cond == "drop":
        r["rec_j"] = C.rec_cell(os_, W6 + STEP, "excess_joint")
        r["rec_o"] = C.rec_cell(os_, W6 + STEP, "excess")
    return r


ORDER = ["ours", "flashflow", "ff1h", "peerflow", "sbws", "vanilla"]
NAMES = {"ours": "Ours", **BNAME}


def eff_table(S, conds):
    rows = []
    for k in ORDER:
        for c in conds:
            s = S.get((k, c))
            if not s:
                continue
            r = {"scheme": NAMES[k], "guards": GUARDS[k], "condition": c, "excess, joint (%)": cell(s.get("excess_j")),
                 "p90 RTT, late (s)": cell(s.get("p90 h3-4"), 3), "RTT > 25 s, late (%)": cell(s.get("overloaded h3-4")),
                 "excess, old metric (%)": cell(s.get("excess"))}
            if c == "drop":
                r["recovery joint / old (min) [seeds]"] = f"{s.get('rec_j', '')} / {s.get('rec_o', '')}"
            if k != "ours" and ("ours", c) in S:
                d, p = paired(S[("ours", c)].get("_seeds_j", {}), s.get("_seeds_j", {}))
                r["Ours − scheme, joint"] = f"{d:+.2f} pp, p = {p:.3f}"
            rows.append(r)
    return pd.DataFrame(rows).fillna("")


def drift_both(o):
    """Per-step drift-lemma check with and without the share-floor term."""
    recs = o.get("drift_mid")
    if not recs:
        return None
    P = np.array([r["pibar"] for r in recs]); Pn = np.array([r["pinext"] for r in recs])
    D = np.array([r["d"] for r in recs], float); th = np.array([r["theta"] for r in recs])[:, None]
    Fl = np.array([r.get("floor", np.zeros_like(r["pibar"])) for r in recs], float)
    b0 = np.maximum(P, np.exp(th) * np.nan_to_num(D, nan=np.inf))
    b1 = np.maximum(b0, Fl)
    tol = 1e-9 * np.maximum(P, 1e-12)
    return dict(v0=bool((Pn > b0 + tol).any()), v1=bool((Pn > b1 + tol).any()), f0=float((Pn > b0 + tol).mean()), f1=float((Pn > b1 + tol).mean()),
                maj=float(np.mean([r["maj_fail"] for r in recs])))


def campaign_report(jobs):
    from . import fix_report as R
    g = campaign_groups()
    res = run(g, jobs)
    ov = chosen_ov()
    st = state()
    MD.append(f"# Round-5 campaign (Shadow-calibrated queue model, reading = {st.get('r3_choice')})\n\nVersion: `{SCO}` + `{ov}`\n\n"
              "Queue model: w(ρ) fitted to Shadow (results/data/r5/w_fit.json) for every Ours run and every baseline latency number. Baseline "
              "excess numbers are reused from the frozen campaign's cached runs (check R1: identical under the new queue model); baselines "
              "were rerun with the new queue model only where latency is reported (F1 at σ = 0.67 and FlashFlow at σ = 0, F2). CAR, "
              "PredicTor and CLAPS are not part of this round.\n")
    S = {}
    for c in SIGS:
        S[("ours", c)] = osum(res.get(("F1", "ours", c), []), c)
        for k, _, _ in BASES:
            S[(k, c)] = bsum(res.get(("F1b", k, c), []), c, lat=res.get(("F1lat", k, c)))
    f1 = eff_table(S, SIGS)
    save("tab_f1_efficiency", f1)
    add("F1 Efficiency vs σ (10 seeds)", f1, "Ours: measurement hours 6–8 after the 6-h guard warm-up; baselines: hours 3–4 of 4 h (excess from the cached "
        "runs; tails from the reruns with the Shadow queue model, σ = 0.67 only).")
    for c in ("switch", "drop"):
        S[("ours", c)] = osum(res.get(("F2", "ours", c), []), c)
        for k, _, _ in BASES:
            S[(k, c)] = bsum(res.get(("F2b", k, c), []), c, lat=res.get(("F2b", k, c)))
    f2 = eff_table(S, ["switch", "drop"])
    save("tab_f2_dynamics", f2)
    add("F2 Aligned hourly switching and capacity drop (10 seeds; guards FIXED in the measurement phase for every scheme)", f2,
        "Switching: every scheme's capacities switch at 97 + 360 j rounds from the start of its measurement phase; excess from the first switch. "
        "Drop: 30–60 min after the drop (baselines run 4 h so hourly FlashFlow's recovery is observable). Recovery: minutes until the 1-min "
        "excess stays within 1.5× its mean over the 30 min before the drop.")
    # F4
    hon = {o["cfg"]["seed"]: o for o in res.get(("F4", "honest"), [])}
    rows, drows = [], []
    for nm, _ in CAPS10 + CAPS5:
        os_ = res.get(("F4", nm), [])
        sl = slice(W6 + R1H, None)
        r = {"strategy": nm + (" (unprojected)" if nm.startswith("extreme") else ""), "seeds": len(os_),
             "accomplices' share (%)": cell(ms([F.share(o, sl) for o in os_])), "excess, joint (%)": cell(ms([100 * float(np.nanmean(o["excess_joint"][sl])) for o in os_])),
             "excess, old (%)": cell(ms([100 * float(np.nanmean(o["excess"][sl])) for o in os_]))}
        dc = [drift_both(o) for o in os_]
        dc = [x for x in dc if x]
        if dc:
            r["drift-lemma step violations, without / with floor term (seeds)"] = f"{sum(x['v0'] for x in dc)}/{len(dc)} / {sum(x['v1'] for x in dc)}/{len(dc)}"
            r["honest-majority failures (% of updates)"] = f"{100 * max(x['maj'] for x in dc):.2f}"
        if nm != "honest" and hon:
            dec = [R.decompose_lemma(o, hon[o["cfg"]["seed"]], 0.0) for o in os_ if o["cfg"]["seed"] in hon]
            if dec:
                r["Thm 6.4 violated"] = f"{sum(bool(np.any(x['lhs'] > x['bound'])) for x in dec)}/{len(dec)}"
        rows.append(r)
    f4 = pd.DataFrame(rows).fillna("")
    save("tab_f4_capture", f4)
    add("F4 Capture by dishonest choosers (accomplices' capacity ≈ 9.94 %; 6 h after the warm-up)", f4,
        "β = 0.2 unless stated; honest / persistent / extreme β = 0.2 on 10 seeds, the rest on 5. The drift-lemma check is reported with the "
        "original envelope max(π̄, e^θ d) and with the share-floor term added, max(π̄, e^θ d, floor).")
    # F5, F6
    rr = []
    for c in ("σ=0", "σ=0.67"):
        o_, f_ = S[("ours", c)], bsum(res.get(("F1b", "flashflow", c), []), c, lat=res.get(("F1lat", "flashflow", c)))
        r = {"σ": c[2:]}
        for q in ("p50", "p90"):
            d, p = paired(o_.get(f"_{q} h3-4", {}), f_.get(f"_{q} h3-4", {}))
            r[f"{q} Ours / FlashFlow (s)"] = f"{cell(o_.get(f'{q} h3-4'), 3)} / {cell(f_.get(f'{q} h3-4'), 3)}"
            r[f"{q} diff"] = f"{1000 * d:+.1f} ms, p = {p:.3f}"
        d, p = paired(o_.get("_over h3-4", {}), f_.get("_over h3-4", {}))
        r["RTT > 25 s Ours / FlashFlow (%)"] = f"{cell(o_.get('overloaded h3-4'))} / {cell(f_.get('overloaded h3-4'))}"
        r["diff"] = f"{d:+.2f} pp, p = {p:.3f}"
        rr.append(r)
    f5 = pd.DataFrame(rr)
    save("tab_f5_rtt", f5)
    add("F5 RTT tail vs FlashFlow (24 h; both with the Shadow queue model; paired t-tests, 10 seeds)", f5)
    e67 = res.get(("F1", "ours", "σ=0.67"), [])
    if e67 and "guess" in e67[0]:
        f6 = pd.DataFrame([{"linked circuits": n, "guard guessed, Ours (%)": cell(ms([100 * o["guess"].loc[n, "top1"] for o in e67])),
                            "Tor (%)": f"{100 * np.mean([o['guess'].loc[n, 'vanilla_top1'] for o in e67]):.2f}"} for n in (200, 1000)])
        save("tab_f6_guard_guessing", f6)
        add("F6 Guard guessing (σ = 0.67)", f6)
    # F7, F8, F3
    rows = []
    for nm, _ in GAMES:
        os_ = res.get(("F7", nm), [])
        sl = slice(2 * R1H, None) if nm.startswith("baseline inflation") else slice(W6, None)
        rows.append({"attack": nm, "window": "hours 2–8" if nm.startswith("baseline inflation") else "hours 6–8",
                     "middle share (%)": cell(ms([100 * np.nanmean(o["att_mid"][sl]) for o in os_])),
                     "exit share (%)": cell(ms([100 * np.nanmean(o["att_exit"][sl]) for o in os_])),
                     "excess, joint (%)": cell(ms([100 * float(np.nanmean(o["excess_joint"][sl])) for o in os_])),
                     "attacker capacity (%)": f"{F.cap_of(os_):.2f}" if os_ else "–"})
    f7 = pd.DataFrame(rows)
    save("tab_f7_gaming", f7)
    add("F7 Gaming (5 seeds; attacker holds 5 % of capacity)", f7,
        "Favour probes: the attacker recognises probe circuits with true-positive rate a (false-positive rate 0.1 on client circuits) and "
        "serves recognised circuits ahead of its queue. Baseline inflation: +150 ms on everything through the attacker's relays for the first "
        "2 h of the warm-up, then nothing; share over the following 6 h.")
    f8 = pd.DataFrame([{"scheme": nm, "attacker share, n = 20 (%)": cell(ms([F.share(o, slice(W6 if k == "ours" else 3 * R1H, None)) for o in res.get(("F8", k), [])]))}
                       for k, nm in (("ours", "Ours"), ("flashflow", "FlashFlow (24 h), own guards"), ("sbws", "Tor (sbws, 5-day), own guards"))])
    save("tab_f8_mirageflow", f8)
    add("F8 MirageFlow, cluster n = 20 (5 seeds; attacker capacity 4.9 %)", f8)
    rows = []
    for k, key, off in (("ours", ("F3", "ours"), W6), ("flashflow", ("F3", "flashflow"), 0), ("peerflow", ("F3", "peerflow"), 0)):
        os_ = res.get(key, [])
        for met, fld in (("joint", "excess_joint"), ("old", "excess")):
            r = {"scheme": NAMES[k], "metric": met, "first switch to end (%)": cell(ms([100 * np.nanmean(o[fld][off + C.FIRST:off + R12H]) for o in os_]))}
            for h in (0, 3, 6, 9):
                r[f"{h}–{h + 3} h (%)"] = cell(ms([100 * np.nanmean(o[fld][off + h * R1H:off + (h + 3) * R1H]) for o in os_]))
            rows.append(r)
    f3 = pd.DataFrame(rows)
    save("tab_f3_12h", f3)
    add("F3 12-h aligned hourly switching (5 seeds; FlashFlow and PeerFlow reused)", f3)
    # F9, F10
    rows = []
    for nm, _ in ablations(ov):
        a = osum(res.get(("F9", nm, "σ=0.67"), []), "σ=0.67")
        d = osum(res.get(("F9", nm, "drop"), []), "drop")
        rows.append({"arm": nm, "static σ=0.67 joint / old (%)": f"{cell(a.get('excess_j'))} / {cell(a.get('excess'))}",
                     "RTT > 25 s static (%)": cell(a.get("overloaded h3-4")), "drop joint / old (%)": f"{cell(d.get('excess_j'))} / {cell(d.get('excess'))}",
                     "recovery old (min) [seeds]": d.get("rec_o", "")})
    f9 = pd.DataFrame(rows)
    save("tab_f9_ablation", f9)
    add("F9 Ablation (3 seeds, σ = 0.67)", f9, "'− coverage' also disables the share floor (it is defined on the readers).")
    rows = []
    for n in (1500, 3000):
        o_ = osumm(res.get(("F10", n, "ours"), []), "σ=0.67")
        f_ = bsum(res.get(("F10", n, "flashflow"), []), "σ=0.67")
        for nm, s_ in (("Ours", o_), ("FlashFlow (24 h)", f_)):
            rows.append({"relays": n, "scheme": nm, "static σ=0.67 joint (%)": cell(s_.get("excess_j")), "old (%)": cell(s_.get("excess"))})
    f10 = pd.DataFrame(rows)
    save("tab_f10_scaling", f10)
    add("F10 Scaling (2 seeds)", f10)
    a1 = A1(res)
    A2(res)
    A4()
    C7(res)
    open(os.path.join(OUT, "CAMPAIGN_REPORT.md"), "w").write("\n".join(MD) + "\n")
    figures(res, S)
    tex_tables()
    return S, a1


def lemma_terms(seq, L, keep, eta=1.0):
    out = []
    for i in range(0, len(seq) - L, L):
        P = np.array([s_[0] for s_ in seq[i:i + L]], float)
        Pn = np.array([s_[0] for s_ in seq[i + 1:i + L + 1]], float)
        Ls = np.array([s_[1] for s_ in seq[i:i + L]], float)
        tot = Ls.sum(0)
        u = int(np.flatnonzero(keep)[np.argmin(tot[keep])])
        reg = float((np.sum(P * Ls) - tot[u]) / L)
        ok = (P > 0) & (Pn > 0)
        lt = np.where(ok, -np.log(np.where(ok, Pn, 1) / np.where(ok, P, 1)) / eta, 0.0)
        lt -= (P * lt).sum(1, keepdims=True)
        lv = Ls - (P * Ls).sum(1, keepdims=True)
        kl = float(np.log(1.0 / max(P[0, u], 1e-300)) / (eta * L))
        step = float(np.mean(eta / 2 * (P * lt ** 2).sum(1)))
        bias = float(np.mean(np.abs((P * (lv - lt)).sum(1)) + np.abs(lv[:, u] - lt[:, u])))
        out.append(dict(reg=reg, kl=kl, step=step, bias=bias))
    return out


def A1(res):
    runs = {"static σ=0.67": res.get(("F1", "ours", "σ=0.67"), []), "static σ=0": res.get(("F1", "ours", "σ=0"), []),
            "switching (12 h)": res.get(("F3", "ours"), []), "drop": res.get(("F2", "ours", "drop"), []),
            "extreme capture β=0.2": res.get(("F4", "extreme β=0.2"), [])}
    per_h, w0 = R1H // 15, W6 // 15
    rows, gaps = [], []
    for nm, os_ in runs.items():
        for pos in ("mid", "exit"):
            for Lh in (1, 3, 12):
                L = Lh * per_h
                T = []
                for o in os_:
                    seq = RR.regret_seq(o, pos)[w0:]
                    if len(seq) <= L:
                        continue
                    cs = RR.cap_share(o)
                    su = np.arange(len(cs)) if pos == "mid" else np.flatnonzero(r3.xe_mask(o))
                    T += lemma_terms(seq, L, cs[su] >= 1e-4)
                if T:
                    d = pd.DataFrame(T)
                    rows.append({"run": nm, "position": "middle" if pos == "mid" else "exit", "interval": f"{Lh} h", "intervals": len(d),
                                 "regret per update": f"{d.reg.mean():.3f}", "bound: KL + step + bias": f"{(d.kl + d.step + d.bias).mean():.3f}",
                                 "KL / step / bias terms": f"{d.kl.mean():.3f} / {d.step.mean():.4f} / {d.bias.mean():.3f}",
                                 "intervals with regret > bound": int(np.sum(d.reg > d.kl + d.step + d.bias + 1e-12))})
        if os_ and "psi_real" in os_[0]:
            n = min(len(o["psi_real"]) for o in os_)
            G = np.array([(np.asarray(o["psi_real"][:n]) - np.asarray(o["psi_star"][:n])) / np.abs(np.asarray(o["psi_star"][:n])) for o in os_], float)
            gaps.append({"run": nm, "equilibrium gap after warm-up (% of |Ψ*|)": f"{100 * np.nanmean(G[:, w0:]):.3f}",
                         "utilisation spread (CV)": f"{np.nanmean(np.array([np.asarray(o['util_spread'][:n]) for o in os_])[:, w0:]):.3f}"})
    df, gdf = pd.DataFrame(rows), pd.DataFrame(gaps)
    save("tab_a1_regret", df)
    save("tab_a1_equilibrium_gap", gdf)
    add("A1 Interval regret vs the regret-of-the-reference lemma bound (comparator: best relay with ≥ 0.01 % of capacity)", df)
    add("A1 Equilibrium gap and utilisation spread", gdf)
    return df


def A2(res):
    runs = [("static σ=0.67", res.get(("F1", "ours", "σ=0.67"), []))] + [(nm, res.get(("F7", nm), [])) for nm, _ in GAMES] + \
           [("extreme capture β=0.2", res.get(("F4", "extreme β=0.2"), []))]
    rows = []
    for nm, os_ in runs:
        for pos in ("mid", "exit"):
            st = r3.implied_stats(os_, pos)
            if np.isnan(st["mean"][0]):
                continue
            rows.append({"run": nm, "position": pos, "mean |Eℓ̃ − ℓ|": cell(st["mean"], 3), "share-weighted": cell(st["wmean"], 3),
                         "attacked relays: mean (Eℓ̃ − ℓ)": cell(st["A"], 3)})
    df = pd.DataFrame(rows)
    save("tab_a2_implied_loss", df)
    add("A2 Implied-loss bias", df)


def A4():
    ov = chosen_ov()
    k = int(ov.get("mom_k", 1))
    ao = r3.overhead(100, 1000, k)
    rows = [{"quantity": "probe share of carried traffic (%) (6 KB per relay crossed; R4 reports ×10)", "value": ao["network_share_pct"]},
            {"quantity": "probes sent per member (KB/s), middle / exit position", "value": f"{ao['KBps_sent_per_member_mid']} / {ao['KBps_sent_per_member_exit']}"},
            {"quantity": "probe traffic received per probed relay (KB/s), mean / max", "value": f"{ao['KBps_received_per_relay_mean']} / {ao['KBps_received_per_relay_max']}"},
            {"quantity": "agreement (interactive consistency, 100 members per position): KB/s per member / latency per 150-s period", "value": "41.2 / 4.9 s (unchanged; final2 A4)"}]
    rows += RR.real_ratio(k)
    rows.append({"quantity": "path-minimum state per member (24 h buckets × relays, float32 + int16)", "value": f"{int(ov.get('pm_E', 24)) * 9357 * 6 / 1e6:.1f} MB"})
    df = pd.DataFrame(rows)
    save("tab_a4_costs", df)
    add("A4 Analytic real-network costs (2026-10-02 consensus)", df)


def C7(res):
    rows = []
    for c in ("σ=0", "σ=0.67"):
        os_ = res.get(("F1", "ours", c), [])
        for fld in ("excess_joint", "excess"):
            A = np.array([np.asarray(o[fld][:W6 + R2H], float) for o in os_])
            m = pd.Series(100 * np.nanmean(A, 0)).rolling(30, min_periods=1).mean().values
            fin = float(np.nanmean(m[W6:]))
            ok = np.abs(m[:W6] - fin) <= 1.0
            ti = next((i for i in range(W6) if ok[i:].all()), None)
            stuck = [idle_stuck(o)[0] for o in os_]
            rows.append({"σ": c[2:], "metric": "joint" if fld == "excess_joint" else "old", "first 10 min (%)": f"{np.nanmean(m[:60]):.2f}",
                         "measurement level (%)": f"{fin:.2f}", "time to within 1 pp (h)": f"{ti * 10 / 3600:.2f}" if ti is not None else "not reached",
                         "stuck idle-looking relay-hours (h ≥ 2), total over seeds": int(np.nansum(stuck))})
    df = pd.DataFrame(rows)
    save("tab_c7_coldstart", df)
    add("C7 Cold start from consensus weights (10 seeds)", df)


def figures(res, S):
    RR.FIGD = FIGD
    plt = RR.plt_setup()
    COL = dict(RR.COL, ff1h="#66C2A5")
    SH = {"ours": "Ours", "flashflow": "FlashFlow 24 h", "ff1h": "FlashFlow 1 h", "peerflow": "PeerFlow", "sbws": "sbws (5-day)", "vanilla": "Tor weights"}
    issues = {}
    def new():
        return plt.subplots(figsize=(3.15, 1.25), constrained_layout=True)
    fig, ax = new(); rows = []
    xs = [float(c[2:]) for c in SIGS]
    for k in ORDER:
        ys = [S.get((k, c), {}).get("excess_j", (np.nan, np.nan)) for c in SIGS]
        ax.plot(xs, [y[0] for y in ys], marker="o", ms=2, color=COL[k], label=SH[k], lw=1.4 if k == "ours" else 0.8)
        rows += [{"scheme": SH[k], "sigma": x, "joint_pct": y[0], "ci": y[1]} for x, y in zip(xs, ys)]
    ax.set_yscale("log"); ax.set_xlabel("consensus weight error σ"); ax.set_ylabel("excess, joint (%)")
    ax.legend(ncol=1, frameon=False, loc="center left", bbox_to_anchor=(1.0, 0.5), handlelength=1.2)
    issues["fig_efficiency"] = RR.savefig(fig, "fig_efficiency", pd.DataFrame(rows))
    fig, ax = new(); rows = []
    for k, key, off in (("ours", ("F2", "ours", "drop"), W6), ("flashflow", ("F2b", "flashflow", "drop"), 0), ("ff1h", ("F2b", "ff1h", "drop"), 0),
                        ("peerflow", ("F2b", "peerflow", "drop"), 0)):
        os_ = res.get(key, [])
        if not os_:
            continue
        n = R2H if k == "ours" else R4H
        A = np.array([np.asarray(o["excess"][off:off + n], float) for o in os_])
        m = pd.Series(np.nanmean(A, 0)).rolling(6, min_periods=1).mean().values
        t = (np.arange(len(m)) - STEP) * 10 / 60
        ax.plot(t, 100 * m, color=COL[k], label=SH[k], lw=1.4 if k == "ours" else 0.8)
        rows += [{"scheme": SH[k], "min_after_drop": a, "old_excess_pct": 100 * b} for a, b in zip(t[::6], m[::6])]
    ax.axvline(0, color="k", lw=0.4, ls=":"); ax.set_yscale("log"); ax.set_xlabel("minutes after the drop"); ax.set_ylabel("excess, old (%)")
    ax.legend(frameon=False, loc="center left", bbox_to_anchor=(1.0, 0.5), handlelength=1.2)
    issues["fig_drop"] = RR.savefig(fig, "fig_drop", pd.DataFrame(rows))
    fig, ax = new(); rows = []
    for k, key, off in (("ours", ("F3", "ours"), W6), ("flashflow", ("F3", "flashflow"), 0), ("peerflow", ("F3", "peerflow"), 0)):
        os_ = res.get(key, [])
        if not os_:
            continue
        A = np.array([np.asarray(o["excess_joint"][off:off + R12H], float) for o in os_])
        m = pd.Series(np.nanmean(A, 0)).rolling(36, min_periods=1).mean().values
        t = np.arange(len(m)) * 10 / 3600
        ax.plot(t, 100 * m, color=COL[k], label=SH[k], lw=1.4 if k == "ours" else 0.8)
        rows += [{"scheme": SH[k], "hours": a, "joint_pct": 100 * b} for a, b in zip(t[::36], m[::36])]
    ax.set_yscale("log"); ax.set_xlabel("hours"); ax.set_ylabel("excess, joint (%)")
    ax.legend(frameon=False, loc="center left", bbox_to_anchor=(1.0, 0.5), handlelength=1.2)
    issues["fig_long"] = RR.savefig(fig, "fig_long", pd.DataFrame(rows))
    fig, ax = new(); rows = []
    caps = CAPS10 + CAPS5
    for i, (nm, _) in enumerate(caps):
        v = ms([F.share(o, slice(W6 + R1H, None)) for o in res.get(("F4", nm), [])])
        ax.bar(i, v[0], yerr=v[1], color=COL["ours"], width=0.6, error_kw={"lw": 0.5, "capsize": 1})
        rows.append({"strategy": nm, "share_pct": v[0], "ci": v[1]})
    ax.axhline(CAPACITY_ACC, color="k", lw=0.5, ls="--")
    ax.set_xticks(range(len(caps))); ax.set_xticklabels(["honest", "persist.", "extr. .2", "bait-sw.", "extr. .3"]); ax.set_ylabel("accomplices' share (%)")
    issues["fig_capture"] = RR.savefig(fig, "fig_capture", pd.DataFrame(rows))
    fig, ax = new(); rows = []
    short = ["drop .2", "drop .5", "sel.DoS", "fav .5", "fav .8", "geo", "infl.", "prb .8", "prb .95", "none"]
    for i, (nm, _) in enumerate(GAMES):
        sl = slice(2 * R1H, None) if nm.startswith("baseline inflation") else slice(W6, None)
        v = ms([100 * np.nanmean(o["att_mid"][sl]) for o in res.get(("F7", nm), [])])
        ax.bar(i, v[0], yerr=v[1], color=COL["ours"], width=0.6, error_kw={"lw": 0.5, "capsize": 1})
        rows.append({"attack": nm, "middle_share_pct": v[0], "ci": v[1]})
    ax.axhline(5.0, color="k", lw=0.5, ls="--"); ax.set_yscale("log")
    ax.set_xticks(range(len(GAMES))); ax.set_xticklabels(short, fontsize=4.3); ax.set_ylabel("attacker middle share (%)")
    issues["fig_gaming"] = RR.savefig(fig, "fig_gaming", pd.DataFrame(rows))
    fig, ax = new(); rows = []
    for j, (k, lab) in enumerate((("ours", "Ours"), ("flashflow", "FlashFlow 24 h"), ("sbws", "sbws (5-day)"))):
        v = ms([F.share(o, slice(W6 if k == "ours" else 3 * R1H, None)) for o in res.get(("F8", k), [])])
        ax.bar(j, v[0], yerr=v[1], color=COL[k], width=0.6, error_kw={"lw": 0.5, "capsize": 1})
        rows.append({"scheme": lab, "share_pct": v[0], "ci": v[1]})
    ax.axhline(4.92, color="k", lw=0.5, ls="--"); ax.set_xticks(range(3)); ax.set_xticklabels(["Ours", "FlashFlow 24 h", "sbws (5-day)"])
    ax.set_ylabel("attacker share, n = 20 (%)")
    issues["fig_mirageflow"] = RR.savefig(fig, "fig_mirageflow", pd.DataFrame(rows))
    fig, ax = new(); rows = []
    ab = ablations(chosen_ov())
    lbl = ["final", "−band", "−MoM", "−pathmin", "−cover", "−committee", "−logutil"]
    for i, (nm, _) in enumerate(ab):
        a = osum(res.get(("F9", nm, "σ=0.67"), []), "σ=0.67").get("excess_j", (np.nan, np.nan))
        b = osum(res.get(("F9", nm, "drop"), []), "drop").get("excess_j", (np.nan, np.nan))
        ax.bar(i - 0.18, a[0], width=0.34, color=COL["ours"], label="static" if i == 0 else None)
        ax.bar(i + 0.18, b[0], width=0.34, color="#7fa3d6", label="after drop" if i == 0 else None)
        rows.append({"arm": nm, "static_joint": a[0], "drop_joint": b[0]})
    ax.set_yscale("log"); ax.set_xticks(range(len(ab))); ax.set_xticklabels(lbl, fontsize=4.6); ax.set_ylabel("excess, joint (%)")
    ax.legend(frameon=False, loc="upper left", ncol=2, handlelength=1.0)
    issues["fig_ablation"] = RR.savefig(fig, "fig_ablation", pd.DataFrame(rows))
    from ..metrics import LAT_EDGES
    fig, ax = new(); rows = []
    for k, key in (("ours", ("F1", "ours", "σ=0.67")), ("flashflow", ("F1lat", "flashflow", "σ=0.67"))):
        hs = [o["lat_hist_late"] for o in res.get(key, []) if o.get("lat_hist_late") is not None]
        if not hs:
            continue
        h = np.sum(hs, 0); cdf = np.cumsum(h) / h.sum()
        ax.plot(LAT_EDGES[1:], cdf, color=COL[k], label=SH[k], lw=1.4 if k == "ours" else 0.8)
        rows += [{"scheme": SH[k], "rtt_s": x, "cdf": y} for x, y in zip(LAT_EDGES[1:][::4], cdf[::4])]
    ax.set_xscale("log"); ax.set_xlim(0.05, 10); ax.set_xlabel("circuit RTT (s), σ = 0.67"); ax.set_ylabel("CDF")
    ax.legend(frameon=False, loc="lower right", handlelength=1.2)
    issues["fig_rtt_cdf"] = RR.savefig(fig, "fig_rtt_cdf", pd.DataFrame(rows))
    fig, ax = new(); rows = []
    for c, col in (("σ=0", "#0047AB"), ("σ=0.67", "#D55E00")):
        os_ = res.get(("F1", "ours", c), [])
        A = np.array([np.asarray(o["excess_joint"][:W6 + R2H], float) for o in os_])
        m = pd.Series(100 * np.nanmean(A, 0)).rolling(30, min_periods=1).mean().values
        t = np.arange(len(m)) * 10 / 3600
        ax.plot(t, m, color=col, lw=1.0, label=c)
        rows += [{"sigma": c, "hours": a, "joint_pct": b} for a, b in zip(t[::18], m[::18])]
    ax.axvline(6, color="k", lw=0.4, ls=":"); ax.set_yscale("log"); ax.set_xlabel("hours from cold start"); ax.set_ylabel("excess, joint (%)")
    ax.legend(frameon=False, loc="upper right", handlelength=1.2)
    issues["fig_coldstart"] = RR.savefig(fig, "fig_coldstart", pd.DataFrame(rows))
    json.dump(issues, open(os.path.join(FIGD, "overlap_check.json"), "w"), indent=1, ensure_ascii=False)
    print("overlap check:", {k: len(v) for k, v in issues.items()})


def tex_tables():
    from . import paper_tables as PT
    PT.LINES.clear(); PT.MACROS.clear()
    tabs = []
    spec = [("tab_f1_efficiency", "tab:r5-eff", "Efficiency vs consensus error (10 seeds; Shadow-calibrated queue model).", "Eff"),
            ("tab_f2_dynamics", "tab:r5-dyn", "Aligned switching and capacity drop, guards fixed (10 seeds).", "Dyn"),
            ("tab_f4_capture", "tab:r5-capture", "Capture by dishonest choosers.", "Cap"),
            ("tab_f5_rtt", "tab:r5-rtt", "RTT tail vs FlashFlow (10 seeds).", "Rtt"),
            ("tab_f6_guard_guessing", "tab:r5-guess", "Guard guessing.", "Guess"),
            ("tab_f7_gaming", "tab:r5-gaming", "Gaming (5 seeds).", "Game"),
            ("tab_f8_mirageflow", "tab:r5-mirage", "MirageFlow n = 20 (5 seeds).", "Mirage"),
            ("tab_f3_12h", "tab:r5-long", "12-h aligned switching (5 seeds).", "Long"),
            ("tab_f9_ablation", "tab:r5-ablation", "Ablation (3 seeds).", "Abl"),
            ("tab_f10_scaling", "tab:r5-scaling", "Scaling (2 seeds).", "Scale"),
            ("tab_a1_regret", "tab:r5-regret", "Interval regret vs the lemma bound.", "Reg"),
            ("tab_a1_equilibrium_gap", "tab:r5-gap", "Equilibrium gap.", "Gap"),
            ("tab_a2_implied_loss", "tab:r5-implied", "Implied-loss bias.", "Bias"),
            ("tab_a4_costs", "tab:r5-costs", "Real-network costs.", "Cost"),
            ("tab_c7_coldstart", "tab:r5-cold", "Cold start.", "Cold"),
            ("tab_r3_decision", "tab:r5-r3", "Reading decision (tuning seeds).", "Rthree"),
            ("tab_r5_guard_fairness", "tab:r5-guards", "Guard fairness after a drop (5 seeds).", "Guard")]
    for name, label, cap, tag in spec:
        p = os.path.join(OUT, name + ".csv")
        if not os.path.exists(p):
            continue
        df = pd.read_csv(p).fillna("")
        cols = list(df.columns)
        rows = [[PT.tex(str(v)) for v in r] for r in df.values.tolist()]
        tabs.append(PT.tex_table(label, cap, [PT.tex(c) for c in cols], rows, "l" * min(2, len(cols)) + "r" * max(0, len(cols) - 2)))
        key_cols = [c for c in cols[:3] if df[c].dtype == object or c in ("relays", "linked circuits")]
        for i, r in df.iterrows():
            rk = PT.mname(*[str(r[c]) for c in key_cols])[:40]
            for c in cols:
                if c in key_cols:
                    continue
                try:
                    m, h = PT.parse_cell(r[c]) if isinstance(r[c], str) else (float(r[c]) if r[c] != "" else np.nan, np.nan)
                except (ValueError, TypeError):
                    continue
                if isinstance(m, float) and not np.isnan(m):
                    nm = "Rfive" + PT.mname(tag) + rk + PT.mname(c)[:30]
                    if nm in PT.MACROS:
                        continue
                    PT.macro(nm, m, f"r5/{name}.csv row {i} col '{c}'", h if not np.isnan(h) else None, d=3 if abs(m) < 1 else 2)
    path = os.path.join(OUT, "paper_tables.tex")
    with open(path, "w") as f:
        f.write("% Generated by python -m regretor.experiments.r6 --item report -- do not edit by hand. Round 5 (Shadow-calibrated).\n"
                "% Needs \\usepackage{booktabs}.\n\n" + "\n".join(PT.LINES) + "\n\n" + "\n".join(tabs))
    print(f"wrote {path}: {len(PT.MACROS)} macros, {len(tabs)} tables")


# ---------------------------------------------------------------------------------------------- diagnostic (not a design change)
def r3x_run(jobs):
    """DIAGNOSTIC, not pre-registered as a design option: does the literal inversion ρ̂ = w⁻¹(q̂) (q̂ measured above the path's
    minimum, while w includes the low-load floor w(0) ≈ 5.4 ms) flatten the signal? Same E = 6 h arm with ρ̂ = w⁻¹(q̂ + w(0))."""
    arms = [("pathmin E = 6 h (spec: w⁻¹(q̂))", pathmin(6)), ("pathmin E = 6 h, w⁻¹(q̂ + w(0))", dict(pathmin(6), pm_offset=True)),
            ("pathmin E = 6 h, middle probes time only the member→u leg", dict(pathmin(6), pm_leg_only=True))]
    res = run([(("R3x", nm, t), r3_cfg(ov, t, sd)) for nm, ov in arms for t in ("σ=0.67", "drop") for sd in TUNE], jobs)
    rows = []
    for nm, _ in arms:
        s67 = osumm(res.get(("R3x", nm, "σ=0.67"), []), "σ=0.67")
        d = res.get(("R3x", nm, "drop"), [])
        rows.append({"arm": nm, "static σ=0.67 joint / old (%)": f"{cell(s67.get('excess_j'))} / {cell(s67.get('excess'))}",
                     "drop 30–60 old (%)": cell(ms([100 * np.nanmean(o['excess'][W6 + STEP + 180:W6 + STEP + 360]) for o in d])),
                     "recovery old (min) [seeds]": C.rec_cell(d, W6 + STEP, "excess")})
    df = pd.DataFrame(rows)
    save("tab_r3x_inversion_diagnostic", df)
    report("R3X_DIAGNOSTIC", ["# R3 diagnostic (tuning seeds; NOT a design change, not pre-registered)\n",
                              "The spec inverts the excess over the path minimum directly, ρ̂ = w⁻¹(q̂); but w(ρ) includes the low-load floor "
                              "w(0) ≈ 5.4 ms, so every relay whose excess over its minimum is below 5.4 ms reads ρ̂ = 0 → 0.02. This compares the "
                              "inversion with the floor added back.\n", md_table(df)])


# ---------------------------------------------------------------------------------------------- supplementary: leg-only reading
def sup_groups():
    ov = dict(chosen_ov(), pm_leg_only=True)
    g = []
    for c in ("σ=0", "σ=0.67"):
        g += [(("S1", c), ours(ov, c, sd, logs={"idle_log": True})) for sd in S10]
    for c in ("switch", "drop"):
        g += [(("S2", c), ours(ov, c, sd)) for sd in S10]
    for nm, a in CAPS10:
        g += [(("S4", nm), ours(ov, ("cap", a), sd, logs={"drift_log": True})) for sd in S10]
    for nm, a in [x for x in GAMES if x[0].startswith(("favour probes", "baseline inflation", "none"))]:
        g += [(("S7", nm), ours(ov, ("adv", a), sd)) for sd in S5]
    return g


def sup_run(jobs):
    """SUPPLEMENTARY (after diagnostic R3x; not the pre-registered choice): the chosen arm with middle probes timing only the
    member→u leg (pm_leg_only), on report seeds, headline items only."""
    res = run(sup_groups(), jobs)
    main = run([x for x in campaign_groups() if x[0][0] in ("F1", "F2", "F4", "F7") and x[0][1] in ("ours", "σ=0", "σ=0.67") or
                (x[0][0] in ("F4", "F7"))], jobs)
    rows = []
    for lab, key_s, key_m, cond in (("static σ=0", ("S1", "σ=0"), ("F1", "ours", "σ=0"), "σ=0"), ("static σ=0.67", ("S1", "σ=0.67"), ("F1", "ours", "σ=0.67"), "σ=0.67"),
                                    ("switching (aligned)", ("S2", "switch"), ("F2", "ours", "switch"), "switch"), ("drop", ("S2", "drop"), ("F2", "ours", "drop"), "drop")):
        a, b = osum(res.get(key_s, []), cond), osum(main.get(key_m, []), cond)
        r = {"condition": lab, "leg-only: joint / old (%)": f"{cell(a.get('excess_j'))} / {cell(a.get('excess'))}",
             "spec (whole path): joint / old (%)": f"{cell(b.get('excess_j'))} / {cell(b.get('excess'))}"}
        if cond == "drop":
            r["recovery old (min) [seeds]: leg-only / spec"] = f"{a.get('rec_o')} / {b.get('rec_o')}"
        if cond.startswith("σ"):
            r["RTT > 25 s leg-only / spec (%)"] = f"{cell(a.get('overloaded h3-4'))} / {cell(b.get('overloaded h3-4'))}"
        rows.append(r)
    for nm, _ in CAPS10:
        sl = slice(W6 + R1H, None)
        rows.append({"condition": f"capture {nm}", "leg-only: joint / old (%)": f"share {cell(ms([F.share(o, sl) for o in res.get(('S4', nm), [])]))}",
                     "spec (whole path): joint / old (%)": f"share {cell(ms([F.share(o, sl) for o in main.get(('F4', nm), [])]))}"})
    for nm, _ in [x for x in GAMES if x[0].startswith(("favour probes", "baseline inflation", "none"))]:
        sl = slice(2 * R1H, None) if nm.startswith("baseline inflation") else slice(W6, None)
        rows.append({"condition": nm, "leg-only: joint / old (%)": f"middle {cell(ms([100 * np.nanmean(o['att_mid'][sl]) for o in res.get(('S7', nm), [])]))}",
                     "spec (whole path): joint / old (%)": f"middle {cell(ms([100 * np.nanmean(o['att_mid'][sl]) for o in main.get(('F7', nm), [])]))}"})
    df = pd.DataFrame(rows).fillna("")
    save("tab_sup_leg_only", df)
    report("SUPPLEMENTARY_LEG_ONLY", ["# SUPPLEMENTARY: middle probes time only the member→u leg (report seeds; not the pre-registered choice)\n",
                                      "Diagnostic R3x (tuning seeds) found that the specified whole-path reading of a middle relay includes the fixed exit's "
                                      "queue; after a capacity drop that exit backlog swamps the middle's signal and the reference never recovers. "
                                      "Timing only the leg to the middle (an extend echo in tor) recovers in 15 min on tuning seeds. This reruns the "
                                      "headline items on report seeds for comparison. Capture and gaming rows report attacker / accomplice shares.\n",
                                      md_table(df)])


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
    {"R3": r3_run, "R4": r4_run, "R5": r5_run, "R6run": campaign_run, "R6report": campaign_report, "R3x": r3x_run, "SUP": sup_run}[a.item](a.jobs)


if __name__ == "__main__":
    main()
