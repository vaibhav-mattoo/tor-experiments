"""Round 6: w(ρ) source (Q0), leg-only confirmation (Q1), favour-probes threshold (Q2), speed-test capacity cap (Q3), final
campaign (Q4), outputs (Q5). Fresh cache results/cache_r6 (identical configs hard-linked from earlier caches, incl. cache_r5);
outputs results/data/r6/, results/figures/r6/. Reuses the round-5 helpers in r6.py.

python -m regretor.experiments.r7 --item rules
python -m regretor.experiments.r7 --item Q1 --jobs 11
"""
import argparse
import json
import os

import numpy as np
import pandas as pd

from . import common
from . import final as F
from . import r3
from . import r4
from . import r4_report as RR
from . import r5 as C
from . import r6 as P

common.CACHE = os.path.join(common.RESULTS, "cache_r6")
r4.OLD_CACHES = [os.path.join(common.RESULTS, "cache_r5")] + [os.path.join(common.RESULTS, d) for d in
                                                               ("cache_final2", "cache_r3", "cache_fix", "cache_overnight", "cache_final")]
OUT = os.path.join(common.DATA_DIR, "r6")
FIGD = os.path.join(common.FIG_DIR, "r6")
P.OUT, P.FIGD = OUT, FIGD                 # r6 helpers (save, report, figures, tex) write here
STATE = os.path.join(OUT, "choices.json")
W6, R1H, R2H, R4H, R12H, STEP = r4.W6, r4.R1H, r4.R2H, r4.R4H, r4.R12H, r4.STEP
TUNE, SEEDS = r4.TUNE, r4.SEEDS
S10, S5, S3 = SEEDS, SEEDS[:5], SEEDS[:3]
Q1S = list(range(3010, 3020))
TUNE5 = list(TUNE) + [1003, 1004]
ms, cell, md_table, osumm = r4.ms, r4.cell, r4.md_table, r4.osumm
SHADOW_W = os.path.join(os.path.dirname(common.__file__), "..", "..", "shadow", "results", "w_fit.json")
SHADOW_W = os.path.normpath(SHADOW_W)


def shadow_q():
    w = json.load(open(SHADOW_W))
    return {"queue": {"model": "shadow", "w_rho": w.get("w_rho", w.get("util")), "w_s": w.get("w_s", w.get("q_s"))}}


def save(name, df):
    os.makedirs(OUT, exist_ok=True)
    df.to_csv(os.path.join(OUT, name + ".csv"), index=False)


def state():
    return json.load(open(STATE)) if os.path.exists(STATE) else {}


def set_state(**kw):
    s = state()
    s.update(kw)
    os.makedirs(OUT, exist_ok=True)
    json.dump(s, open(STATE, "w"), indent=1, default=str, ensure_ascii=False)


def report(name, lines):
    os.makedirs(OUT, exist_ok=True)
    open(os.path.join(OUT, name + ".md"), "w").write("\n".join(lines) + "\n")
    print("\n".join(lines))


def run(groups, jobs):
    return r4.run(groups, jobs)


# ---------------------------------------------------------------------------------------------- versions
_R5_CHOSEN = P.chosen_ov


def spec_ov():
    """The round-5 chosen version (pathmin E = 6 h, whole-path timing)."""
    return _R5_CHOSEN()


def leg_ov():
    return dict(spec_ov(), pm_leg_only=True)


def q1_ov():
    st = state()
    if "q1_adopt" not in st:
        raise SystemExit("run Q1 first")
    return leg_ov() if st["q1_adopt"] else spec_ov()


CAPV = [("cap θ=0.25", {"cap_mode": "speedtest", "cap_theta": 0.25}),
        ("cap θ=0.7", {"cap_mode": "speedtest", "cap_theta": 0.7}),
        ("cap θ=0.25, initial reference = measured capacity", {"cap_mode": "speedtest", "cap_theta": 0.25, "cap_init_ref": True})]


def final_ov():
    st = state()
    if "q3_adopt" not in st:
        raise SystemExit("run Q3 first")
    ov = q1_ov()
    if st["q3_adopt"]:
        ov = dict(ov, **dict(CAPV)[st["q3_adopt"]])
    return ov


def ours(ov, cond, sd, extra=(), logs=None):
    return P.ours(ov, cond, sd, extra=extra, logs=logs)


def favp(a, fpr=0.1, **kw):
    return dict({"kind": "favor_probes", "frac": 0.05, "tpr": a, "fpr": fpr}, **kw)


PASSIVE = {"kind": "passive", "frac": 0.05}
MIRAGE = {"kind": "mirageflow", "frac": 0.05, "cluster_n": 20}

# ---------------------------------------------------------------------------------------------- rules
RULES = {
    "Q0": "w(ρ) source: use shadow/results/w_fit.json (Shadow's isotonic fit, 0.1 steps) exactly, for the queue model and w⁻¹. "
          "Report the change of the headline vs the r5 fit (one static σ = 0.67 and one drop run, tuning seeds). If the file is "
          "absent, Q1–Q4 use the r5 fit (results/data/r5/w_fit.json) and Q0 is reported as blocked.",
    "Q0b": "(Added 2026-11-29, before Q0 ran; shadow/results/w_fit.json arrived after Q1–Q3.) Q0 runs after Q4 on the FINAL version "
           "(Q1 + Q3 decisions), tuning seeds 1000–1002: static σ = 0.67 (hours 6–8) and drop (30–60 min after), r5 fit vs Shadow's fit "
           "(w_rho = util, w_s = q_s). If the mean static excess or the mean drop excess moves by more than 0.2 pp on either metric (joint or "
           "old), F1 and F2 of the final version are rerun with Shadow's fit on report seeds (Ours, and the baselines' latency reruns, since "
           "baseline excess does not depend on w) and those numbers replace Q4's F1/F2; otherwise Q4's numbers stand and the difference is noted.",
    "Q1": "Report seeds 3010–3019, static σ = 0.67 and drop, leg-only (pm_leg_only) vs the spec version (whole path). Adopt leg-only if "
          "it recovers (old metric; 1-min excess within 1.5× its mean over the 30 min before the drop, staying there) in ≥ 9/10 seeds "
          "AND its static joint excess (hours 6–8) ≤ the spec version's + 0.2 pp. Otherwise keep the spec version.",
    "Q2": "Report only (Q1 version, report seeds 3000–3004): favour probes, catch rate a ∈ {0.8, 0.85, 0.9, 0.95, 0.99} × false-alarm "
          "rate {0.01, 0.1}, plus the passive attacker (fair share) on the same seeds. Attacker middle/exit share and joint excess over "
          "hours 6–8. a* (per false-alarm rate) = the smallest a in the grid at which the attacker's mean middle share OR mean exit share "
          "exceeds 2× its share in the same position under the passive attacker.",
    "Q3": "Speed-test cap (cap_mode='speedtest'): every relay is speed-tested once per 24 h at a staggered offset (all once at start), "
          "measured = true capacity × LN(0, 0.056) (× cluster n for MirageFlow clusters; no other lever); position weights as for "
          "FlashFlow's own weights; cap π̄(u) ≤ e^θcap × measured position share, applied after the validity rule and share floor, "
          "then renormalised (capped water-fill). Variants: θcap = 0.25; θcap = 0.7; θcap = 0.25 with measured capacity as the initial "
          "reference. Tuning seeds 1000–1002 (12 h: 1000–1004). Adopt the variant with the lowest static σ = 0.67 joint excess among "
          "those with (i) favour probes a = 0.99 (false alarm 0.1): attacker middle and exit share each ≤ 2× the share in the same "
          "position under the passive attacker (same variant, same seeds); (ii) static σ = 0.67 joint ≤ the Q1 version (no cap, same "
          "seeds) + 0.3 pp; (iii) recovery (old metric) in all seeds; (iv) aligned switching joint excess ≤ the Q1 version + 1 pp. If "
          "none passes: report, do not adopt.",
    "Q4": "Final campaign for the Q1 version (+ the Q3 cap if adopted), report seeds 3000–3009 (5 seeds for F7/F8, 3 for F9). Baseline "
          "excess reused from cached runs (R1). Theory checks: the cap bound in every run with the cap (violating updates must be 0), "
          "the per-update movement bound |log(π̄_new/π̄)| ≤ θ_p (count updates over), the regret lemma with its terms. Theorem 6.4 and "
          "the drift lemma are no longer checked (reason recorded in DESIGN.md).",
}


# ---------------------------------------------------------------------------------------------- D0
def d0(jobs):
    """Non-regression: earlier cached configs (defaults and earlier opt-ins, incl. round 5) re-run with the current code."""
    import glob
    import pickle
    cap = {}
    sv, r3.save = r3.save, (lambda name, df: cap.__setitem__(name, df))
    try:
        ok = r3.d0_check(jobs)
    finally:
        r3.save = sv
    picks = []
    seen = set()
    for f in sorted(glob.glob(os.path.join(common.RESULTS, "cache_r5", "*.pkl"))):
        if len(picks) >= 4:
            break
        try:
            o = pickle.load(open(f, "rb"))
        except Exception:
            continue
        c = o.get("cfg")
        if not c or "error" in o or c["time"]["rounds"] > W6 + R2H:
            continue
        kind = (c["scheme"], c["adversary"]["kind"], bool((c.get("ours") or {}).get("pm_leg_only")))
        if kind in seen or c["scheme"] in ("vanilla",):
            continue
        seen.add(kind)
        picks.append((f, c, kind))
    from multiprocessing import get_context
    with get_context("fork").Pool(jobs) as pool:
        outs = pool.map(r3._rerun, [c for _, c, _ in picks])
    rows = []
    for (f, c, kind), new in zip(picks, outs):
        old = pickle.load(open(f, "rb"))
        same = all(np.array_equal(np.asarray(old[k]), np.asarray(new[k]), equal_nan=True) for k in ("excess", "att_mid", "lat_hist", "probe")
                   if k in old and k in new)
        rows.append({"cache": "cache_r5", "scheme": kind[0], "adversary": kind[1], "leg_only": kind[2], "identical": same})
    df = pd.DataFrame(rows)
    old = cap["tab_d0_nonregression"]
    save("tab_d0_nonregression", pd.concat([old, df], ignore_index=True))
    print(df.to_string(index=False))
    allok = bool(ok and df.identical.all())
    set_state(d0=f"{'ALL IDENTICAL' if allok else 'MISMATCH'} ({len(old) + len(df)} configs)")
    print("D0:", "ALL IDENTICAL" if allok else "MISMATCH")


# ---------------------------------------------------------------------------------------------- Q0
def q0(jobs):
    if not os.path.exists(SHADOW_W):
        set_state(q0="blocked: shadow/results/w_fit.json does not exist (not in this repo or on any remote branch); Q1–Q4 use the r5 fit")
        report("Q0_REPORT", ["# Q0: w(ρ) source — BLOCKED\n",
                             "`shadow/results/w_fit.json` (Shadow's isotonic fit at 0.1 steps) does not exist: not in this checkout, not on "
                             "`paper-eval-v2`, not on `shadow-delta`. The only Shadow load–delay data available are the five 0.3-wide "
                             "bands of `shadow/results/s1/q2_oracle.csv`, which the r5 fit (`results/data/r5/w_fit.json`) already uses "
                             "(isotonic over those bands). Nothing finer can be derived without the per-cell data, so no fit was invented. "
                             "Q1–Q4 use the r5 fit. When the file exists: `python -m regretor.experiments.r7 --item Q0`.\n"])
        return
    Qn = shadow_q()
    ov = final_ov() if "q3_adopt" in state() else leg_ov()
    g = []
    for c in ("σ=0.67", "drop"):
        g += [(("Q0", "r5 fit", c), ours(ov, c, sd)) for sd in TUNE]
        g += [(("Q0", "Shadow fit", c), r4.ours(ov, c, sd, scale=r4.SC, extra=(Qn,))) for sd in TUNE]
    res = run(g, jobs)
    rows, V = [], {}
    for nm in ("r5 fit", "Shadow fit"):
        s = osumm(res.get(("Q0", nm, "σ=0.67"), []), "σ=0.67")
        d = res.get(("Q0", nm, "drop"), [])
        dw = slice(W6 + STEP + 180, W6 + STEP + 360)
        V[nm] = [s["excess_j"][0], s["excess"][0], float(np.mean([100 * np.nanmean(o["excess_joint"][dw]) for o in d])),
                 float(np.mean([100 * np.nanmean(o["excess"][dw]) for o in d]))]
        rows.append({"w(ρ)": nm, "drop 30–60 min joint (%)": cell(ms([100 * np.nanmean(o["excess_joint"][dw]) for o in d])), "static σ=0.67 joint / old (%)": f"{cell(s.get('excess_j'))} / {cell(s.get('excess'))}",
                     "p90 RTT (s)": cell(s.get("p90 h3-4"), 3), "RTT > 25 s (%)": cell(s.get("overloaded h3-4")),
                     "drop 30–60 min old (%)": cell(ms([100 * np.nanmean(o["excess"][W6 + STEP + 180:W6 + STEP + 360]) for o in d])),
                     "recovery old (min) [seeds]": C.rec_cell(d, W6 + STEP, "excess")})
    df = pd.DataFrame(rows)
    save("tab_q0_wfit", df)
    dl = [b - a for a, b in zip(V["r5 fit"], V["Shadow fit"])]
    use = bool(any(abs(x) > 0.2 for x in dl))
    labs = ["static joint", "static old", "drop joint", "drop old"]
    set_state(q0="done", q0_use_shadow=use, q0_delta_pp=dict(zip(labs, dl)))
    report("Q0_REPORT", ["# Q0: w(ρ) source (final version, tuning seeds 1000–1002)\n", f"Rule (pre-registered): {RULES['Q0b']}\n",
                         f"Version: `{ov}`\n", md_table(df),
                         "\nChange, Shadow fit − r5 fit (pp): " + ", ".join(f"{k} {v:+.2f}" for k, v in zip(labs, dl)) +
                         f"\n\n**Decision: {'rerun F1 and F2 with Shadow’s fit (a change exceeds 0.2 pp)' if use else 'keep Q4’s numbers (no change exceeds 0.2 pp)'}.**\n"])


# ---------------------------------------------------------------------------------------------- Q1
def q1(jobs):
    arms = [("leg-only", leg_ov()), ("spec (whole path)", spec_ov())]
    g = [(("Q1", nm, c), ours(ov, c, sd)) for nm, ov in arms for c in ("σ=0.67", "drop") for sd in Q1S]
    res = run(g, jobs)
    rows, M = [], {}
    for nm, _ in arms:
        s = osumm(res.get(("Q1", nm, "σ=0.67"), []), "σ=0.67")
        d = res.get(("Q1", nm, "drop"), [])
        rec = [C.recovery(np.asarray(o["excess"], float), W6 + STEP) for o in d]
        M[nm] = (s["excess_j"][0], sum(np.isfinite(rec)), len(rec), s.get("_seeds_j"))
        rows.append({"version": nm, "static σ=0.67 joint (%)": cell(s.get("excess_j")), "p90 RTT (s)": cell(s.get("p90 h3-4"), 3),
                     "RTT > 25 s (%)": cell(s.get("overloaded h3-4")), "static old (%)": cell(s.get("excess")),
                     "drop 30–60 min joint / old (%)": f"{cell(ms([100 * np.nanmean(o['excess_joint'][W6 + STEP + 180:W6 + STEP + 360]) for o in d]))} / "
                                                       f"{cell(ms([100 * np.nanmean(o['excess'][W6 + STEP + 180:W6 + STEP + 360]) for o in d]))}",
                     "recovery joint (min) [seeds]": C.rec_cell(d, W6 + STEP, "excess_joint"),
                     "recovery old (min) [seeds]": C.rec_cell(d, W6 + STEP, "excess")})
    df = pd.DataFrame(rows)
    save("tab_q1_leg_only", df)
    lj, lr, ln, _ = M["leg-only"]
    sj = M["spec (whole path)"][0]
    adopt = bool(lr >= 9 and lj <= sj + 0.2)
    set_state(q1_adopt=adopt, q1_detail={"leg_joint": lj, "spec_joint": sj, "leg_recovered": f"{lr}/{ln}"})
    report("Q1_REPORT", ["# Q1: leg-only confirmation (fresh report seeds 3010–3019)\n", f"Rule (pre-registered): {RULES['Q1']}\n", md_table(df),
                         f"\nLeg-only recovers in {lr}/{ln} seeds; static joint {lj:.2f} % vs spec {sj:.2f} % (+0.2 pp = {sj + 0.2:.2f} %). "
                         f"**Decision: {'adopt leg-only' if adopt else 'keep the spec version'}.**\n"])


# ---------------------------------------------------------------------------------------------- Q2
AS = [0.8, 0.85, 0.9, 0.95, 0.99]
FPRS = [0.01, 0.1]


def q2(jobs):
    ov = q1_ov()
    g = [(("Q2", a, f), ours(ov, ("adv", favp(a, f)), sd)) for a in AS for f in FPRS for sd in S5]
    g += [(("Q2", "passive"), ours(ov, ("adv", PASSIVE), sd)) for sd in S5]
    res = run(g, jobs)
    sl = slice(W6, None)
    pas = res.get(("Q2", "passive"), [])
    fm = float(np.mean([100 * np.nanmean(o["att_mid"][sl]) for o in pas]))
    fe = float(np.mean([100 * np.nanmean(o["att_exit"][sl]) for o in pas]))
    rows, astar = [], {}
    for f in FPRS:
        astar[f] = None
        for a in AS:
            os_ = res.get(("Q2", a, f), [])
            mm = ms([100 * np.nanmean(o["att_mid"][sl]) for o in os_])
            ee = ms([100 * np.nanmean(o["att_exit"][sl]) for o in os_])
            over = mm[0] > 2 * fm or ee[0] > 2 * fe
            if over and astar[f] is None:
                astar[f] = a
            rows.append({"false-alarm rate": f, "catch rate a": a, "middle share (%)": cell(mm), "exit share (%)": cell(ee),
                         "excess, joint (%)": cell(ms([100 * np.nanmean(o["excess_joint"][sl]) for o in os_])),
                         "> 2× fair share": "yes" if over else "no"})
    rows.append({"false-alarm rate": "–", "catch rate a": "passive (fair share)",
                 "middle share (%)": cell(ms([100 * np.nanmean(o["att_mid"][sl]) for o in pas])),
                 "exit share (%)": cell(ms([100 * np.nanmean(o["att_exit"][sl]) for o in pas])),
                 "excess, joint (%)": cell(ms([100 * np.nanmean(o["excess_joint"][sl]) for o in pas])), "> 2× fair share": ""})
    df = pd.DataFrame(rows)
    save("tab_q2_favour_probes", df)
    set_state(q2_astar={str(k): v for k, v in astar.items()}, q2_fair={"mid": fm, "exit": fe})
    report("Q2_REPORT", ["# Q2: favour-probes threshold (Q1 version, report seeds 3000–3004; hours 6–8)\n", f"Rule: {RULES['Q2']}\n", md_table(df),
                         "\n" + "; ".join(f"false-alarm {k}: a* = {v if v is not None else '> 0.99 (never exceeded)'}" for k, v in astar.items()) +
                         f" (fair share: middle {fm:.2f} %, exit {fe:.2f} %).\n"])


# ---------------------------------------------------------------------------------------------- Q3
Q3_TESTS = ["σ=0", "σ=0.67", "drop", "switch", "long12", "extreme", "favp0.95", "favp0.99", "mirage", "mirage+favp0.95", "passive"]


def q3_cfg(ov, test, sd):
    if test in ("σ=0", "σ=0.67", "drop", "switch", "long12"):
        return ours(ov, test, sd)
    if test == "extreme":
        return ours(ov, ("cap", {"byz_strategy": "extreme"}), sd)
    if test.startswith("favp"):
        return ours(ov, ("adv", favp(float(test[4:]))), sd)
    if test == "mirage":
        return ours(ov, ("adv", MIRAGE), sd)
    if test == "mirage+favp0.95":
        return ours(ov, ("adv", favp(0.95, mirage_n=20)), sd)
    if test == "passive":
        return ours(ov, ("adv", PASSIVE), sd)
    raise ValueError(test)


def q3_arms():
    base = q1_ov()
    return [("no cap (Q1 version)", base)] + [(nm, dict(base, **o)) for nm, o in CAPV]


def q3(jobs):
    arms = q3_arms()
    g = [(("Q3", nm, t), q3_cfg(ov, t, sd)) for nm, ov in arms for t in Q3_TESTS for sd in (TUNE5 if t == "long12" else TUNE)]
    res = run(g, jobs)
    sl = slice(W6, None)
    rows, M = [], {}
    for nm, _ in arms:
        G = lambda t: res.get(("Q3", nm, t), [])
        s0, s67 = osumm(G("σ=0"), "σ=0"), osumm(G("σ=0.67"), "σ=0.67")
        sw = RR.aligned_switch(G("switch"), W6)
        d = G("drop")
        rec = [C.recovery(np.asarray(o["excess"], float), W6 + STEP) for o in d]
        pm = float(np.mean([100 * np.nanmean(o["att_mid"][sl]) for o in G("passive")]))
        pe = float(np.mean([100 * np.nanmean(o["att_exit"][sl]) for o in G("passive")]))
        sh = lambda t, k: ms([100 * np.nanmean(o[k][sl]) for o in G(t)])
        f99m, f99e = sh("favp0.99", "att_mid"), sh("favp0.99", "att_exit")
        lg = G("long12")
        r = {"arm": nm, "static σ=0 joint (%)": cell(s0.get("excess_j")), "static σ=0.67 joint (%)": cell(s67.get("excess_j")),
             "RTT > 25 s σ=0.67 (%)": cell(s67.get("overloaded h3-4")), "switching joint (%)": cell(sw.get("excess_j")),
             "drop 30–60 old (%)": cell(ms([100 * np.nanmean(o["excess"][W6 + STEP + 180:W6 + STEP + 360]) for o in d])),
             "recovery old (min) [seeds]": C.rec_cell(d, W6 + STEP, "excess"),
             "12 h joint, first switch to end (%) [5 seeds]": cell(ms([100 * np.nanmean(o["excess_joint"][W6 + C.FIRST:W6 + R12H]) for o in lg])),
             "extreme capture β=0.2 share (%)": cell(ms([F.share(o, slice(W6 + R1H, None)) for o in G("extreme")])),
             "favour probes a=0.95: mid / exit (%)": f"{cell(sh('favp0.95', 'att_mid'))} / {cell(sh('favp0.95', 'att_exit'))}",
             "favour probes a=0.99: mid / exit (%)": f"{cell(f99m)} / {cell(f99e)}",
             "MirageFlow n=20 share (%)": cell(ms([F.share(o, sl) for o in G("mirage")])),
             "MirageFlow + favour probes a=0.95: mid / exit (%)": f"{cell(sh('mirage+favp0.95', 'att_mid'))} / {cell(sh('mirage+favp0.95', 'att_exit'))}",
             "passive (fair share): mid / exit (%)": f"{pm:.2f} / {pe:.2f}"}
        cv = [x for o in G("σ=0.67") + d for x in o.get("_capchk", [])]
        if cv:
            r["cap-bound violating updates"] = f"{int(np.sum(np.asarray(cv) > 1 + 1e-9))}/{len(cv)}"
        rows.append(r)
        M[nm] = dict(j=s67["excess_j"][0], sw=sw["excess_j"][0], rec=all(np.isfinite(rec)) and len(rec) > 0,
                     fav=(f99m[0] <= 2 * pm and f99e[0] <= 2 * pe))
    df = pd.DataFrame(rows).fillna("")
    save("tab_q3_cap", df)
    b = M["no cap (Q1 version)"]
    conds = {nm: [M[nm]["fav"], M[nm]["j"] <= b["j"] + 0.3, M[nm]["rec"], M[nm]["sw"] <= b["sw"] + 1.0] for nm, _ in CAPV}
    ok = [nm for nm, c in conds.items() if all(c)]
    adopt = min(ok, key=lambda n: M[n]["j"]) if ok else None
    tr = speedtest_traffic()
    save("tab_q3_speedtest_traffic", tr)
    set_state(q3_adopt=adopt, q3_conditions={k: [bool(x) for x in v] for k, v in conds.items()})
    report("Q3_REPORT", ["# Q3: speed-test capacity cap (tuning seeds 1000–1002; 12 h on 1000–1004)\n", f"Rule (pre-registered): {RULES['Q3']}\n",
                         md_table(df), "\nConditions (i) favour probes a=0.99 ≤ 2× fair share, (ii) static ≤ no cap + 0.3 pp, (iii) recovery in all "
                         "seeds, (iv) switching ≤ no cap + 1 pp:\n",
                         "\n".join(f"- {k}: {['yes' if x else 'no' for x in v]}" for k, v in conds.items()),
                         f"\n\n**Decision: {('adopt ' + adopt) if adopt else 'none passes; the cap is not adopted'}.**\n",
                         "\n## Speed-test traffic on the real network (analytic)\n", md_table(tr)])


def speedtest_traffic():
    """One 30-s test at the relay's capacity per relay per 24 h (FlashFlow's measurement length), real 2026-10-02 consensus."""
    d = pd.read_csv(os.path.join(os.path.dirname(common.__file__), "..", "data", "network.csv"))
    cap = d.observed_bandwidth.values.astype(float)            # bytes/s
    T = 30.0
    tb = cap.sum() * T
    carried = 0.5 * cap.sum() * 86400.0                        # relay bytes per day at 50 % utilisation (as in A4)
    rows = [{"quantity": "relays tested per day", "value": f"{len(cap)}"},
            {"quantity": "test length per relay (s), once per 24 h", "value": f"{T:.0f}"},
            {"quantity": "speed-test bytes per day, whole network (TB)", "value": f"{tb / 1e12:.2f}"},
            {"quantity": "share of relay-carried bytes per day (50 % utilisation) (%)", "value": f"{100 * tb / carried:.3f}"},
            {"quantity": "mean concurrent tests (relays under test at any time)", "value": f"{len(cap) * T / 86400:.2f}"},
            {"quantity": "largest relay: test rate (MB/s) for 30 s", "value": f"{cap.max() / 1e6:.1f}"}]
    return pd.DataFrame(rows)


# ---------------------------------------------------------------------------------------------- Q4 campaign
GAMES = [("drop φ=0.2", {"kind": "drop_fraction", "frac": 0.05, "phi": 0.2}), ("drop φ=0.5", {"kind": "drop_fraction", "frac": 0.05, "phi": 0.5}),
         ("selective DoS", {"kind": "selective_dos", "frac": 0.05}),
         ("favour-new f=0.5", {"kind": "favor_new", "frac": 0.05, "favor_f": 0.5}), ("favour-new f=0.8", {"kind": "favor_new", "frac": 0.05, "favor_f": 0.8}),
         ("geo spoof +50 ms", {"kind": "passive", "frac": 0.05, "geo_spoof_ms": 50.0}),
         ("baseline inflation +150 ms (first 2 h)", P.INFL), ("favour probes a=0.8", favp(0.8)), ("favour probes a=0.95", favp(0.95)),
         ("favour probes a=0.99", favp(0.99)), ("none (fair share)", PASSIVE)]
GSHORT = ["drop .2", "drop .5", "sel.DoS", "fav .5", "fav .8", "geo", "infl.", "prb .8", "prb .95", "prb .99", "none"]
CAPS = [("persistent", {"byz_strategy": "persistent"}), ("extreme β=0.2", {"byz_strategy": "extreme"}),
        ("extreme β=0.3", {"byz_strategy": "extreme", "beta_ch": 0.3})]
SIGS = ["σ=0", "σ=0.25", "σ=0.67"]
CHK = {"step_log": True}


def ablations(ov):
    out = [("final", ov),
           ("− band (no step limit)", dict({k: v for k, v in ov.items() if k != "ref_clip"}, ref_theta_guard=20.0, ref_theta_middle=20.0)),
           ("− median-of-means (k = 1)", dict(ov, mom_k=1)),
           ("− per-path baseline (coordinates)", {k: v for k, v in ov.items() if k not in ("reading", "pm_E", "pm_cap", "pm_leg_only")}),
           ("− coverage", {k: v for k, v in ov.items() if k != "cover_r"}),
           ("− committee-only probing (all relays probe)", dict(ov, committee_size=20000)),
           ("− log-utilisation (delay loss, η = 10)", dict({k: v for k, v in ov.items() if k != "loss"}, eta=10.0))]
    if ov.get("cap_mode"):
        out.append(("− cap", {k: v for k, v in ov.items() if not k.startswith("cap_")}))
    return out


ABL_SHORT = ["final", "−band", "−MoM", "−pathmin", "−cover", "−committee", "−logutil", "−cap"]


def q4_groups():
    if state().get("q0_use_shadow"):
        old = P.Q
        P.Q = shadow_q()
        try:
            g1 = [x for x in _q4_groups() if x[0][0] in ("F1", "F1lat", "F2", "F2b")]
        finally:
            P.Q = old
        return g1 + [x for x in _q4_groups() if x[0][0] not in ("F1", "F1lat", "F2", "F2b")]
    return _q4_groups()


def _q4_groups():
    ov = final_ov()
    g = []
    for c in SIGS:
        logs = dict(P.REG, list_log=True, idle_log=True) if c == "σ=0.67" else (dict(P.REG, idle_log=True) if c == "σ=0" else dict(CHK, idle_log=True))
        g += [(("F1", "ours", c), ours(ov, c, sd, logs=logs)) for sd in S10]
        for k, _, _ in P.BASES:
            g += [(("F1b", k, c), P.cached_base(k, c, sd)) for sd in S10]
    for k, _, _ in P.BASES:
        g += [(("F1lat", k, "σ=0.67"), P.bcfg(k, "σ=0.67", sd, latency=True)) for sd in S10]
    g += [(("F1lat", "flashflow", "σ=0"), P.bcfg("flashflow", "σ=0", sd, latency=True)) for sd in S10]
    for c in ("switch", "drop"):
        g += [(("F2", "ours", c), ours(ov, c, sd, logs=P.REG)) for sd in S10]
        for k, _, _ in P.BASES:
            g += [(("F2b", k, c), P.bcfg(k, c, sd, latency=True, fixed_guards=True, rounds=R4H if c == "drop" else None)) for sd in S10]
    for nm, a in CAPS:
        logs = dict(P.REG) if nm == "extreme β=0.2" else dict(CHK)
        g += [(("F4", nm), ours(ov, ("cap", a), sd, logs=logs)) for sd in S10]
    for nm, a in GAMES:
        g += [(("F7", nm), ours(ov, ("adv", a), sd, logs=CHK)) for sd in S5]
    g += [(("F8", "ours"), ours(ov, ("adv", MIRAGE), sd, logs=CHK)) for sd in S5]
    g += [(("F8", "ours+fav"), ours(ov, ("adv", favp(0.95, mirage_n=20)), sd, logs=CHK)) for sd in S5]
    from . import eval as E
    from . import fix as X
    for b, extra in (("flashflow", [X.OWN]), ("sbws", [{"sbws": {"avg_days": 5.0}}, X.OWN])):
        g += [(("F8", b), F.build(r4.SC, E.base(R4H, latency=False), F.S067, {"adversary": MIRAGE}, *extra, seed=sd, scheme=b)) for sd in S5]
    for nm, a in ablations(ov):
        g += [(("F9", nm, c), ours(a, c, sd)) for c in ("σ=0.67", "drop") for sd in S3]
    return g


def q4_run(jobs, tags=None):
    g = q4_groups()
    for tag in tags or ["F1", "F1b", "F1lat", "F2", "F2b", "F4", "F7", "F8", "F9"]:
        sub = [x for x in g if x[0][0] == tag]
        print(f"--- {tag}: {len(sub)} configs", flush=True)
        run(sub, jobs)


MD = []


def add(title, df, note=""):
    MD.append(f"\n## {title}\n")
    if note:
        MD.append(note + "\n")
    MD.append(md_table(df))


def theory_checks(res, ov):
    """Cap bound and per-update movement bound in every Ours run of the campaign."""
    thp = float(ov.get("ref_theta_middle", 0.25))
    rows = []
    groups = {}
    for key, os_ in res.items():
        if key[0] in ("F1", "F2", "F4", "F7", "F8") and (key[0] not in ("F1", "F2") or key[1] == "ours") and key[1] not in ("flashflow", "sbws"):
            groups.setdefault(key[0], []).extend(os_)
    for tag, os_ in groups.items():
        cv = [np.asarray(o.get("_capchk", []), float) for o in os_]
        st = [np.asarray(o.get("_steps", []), float) for o in os_]
        n_cap = sum(len(x) for x in cv)
        n_st = sum(len(x) for x in st)
        rows.append({"item": tag, "runs": len(os_),
                     "cap bound: violating updates / updates": f"{int(sum(np.sum(x > 1 + 1e-9) for x in cv))}/{n_cap}" if n_cap else "– (no cap)",
                     "max π̄/cap": f"{max((float(x.max()) for x in cv if len(x)), default=np.nan):.6f}" if n_cap else "–",
                     f"movement bound |log(π̄'/π̄)| ≤ θp={thp:g}: updates over / updates": f"{int(sum(np.sum(x > thp + 1e-9) for x in st))}/{n_st}" if n_st else "– (not logged)",
                     "runs with any movement violation": f"{sum(bool(np.any(x > thp + 1e-9)) for x in st)}/{len(os_)}" if n_st else "–",
                     "max |log(π̄'/π̄)|": f"{max((float(x.max()) for x in st if len(x)), default=np.nan):.3f}" if n_st else "–"})
    return pd.DataFrame(rows)


def q4_report(jobs):
    ov = final_ov()
    st = state()
    P.chosen_ov = final_ov                   # r6 helpers (A4, figures) read the version from here
    res = run(q4_groups(), jobs)
    MD.clear()
    MD.append(f"# Round-6 campaign (Shadow-calibrated queue model; Q1 {'leg-only adopted' if st.get('q1_adopt') else 'spec kept'}; "
              f"Q3 cap {'adopted: ' + st['q3_adopt'] if st.get('q3_adopt') else 'not adopted'})\n\nVersion: `{r4.SCO}` + `{ov}`\n\n"
              "Baseline excess numbers are the cached runs of rounds 4–5 (identical under the new queue model, R1); baselines rerun with the "
              "queue model where latency is reported. " + (f"F1 and F2 (Ours and baseline latency reruns) use Shadow's w(ρ) fit "
              f"(shadow/results/w_fit.json; Q0 rule) — every other item uses the r5 fit. " if st.get("q0_use_shadow") else
              (f"Q0: Shadow's w(ρ) fit changes the headline by ≤ 0.2 pp ({st.get('q0_delta_pp')}), so the r5 fit's numbers stand. "
               if st.get("q0") == "done" else "")) + "Theorem 6.4 and the drift lemma are no longer checked (DESIGN.md).\n")
    S = {}
    for c in SIGS:
        S[("ours", c)] = P.osum(res.get(("F1", "ours", c), []), c)
        for k, _, _ in P.BASES:
            S[(k, c)] = P.bsum(res.get(("F1b", k, c), []), c, lat=res.get(("F1lat", k, c)))
    f1 = P.eff_table(S, SIGS)
    save("tab_f1_efficiency", f1)
    add("F1 Efficiency vs σ (10 seeds)", f1, "Ours: hours 6–8 after the 6-h guard warm-up; baselines: hours 3–4 of 4 h.")
    for c in ("switch", "drop"):
        S[("ours", c)] = P.osum(res.get(("F2", "ours", c), []), c)
        for k, _, _ in P.BASES:
            S[(k, c)] = P.bsum(res.get(("F2b", k, c), []), c, lat=res.get(("F2b", k, c)))
    f2 = P.eff_table(S, ["switch", "drop"])
    save("tab_f2_dynamics", f2)
    add("F2 Aligned switching and capacity drop (10 seeds; guards fixed in the measurement phase for every scheme)", f2,
        "Recovery: minutes until the 1-min excess stays within 1.5× its mean over the 30 min before the drop.")
    rows = []
    for nm, _ in CAPS:
        os_ = res.get(("F4", nm), [])
        sl = slice(W6 + R1H, None)
        rows.append({"strategy": nm + (" (unprojected)" if nm.startswith("extreme") else ""), "seeds": len(os_),
                     "accomplices' share (%)": cell(ms([F.share(o, sl) for o in os_])),
                     "excess, joint (%)": cell(ms([100 * float(np.nanmean(o["excess_joint"][sl])) for o in os_])),
                     "excess, old (%)": cell(ms([100 * float(np.nanmean(o["excess"][sl])) for o in os_])),
                     "accomplices' capacity (%)": f"{F.cap_of(os_):.2f}" if os_ else "–"})
    f4 = pd.DataFrame(rows)
    save("tab_f4_capture", f4)
    add("F4 Capture by dishonest choosers (6 h after the warm-up; 10 seeds)", f4)
    rr = []
    for c in ("σ=0", "σ=0.67"):
        o_, f_ = S[("ours", c)], P.bsum(res.get(("F1b", "flashflow", c), []), c, lat=res.get(("F1lat", "flashflow", c)))
        r = {"σ": c[2:]}
        for q in ("p50", "p90"):
            d, p = r4.paired(o_.get(f"_{q} h3-4", {}), f_.get(f"_{q} h3-4", {}))
            r[f"{q} Ours / FlashFlow (s)"] = f"{cell(o_.get(f'{q} h3-4'), 3)} / {cell(f_.get(f'{q} h3-4'), 3)}"
            r[f"{q} diff"] = f"{1000 * d:+.1f} ms, p = {p:.3f}"
        d, p = r4.paired(o_.get("_over h3-4", {}), f_.get("_over h3-4", {}))
        r["RTT > 25 s Ours / FlashFlow (%)"] = f"{cell(o_.get('overloaded h3-4'))} / {cell(f_.get('overloaded h3-4'))}"
        r["diff"] = f"{d:+.2f} pp, p = {p:.3f}"
        rr.append(r)
    f5 = pd.DataFrame(rr)
    save("tab_f5_rtt", f5)
    add("F5 RTT tail vs FlashFlow (24 h; paired, 10 seeds)", f5)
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
    add("F7 Gaming (5 seeds; attacker holds 5 % of capacity)", f7, "Favour probes: false-alarm rate 0.1.")
    sl8 = lambda k: slice(W6 if k.startswith("ours") else 3 * R1H, None)
    f8 = pd.DataFrame([{"scheme": nm, "attacker share, n = 20 (%)": cell(ms([F.share(o, sl8(k)) for o in res.get(("F8", k), [])])),
                        "middle / exit (%)": f"{cell(ms([100 * np.nanmean(o['att_mid'][sl8(k)]) for o in res.get(('F8', k), [])]))} / "
                                             f"{cell(ms([100 * np.nanmean(o['att_exit'][sl8(k)]) for o in res.get(('F8', k), [])]))}"}
                       for k, nm in (("ours", "Ours"), ("ours+fav", "Ours, MirageFlow + favour probes a = 0.95"),
                                     ("flashflow", "FlashFlow (24 h), own guards"), ("sbws", "Tor (sbws, 5-day), own guards"))])
    save("tab_f8_mirageflow", f8)
    add("F8 MirageFlow, cluster n = 20 (5 seeds; attacker capacity ≈ 4.9 %)", f8)
    rows = []
    for nm, _ in ablations(ov):
        a = P.osum(res.get(("F9", nm, "σ=0.67"), []), "σ=0.67")
        d = P.osum(res.get(("F9", nm, "drop"), []), "drop")
        rows.append({"arm": nm, "static σ=0.67 joint / old (%)": f"{cell(a.get('excess_j'))} / {cell(a.get('excess'))}",
                     "RTT > 25 s static (%)": cell(a.get("overloaded h3-4")), "drop joint / old (%)": f"{cell(d.get('excess_j'))} / {cell(d.get('excess'))}",
                     "recovery old (min) [seeds]": d.get("rec_o", "")})
    f9 = pd.DataFrame(rows)
    save("tab_f9_ablation", f9)
    add("F9 Ablation (3 seeds, σ = 0.67)", f9, "'− coverage' also disables the share floor (it is defined on the readers).")
    tc = theory_checks(res, ov)
    save("tab_t_bounds", tc)
    add("Theory: cap bound and per-update movement bound (every Ours run of the campaign)", tc,
        "Cap bound: π̄(u) ≤ e^θcap × u's measured position share after each update. Movement bound: the validity rule keeps each update within "
        "e^±θp of the previous reference; anything applied after it (the cap's renormalisation) can move a relay further.")
    P.MD = MD
    P.A1(res)
    P.A4()
    P.C7(res)
    open(os.path.join(OUT, "CAMPAIGN_REPORT.md"), "w").write("\n".join(MD) + "\n")
    for nm in ("Q1_REPORT", "Q2_REPORT", "Q3_REPORT", "Q0_REPORT"):
        p = os.path.join(OUT, nm + ".md")
        if os.path.exists(p):
            open(os.path.join(OUT, "CAMPAIGN_REPORT.md"), "a").write("\n\n" + open(p).read())
    figures(res, S, ov)
    tex_tables()


# ---------------------------------------------------------------------------------------------- figures, tex
def figures(res, S, ov):
    os.makedirs(FIGD, exist_ok=True)
    RR.FIGD = FIGD
    plt = RR.plt_setup()
    COL = dict(RR.COL, ff1h="#66C2A5")
    SH = {"ours": "Ours", "flashflow": "FlashFlow 24 h", "ff1h": "FlashFlow 1 h", "peerflow": "PeerFlow", "sbws": "sbws (5-day)", "vanilla": "Tor weights"}
    issues = {}

    def new():
        return plt.subplots(figsize=(3.15, 1.25), constrained_layout=True)
    fig, ax = new(); rows = []
    xs = [float(c[2:]) for c in SIGS]
    for k in P.ORDER:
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
    for i, (nm, _) in enumerate(CAPS):
        v = ms([F.share(o, slice(W6 + R1H, None)) for o in res.get(("F4", nm), [])])
        ax.bar(i, v[0], yerr=v[1], color=COL["ours"], width=0.6, error_kw={"lw": 0.5, "capsize": 1})
        rows.append({"strategy": nm, "share_pct": v[0], "ci": v[1]})
    ax.axhline(P.CAPACITY_ACC, color="k", lw=0.5, ls="--")
    ax.set_xticks(range(len(CAPS))); ax.set_xticklabels(["persistent", "extreme β=.2", "extreme β=.3"]); ax.set_ylabel("accomplices' share (%)")
    issues["fig_capture"] = RR.savefig(fig, "fig_capture", pd.DataFrame(rows))
    fig, ax = new(); rows = []
    for i, (nm, _) in enumerate(GAMES):
        sl = slice(2 * R1H, None) if nm.startswith("baseline inflation") else slice(W6, None)
        v = ms([100 * np.nanmean(o["att_mid"][sl]) for o in res.get(("F7", nm), [])])
        ax.bar(i, v[0], yerr=v[1], color=COL["ours"], width=0.6, error_kw={"lw": 0.5, "capsize": 1})
        rows.append({"attack": nm, "middle_share_pct": v[0], "ci": v[1]})
    ax.axhline(5.0, color="k", lw=0.5, ls="--"); ax.set_yscale("log")
    ax.set_xticks(range(len(GAMES))); ax.set_xticklabels(GSHORT, fontsize=4.0); ax.set_ylabel("attacker middle share (%)")
    issues["fig_gaming"] = RR.savefig(fig, "fig_gaming", pd.DataFrame(rows))
    # Q2 threshold curve
    p2 = os.path.join(OUT, "tab_q2_favour_probes.csv")
    if os.path.exists(p2):
        q2 = pd.read_csv(p2)
        fig, ax = new(); rows = []
        for f, col in ((0.01, "#0047AB"), (0.1, "#D55E00")):
            d = q2[q2["false-alarm rate"].astype(str) == str(f)]
            xs_ = d["catch rate a"].astype(float).values
            ys_ = [float(str(v).split(" ")[0]) for v in d["middle share (%)"]]
            ax.plot(xs_, ys_, marker="o", ms=2, color=col, lw=1.0, label=f"false alarm {f:g}")
            rows += [{"fpr": f, "a": x, "middle_share_pct": y} for x, y in zip(xs_, ys_)]
        fair = state().get("q2_fair", {}).get("mid", np.nan)
        ax.axhline(2 * fair, color="k", lw=0.5, ls="--")
        ax.set_yscale("log"); ax.set_xlabel("probe catch rate a"); ax.set_ylabel("middle share (%)")
        ax.legend(frameon=False, loc="upper left", handlelength=1.2)
        issues["fig_favour_probes"] = RR.savefig(fig, "fig_favour_probes", pd.DataFrame(rows))
    fig, ax = new(); rows = []
    for j, (k, lab) in enumerate((("ours", "Ours"), ("ours+fav", "Ours +prb.95"), ("flashflow", "FlashFlow 24 h"), ("sbws", "sbws (5-day)"))):
        v = ms([F.share(o, slice(W6 if k.startswith("ours") else 3 * R1H, None)) for o in res.get(("F8", k), [])])
        ax.bar(j, v[0], yerr=v[1], color=COL.get(k, COL["ours"]), width=0.6, error_kw={"lw": 0.5, "capsize": 1})
        rows.append({"scheme": lab, "share_pct": v[0], "ci": v[1]})
    ax.axhline(4.92, color="k", lw=0.5, ls="--"); ax.set_xticks(range(4)); ax.set_xticklabels(["Ours", "Ours +prb.95", "FlashFlow 24 h", "sbws (5-day)"], fontsize=5)
    ax.set_ylabel("attacker share (%)")
    issues["fig_mirageflow"] = RR.savefig(fig, "fig_mirageflow", pd.DataFrame(rows))
    fig, ax = new(); rows = []
    ab = ablations(ov)
    for i, (nm, _) in enumerate(ab):
        a = P.osum(res.get(("F9", nm, "σ=0.67"), []), "σ=0.67").get("excess_j", (np.nan, np.nan))
        b = P.osum(res.get(("F9", nm, "drop"), []), "drop").get("excess_j", (np.nan, np.nan))
        ax.bar(i - 0.18, a[0], width=0.34, color=COL["ours"], label="static" if i == 0 else None)
        ax.bar(i + 0.18, b[0], width=0.34, color="#7fa3d6", label="after drop" if i == 0 else None)
        rows.append({"arm": nm, "static_joint": a[0], "drop_joint": b[0]})
    ax.set_yscale("log"); ax.set_xticks(range(len(ab))); ax.set_xticklabels(ABL_SHORT[:len(ab)], fontsize=4.6); ax.set_ylabel("excess, joint (%)")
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
    w = json.load(open(os.path.join(common.DATA_DIR, "r5", "w_fit.json")))
    fig, ax = new(); rows = []
    fits = [("r5 fit (0.3 bands)", w["w_rho"], w["w_s"], "#999999")]
    if os.path.exists(SHADOW_W):
        qs = shadow_q()["queue"]
        fits.append(("Shadow fit (0.1 steps)", qs["w_rho"], qs["w_s"], COL["ours"]))
    for lab, x, y, col in fits:
        ax.plot(x, 1000 * np.asarray(y), marker="o", ms=2, color=col, lw=1.0, label=lab)
        rows += [{"fit": lab, "rho": a, "w_ms": 1000 * b} for a, b in zip(x, y)]
    ax.set_xlabel("utilisation ρ"); ax.set_ylabel("w(ρ) (ms)")
    ax.legend(frameon=False, loc="upper left", handlelength=1.2)
    issues["fig_queue_model"] = RR.savefig(fig, "fig_queue_model", pd.DataFrame(rows))
    json.dump(issues, open(os.path.join(FIGD, "overlap_check.json"), "w"), indent=1, ensure_ascii=False)
    print("overlap check:", {k: len(v) for k, v in issues.items()})


def tex_tables():
    from . import paper_tables as PT
    PT.LINES.clear(); PT.MACROS.clear()
    tabs = []
    spec = [("tab_f1_efficiency", "tab:r6-eff", "Efficiency vs consensus error (10 seeds; Shadow-calibrated queue model).", "Eff"),
            ("tab_f2_dynamics", "tab:r6-dyn", "Aligned switching and capacity drop, guards fixed (10 seeds).", "Dyn"),
            ("tab_f4_capture", "tab:r6-capture", "Capture by dishonest choosers (10 seeds).", "Cap"),
            ("tab_f5_rtt", "tab:r6-rtt", "RTT tail vs FlashFlow (10 seeds).", "Rtt"),
            ("tab_f7_gaming", "tab:r6-gaming", "Gaming (5 seeds).", "Game"),
            ("tab_f8_mirageflow", "tab:r6-mirage", "MirageFlow n = 20 (5 seeds).", "Mirage"),
            ("tab_f9_ablation", "tab:r6-ablation", "Ablation (3 seeds).", "Abl"),
            ("tab_t_bounds", "tab:r6-bounds", "Cap and movement bounds.", "Bound"),
            ("tab_a1_regret", "tab:r6-regret", "Interval regret vs the lemma bound.", "Reg"),
            ("tab_a4_costs", "tab:r6-costs", "Real-network costs.", "Cost"),
            ("tab_c7_coldstart", "tab:r6-cold", "Cold start.", "Cold"),
            ("tab_q1_leg_only", "tab:r6-q1", "Leg-only confirmation (seeds 3010–3019).", "Qone"),
            ("tab_q2_favour_probes", "tab:r6-q2", "Favour-probes threshold (5 seeds).", "Qtwo"),
            ("tab_q3_cap", "tab:r6-q3", "Speed-test cap (tuning seeds).", "Qthree"),
            ("tab_q3_speedtest_traffic", "tab:r6-speedtest", "Speed-test traffic (real network, analytic).", "Speed")]
    for name, label, cap, tag in spec:
        p = os.path.join(OUT, name + ".csv")
        if not os.path.exists(p):
            continue
        df = pd.read_csv(p).fillna("")
        cols = list(df.columns)
        rows = [[PT.tex(str(v)) for v in r] for r in df.values.tolist()]
        tabs.append(PT.tex_table(label, cap, [PT.tex(c) for c in cols], rows, "l" * min(2, len(cols)) + "r" * max(0, len(cols) - 2)))
        key_cols = [c for c in cols[:3] if df[c].dtype == object]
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
                    nm = "Rsix" + PT.mname(tag) + rk + PT.mname(c)[:30]
                    if nm in PT.MACROS:
                        continue
                    PT.macro(nm, m, f"r6/{name}.csv row {i} col '{c}'", h if not np.isnan(h) else None, d=3 if abs(m) < 1 else 2)
    path = os.path.join(OUT, "paper_tables.tex")
    with open(path, "w") as f:
        f.write("% Generated by python -m regretor.experiments.r7 --item Q4report -- do not edit by hand. Round 6.\n"
                "% Needs \\usepackage{booktabs}.\n\n" + "\n".join(PT.LINES) + "\n\n" + "\n".join(tabs))
    print(f"wrote {path}: {len(PT.MACROS)} macros, {len(tabs)} tables")


# ---------------------------------------------------------------------------------------------- reduce, main
_red = F._reduce


def reduce_r7(path):
    import pickle
    r = _red(path)
    if "error" in r:
        return r
    with open(path, "rb") as f:
        o = pickle.load(f)
    wl = (o.get("scheme_stats") or {}).get("wlog") or []
    cc = [w[k] for w in wl for k in ("capchk_mid", "capchk_exit") if k in w]
    if cc:
        r["_capchk"] = np.asarray(cc, float)
    sp = [w[k][0] for w in wl for k in ("step_mid", "step_exit") if k in w]
    if sp:
        r["_steps"] = np.asarray(sp, float)
    return r


F._reduce = reduce_r7


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--item", required=True)
    ap.add_argument("--jobs", type=int, default=11)
    a = ap.parse_args()
    os.makedirs(OUT, exist_ok=True)
    if a.item == "rules":
        set_state(rules=RULES, w_source=SHADOW_W if os.path.exists(SHADOW_W) else "results/data/r5/w_fit.json (Shadow file absent)")
        print(json.dumps(RULES, indent=1, ensure_ascii=False))
        return
    {"D0": d0, "Q0": q0, "Q0F": lambda j: q4_run(j, tags=("F1", "F1lat", "F2", "F2b")), "Q1": q1, "Q2": q2, "Q3": q3, "Q4run": q4_run, "Q4report": q4_report}[a.item](a.jobs)


if __name__ == "__main__":
    main()
