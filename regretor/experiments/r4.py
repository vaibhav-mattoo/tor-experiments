"""Final simulation round: Phase 1 (P1-P4, last design decisions on tuning seeds) and Phase 2 (F1-F10 paper campaign,
A1-A4 analysis, O1-O2 figures and tables). Fresh cache results/cache_final2 (cached baseline runs with identical
configs are hard-linked in from the earlier caches); outputs results/data/final2/, results/figures/final2/.

Ours uses the guard emulation of P1 in every item: a 6-h warm-up in which every client re-draws its guard from the
current guard weights every hour, then the measurement phase with guards fixed. Measurement windows for Ours are
therefore offset by 6 h (static: hours 6-8; switching from 6.5 h; drop at 6 h 37 min). Baselines keep their standard
runs (static hours 3-4 of 4 h; drop at 37 min).

python -m regretor.experiments.r4 --item estimate
python -m regretor.experiments.r4 --item P1 --jobs 11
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
from . import r3

common.CACHE = os.path.join(common.RESULTS, "cache_final2")
OUT = os.path.join(common.DATA_DIR, "final2")
FIGD = os.path.join(common.FIG_DIR, "final2")
TUNE, SEEDS = X.TUNE, X.SEEDS
SEEDS5, SEEDS3 = SEEDS[:5], SEEDS[:3]
SC = F.SC
R1H, R2H, R4H, R6H, R12H = F.R1H, F.R2H, F.R4H, F.R6H, F.R12H
STEP = F.STEP
W6 = 6 * R1H
ms = F.ms
cell, md_table, paired, summ = r3.cell, r3.md_table, r3.paired, r3.summ
ADV_CAP = F.ADV_CAP
STATE = os.path.join(OUT, "choices.json")
OLD_CACHES = [os.path.join(common.RESULTS, d) for d in ("cache_r3", "cache_fix", "cache_overnight", "cache_final")]
KB = 6.0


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


# ---------------------------------------------------------------------------------------------- running with reuse
def run(groups, jobs):
    """F.run in cache_final2, after hard-linking any identical config already computed in an earlier cache."""
    os.makedirs(common.CACHE, exist_ok=True)
    n = 0
    for _, c in groups:
        k = common._key(c) + ".pkl"
        dst = os.path.join(common.CACHE, k)
        if os.path.exists(dst):
            continue
        for d in OLD_CACHES:
            src = os.path.join(d, k)
            if os.path.exists(src):
                try:
                    os.link(src, dst)
                except OSError:
                    import shutil
                    shutil.copy2(src, dst)
                n += 1
                break
    if n:
        print(f"reused {n} cached runs from earlier caches", flush=True)
    return F.run(groups, jobs)


# ---------------------------------------------------------------------------------------------- versions
D6 = r3.d6_spec()          # (sc, ov): c-cp median + median-of-means k = 8, real probe share, B_c = 1000
SCO = D6[0]
GUARD = {"current": {"guard_rule": "avg_ref"}, "oracle": {"guard_rule": "oracle"}}


def learner(eta_g):
    return {"guard_rule": "learn", "guard_eta": float(eta_g), "guard_band": 0.25}


def with_guard(ov, g):
    return dict(ov, guard_period=R1H, guard_warm=W6, **g)


def final_ov(checks=True):
    """The final version after P1-P4 (each falls back as pre-registered); with checks=True also any change adopted by the
    final checks (C5 share floor, C6 eligibility). F3 and F7-F10 keep the pre-check version (checks=False)."""
    st = state()
    ov = dict(D6[1])
    ov = with_guard(ov, st.get("p1_guard", GUARD["current"]))
    if st.get("p2_r"):
        ov["cover_r"] = int(st["p2_r"])
    if st.get("p3_clip"):
        ov["ref_clip"] = True
    if st.get("p4_eta") is not None:
        ov["eta"] = float(st["p4_eta"])
    if checks and st.get("c5_adopt"):
        ov["share_floor"] = True
    if checks and st.get("c6_adopt"):
        ov["cp_eligible"] = True
    return ov


# ---------------------------------------------------------------------------------------------- Ours configs (6-h warm-up)
SWITCH6 = {"capacity": {"process": "switch", "H_change": 360, "switch_phase": W6 + 97 - 360}}
STEP6 = {"capacity": dict(E.STEPC["capacity"], step_round=W6 + STEP)}


def ours(ov, cond, sd, scale=SC, extra=(), logs=None):
    """cond: 'σ=x' | 'switch' | 'drop' | 'long12' | ('cap', strategy dict) | ('adv', adversary dict)."""
    o = dict(ov, **(logs or {}))
    if isinstance(cond, tuple):
        kind, adv = cond
        if kind == "cap":
            rounds = W6 + R6H
            a = dict(ADV_CAP, **adv)
            if a.get("byz_strategy") == "bait_switch":
                a["byz_switch_round"] = W6 + 360
            o = dict(o, capture_log=True)
            return F.build(scale, E.base(rounds, latency=False), F.S067, {"metrics": {"joint_opt": True}}, {"adversary": a}, *extra,
                           {"ours": o}, seed=sd, scheme=SCO)
        return F.build(scale, E.base(W6 + R2H, latency=False), F.S067, {"metrics": {"joint_opt": True}}, {"adversary": adv}, *extra,
                       {"ours": o}, seed=sd, scheme=SCO)
    if cond.startswith("σ="):
        sg = float(cond[2:])
        return F.build(scale, E.base(W6 + R2H, latency=True), {"directory": {"mismatch_sigma": sg}},
                       {"metrics": {"lat_hist_from": W6, "joint_opt": True}}, *extra, {"ours": o}, seed=sd, scheme=SCO)
    if cond == "switch":
        return F.build(scale, E.base(W6 + R2H, latency=True), SWITCH6, F.S067, {"metrics": {"lat_hist_from": W6 + R1H // 2, "joint_opt": True}},
                       *extra, {"ours": o}, seed=sd, scheme=SCO)
    if cond == "drop":
        return F.build(scale, E.base(W6 + R2H, latency=True), STEP6, F.S067, {"metrics": {"lat_hist_from": W6 + STEP + 180, "joint_opt": True}},
                       *extra, {"ours": o}, seed=sd, scheme=SCO)
    if cond == "long12":
        return F.build(scale, E.base(W6 + R12H, latency=False), SWITCH6, F.S067, {"metrics": {"joint_opt": True}}, *extra,
                       {"ours": o}, seed=sd, scheme=SCO)
    raise ValueError(cond)


def owin(cond):
    if cond.startswith("σ="):
        return slice(W6, W6 + R2H)
    if cond == "switch":
        return slice(W6 + R1H // 2, None)
    return slice(W6 + STEP + 180, W6 + STEP + 360)


def osumm(os_, cond):
    """Ours summary in the measurement phase: joint and old excess, tails (late histogram), overloaded relays, recovery."""
    if not os_:
        return {}
    w = owin(cond)
    r = {"excess_j": ms([100 * float(np.nanmean(o["excess_joint"][w])) for o in os_]),
         "excess": ms([100 * float(np.nanmean(o["excess"][w])) for o in os_]),
         "_seeds_j": {o["cfg"]["seed"]: 100 * float(np.nanmean(o["excess_joint"][w])) for o in os_},
         "_seeds": {o["cfg"]["seed"]: 100 * float(np.nanmean(o["excess"][w])) for o in os_}}
    if "over_frac_late" in os_[0]:
        r["over_relays"] = ms([float(np.sum(o["over_frac_late"] >= 0.25)) for o in os_])
    if os_[0].get("lat_hist_late") is not None:
        r.update(r3.rtt_summary(os_))
    if cond == "drop":
        pre = [float(np.nanmean(o["excess"][W6 + STEP - 72:W6 + STEP])) for o in os_]
        rec = [F.recovery_min(np.asarray(o["excess"][W6:]), p) for o, p in zip(os_, pre)]
        rr = [x for x in rec if not np.isnan(x)]
        r["recovery"] = ms(rr) if rr else (np.nan, np.nan)
        r["recovered"] = f"{len(rr)}/{len(os_)}"
    return r


def bsumm(os_, cond):
    """Baselines (standard runs): r3.summ plus recovery fields."""
    if not os_:
        return {}
    c = cond if cond.startswith("σ") or cond in ("switch", "drop") else cond
    return summ(os_, c)


# ---------------------------------------------------------------------------------------------- baselines
OWN_BASE = {"flashflow": ("FlashFlow", {}), "peerflow": ("PeerFlow", {}), "sbws": ("Tor (sbws, 5-day averaging)", {"sbws": {"avg_days": 5.0}})}
CONS_BASE = {"car": "CAR", "predictor": "PredicTor", "claps_cr": "CLAPS", "vanilla": "Tor (fixed weights)"}


def base_cfgs(tag, scheme, conds, seeds):
    """Standard baseline runs with the joint metric and tails. FlashFlow and PeerFlow are built exactly as in r3 (so
    cached runs are reused); sbws adds 5-day averaging; consensus-guard schemes have no own weights."""
    if scheme in ("flashflow", "peerflow"):
        return [((tag, scheme, c), cf) for (_, _, c), cf in r3.ff_cfgs(tag, conds, seeds, scheme=scheme, joint=True)]
    own = scheme in OWN_BASE
    extra = [OWN_BASE[scheme][1]] if own else []
    if own:
        extra.append(X.OWN)
    out = []
    for c in conds:
        lt = {"metrics": {"lat_hist_from": r3.late_from(c), "joint_opt": True}}
        for sd in seeds:
            if c.startswith("σ"):
                cf = F.build(SC, E.base(R4H, latency=True), {"directory": {"mismatch_sigma": r3.SIG[c]}}, lt, *extra, seed=sd, scheme=scheme)
            elif c == "long12":
                cf = F.build(SC, E.base(R12H, latency=False), F.SWITCH, F.S067, {"metrics": {"joint_opt": True}}, *extra, seed=sd, scheme=scheme)
            else:
                cf = F.build(SC, E.base(R2H, latency=True), F.SWITCH if c == "switch" else F.STEPC, F.S067, lt, *extra, seed=sd, scheme=scheme)
            out.append(((tag, scheme, c), cf))
    return out


def ff_long(tag, scheme, seeds):
    return [((tag, scheme, "long12"), F.build(SC, E.base(R12H, latency=False), F.SWITCH, F.S067, {"metrics": {"joint_opt": True}}, X.OWN,
                                              seed=sd, scheme=scheme)) for sd in seeds]


# ---------------------------------------------------------------------------------------------- Phase 1 rules
RULES = {
    "P1": ("Guard learner passes if at σ = 0.67 (tuning seeds, measurement hours 6-8) its joint excess is within 0.5 pp of "
           "FlashFlow (own guards) and RTT > 25 s ≤ 1 %. If η_g = 0.3 fails, η_g ∈ {0.1, 1} are tried at σ = 0.67. Final = "
           "the passing η_g with the lowest joint excess; if none passes, the arm (any rule, incl. current and the learner "
           "variants; the oracle is a reference, not a choice) with the lowest joint excess whose RTT > 25 s ≤ 2 %; otherwise "
           "the current rule."),
    "P2": ("Readers-only median + coverage with r ∈ {9, 15} (12-h hourly switching after the warm-up, and extreme "
           "unprojected capture β = 0.2; tuning seeds). Choose the smaller r whose hours 9-12 excess (old metric) is within "
           "1 pp of its hours 3-6 excess and whose capture is no worse than the same version without the fix (P1 choice; "
           "stands in for D6 on these seeds) by more than 0.5 pp; else the r with the lower hours 9-12 excess."),
    "P3": ("Validity rule (new reference clipped to within e^{θ_p} of the previous): adopt unless it worsens static σ = 0.67 "
           "or drop excess (old metric, tuning seeds) by more than 0.2 pp. Extreme capture at β = 0.3 (seeds 3000-3004) is "
           "reported with and without it."),
    "P4": "η ∈ {0.5, 1} with the P1-P3 version, static σ = 0.67 and drop (tuning seeds): keep η = 1 unless η = 0.5 is at "
          "least as good on both (old metric and joint excess both ≤).",
}


def tail_ok(s, thr):
    v = s.get("overloaded h3-4", (np.inf,))[0]
    return v <= thr


def p1_run(jobs):
    set_state(rules=RULES)
    ov0 = dict(D6[1])
    arms = [("current rule (averaged middle reference)", GUARD["current"]), ("learner η_g = 0.3", learner(0.3)), ("oracle (∝ true capacity)", GUARD["oracle"])]
    conds = ["σ=0", "σ=0.67"]
    groups = [(("P1", nm, c), ours(with_guard(ov0, g), c, sd)) for nm, g in arms for c in conds for sd in TUNE]
    groups += base_cfgs("P1ff", "flashflow", conds, TUNE)
    res = run(groups, jobs)
    S = {(nm, c): osumm(res.get(("P1", nm, c), []), c) for nm, _ in arms for c in conds}
    FF = {c: bsumm(res.get(("P1ff", "flashflow", c), []), c) for c in conds}
    lab = "learner η_g = 0.3"
    ff = FF["σ=0.67"]["excess_j"][0]
    passes = lambda s: s["excess_j"][0] <= ff + 0.5 and tail_ok(s, 1.0)
    cand = {}
    if passes(S[(lab, "σ=0.67")]):
        cand[0.3] = S[(lab, "σ=0.67")]
    else:
        extra = [(f"learner η_g = {e:g}", learner(e)) for e in (0.1, 1.0)]
        res2 = run([(("P1", nm, "σ=0.67"), ours(with_guard(ov0, g), "σ=0.67", sd)) for nm, g in extra for sd in TUNE], jobs)
        for nm, g in extra:
            S[(nm, "σ=0.67")] = osumm(res2.get(("P1", nm, "σ=0.67"), []), "σ=0.67")
        arms += extra
        for nm, g in [(lab, learner(0.3))] + extra:
            if passes(S[(nm, "σ=0.67")]):
                cand[g["guard_eta"]] = S[(nm, "σ=0.67")]
    gmap = dict(arms)
    if cand:
        eta = min(cand, key=lambda e: cand[e]["excess_j"][0])
        choice, why = learner(eta), f"learner η_g = {eta:g} passes (joint within 0.5 pp of FlashFlow, RTT > 25 s ≤ 1 %)"
    else:
        ok = [(nm, S[(nm, "σ=0.67")]) for nm, _ in arms if not nm.startswith("oracle") and tail_ok(S[(nm, "σ=0.67")], 2.0)]
        if ok:
            nm = min(ok, key=lambda x: x[1]["excess_j"][0])[0]
            choice, why = gmap[nm], f"no learner passes; fallback: lowest joint excess with RTT > 25 s ≤ 2 %: {nm}"
        else:
            choice, why = GUARD["current"], "no arm passes; fallback: the current rule"
    rows = []
    for nm, _ in arms:
        for c in conds:
            s = S.get((nm, c))
            if s:
                rows.append({"guard rule": nm, "condition": c, "excess, joint (%)": cell(s["excess_j"]), "p90 RTT h6–8 (s)": cell(s.get("p90 h3-4")),
                             "RTT > 25 s h6–8 (%)": cell(s.get("overloaded h3-4")), "overloaded relays / seed": cell(s.get("over_relays"), 1),
                             "excess, old metric (%)": cell(s["excess"])})
    for c in conds:
        s = FF[c]
        rows.append({"guard rule": "FlashFlow, own guards", "condition": c, "excess, joint (%)": cell(s["excess_j"]), "p90 RTT h6–8 (s)": cell(s.get("p90 h3-4")),
                     "RTT > 25 s h6–8 (%)": cell(s.get("overloaded h3-4")), "overloaded relays / seed": cell(s.get("over_relays"), 1),
                     "excess, old metric (%)": cell(s["excess"])})
    df = pd.DataFrame(rows)
    save("tab_p1_guards", df)
    cur, orc = S[(arms[0][0], "σ=0.67")]["excess_j"][0], S[("oracle (∝ true capacity)", "σ=0.67")]["excess_j"][0]
    chosen_nm = [nm for nm, g in arms if g == choice]
    ch = S.get((chosen_nm[0], "σ=0.67"), {}) if chosen_nm else {}
    gap = (f"At σ = 0.67: current rule {cur:.2f} %, oracle {orc:.2f} %, FlashFlow {ff:.2f} %, chosen {ch.get('excess_j', (np.nan,))[0]:.2f} % joint "
           f"excess. Of the current rule's gap to FlashFlow ({cur - ff:+.2f} pp), the oracle guard rule closes {cur - orc:+.2f} pp; the remaining "
           f"{orc - ff:+.2f} pp is not the guard rule (it is the middle/exit routing given capacity-proportional guards).")
    set_state(p1_guard=choice, p1_why=why, p1_oracle_gap=gap)
    md = ["# P1: guard weights with feedback (tuning seeds 1000–1002; 6-h warm-up with hourly guard re-draws, then 2 h with guards fixed)\n",
          f"Rule (pre-registered): {RULES['P1']}\n", f"**Choice: {choice}** — {why}.\n", f"**Oracle gap.** {gap}\n", md_table(df)]
    open(os.path.join(OUT, "P1_REPORT.md"), "w").write("\n".join(md))
    print("\n".join(md))


def starved(o):
    from ..waterfill import optimum
    L = o.get("load_log")
    if L is None:
        return np.nan, np.nan
    c, gl = L["c"], L["gl"]
    N = float(L["ml"].sum())
    xm, xe, _, _ = optimum(c, gl + L["bg"], N, N, r3.xe_mask(o))
    opt = (xm + xe) / max((xm + xe).sum(), 1e-300)
    pool = L["ml"] + L["el"]
    act = pool / max(pool.sum(), 1e-300)
    st = (opt > 1e-4) & (act < 0.1 * opt)
    return float(st.sum()), 100 * float(opt[st].sum())


def p2_run(jobs):
    base = with_guard(dict(D6[1]), state()["p1_guard"])
    arms = [("no fix", base)] + [(f"readers-only + coverage r = {r}", dict(base, cover_r=r)) for r in (9, 15)]
    groups = []
    for nm, ov in arms:
        groups += [(("P2", nm, "long12"), ours(ov, "long12", sd, logs={"load_log_from": W6 + 9 * R1H})) for sd in TUNE]
        groups += [(("P2", nm, "cap"), ours(ov, ("cap", {"byz_strategy": "extreme"}), sd)) for sd in TUNE]
    res = run(groups, jobs)
    rows, M = [], {}
    for nm, ov in arms:
        lo = res.get(("P2", nm, "long12"), [])
        cp = res.get(("P2", nm, "cap"), [])
        blk = lambda h: ms([100 * np.nanmean(o["excess"][W6 + h * R1H:W6 + (h + 3) * R1H]) for o in lo])
        blkj = lambda h: ms([100 * np.nanmean(o["excess_joint"][W6 + h * R1H:W6 + (h + 3) * R1H]) for o in lo])
        sv = [starved(o) for o in lo]
        m = {"h36": blk(3)[0], "h912": blk(9)[0], "cap": ms([F.share(o, slice(W6 + R1H, None)) for o in cp])[0]}
        M[nm] = m
        r = {"arm": nm}
        for h in (0, 3, 6, 9):
            r[f"{h}–{h + 3} h, old (%)"] = cell(blk(h))
        for h in (0, 3, 6, 9):
            r[f"{h}–{h + 3} h, joint (%)"] = cell(blkj(h))
        r["starved relays h9–12"] = cell(ms([x[0] for x in sv]), 1)
        r["optimal share on starved (%)"] = cell(ms([x[1] for x in sv]), 1)
        r["extreme capture β=0.2 (%)"] = cell(ms([F.share(o, slice(W6 + R1H, None)) for o in cp]))
        r["probe share sim (%)"] = cell(ms([100 * o["probe_frac"] for o in lo]), 3)
        rows.append(r)
    df = pd.DataFrame(rows)
    save("tab_p2_starvation", df)
    nofix = M["no fix"]
    choice, why = None, ""
    for r_ in (9, 15):
        m = M[f"readers-only + coverage r = {r_}"]
        if abs(m["h912"] - m["h36"]) <= 1.0 and m["cap"] <= nofix["cap"] + 0.5:
            choice, why = r_, f"r = {r_}: hours 9–12 within 1 pp of hours 3–6 ({m['h912']:.2f} vs {m['h36']:.2f}) and capture {m['cap']:.2f} vs {nofix['cap']:.2f}"
            break
    if choice is None:
        choice = min((9, 15), key=lambda r_: M[f"readers-only + coverage r = {r_}"]["h912"])
        why = f"neither r meets both conditions; fallback: lower hours 9–12 excess -> r = {choice}"
    set_state(p2_r=choice, p2_why=why)
    md = ["# P2: starvation fix (tuning seeds; 12-h hourly switching after the 6-h warm-up; hours counted from the end of the warm-up)\n",
          f"Rule (pre-registered): {RULES['P2']}\n", f"**Choice: r = {choice}** — {why}.\n", md_table(df)]
    open(os.path.join(OUT, "P2_REPORT.md"), "w").write("\n".join(md))
    print("\n".join(md))


def p3_run(jobs):
    st = state()
    base = dict(with_guard(dict(D6[1]), st["p1_guard"]), cover_r=int(st["p2_r"]))
    arms = [("no validity rule", base), ("validity rule", dict(base, ref_clip=True))]
    groups = []
    for nm, ov in arms:
        groups += [(("P3", nm, "cap0.3"), ours(ov, ("cap", {"byz_strategy": "extreme", "beta_ch": 0.3}), sd)) for sd in SEEDS5]
        groups += [(("P3", nm, c), ours(ov, c, sd)) for c in ("σ=0.67", "drop") for sd in TUNE]
    res = run(groups, jobs)
    rows, M = [], {}
    for nm, _ in arms:
        cp = res.get(("P3", nm, "cap0.3"), [])
        s67, sd_ = osumm(res.get(("P3", nm, "σ=0.67"), []), "σ=0.67"), osumm(res.get(("P3", nm, "drop"), []), "drop")
        M[nm] = (s67["excess"][0], sd_["excess"][0])
        rows.append({"arm": nm, "extreme β=0.3 capture (%)": cell(ms([F.share(o, slice(W6 + R1H, None)) for o in cp])),
                     "extreme β=0.3 excess (%)": cell(ms([100 * float(np.nanmean(o["excess"][W6 + R1H:])) for o in cp])),
                     "seeds with excess > 10 %": sum(float(np.nanmean(o["excess"][W6 + R1H:])) > 0.10 for o in cp),
                     "static σ=0.67 old / joint (%)": f"{cell(s67['excess'])} / {cell(s67['excess_j'])}",
                     "drop old / joint (%)": f"{cell(sd_['excess'])} / {cell(sd_['excess_j'])}"})
    df = pd.DataFrame(rows)
    save("tab_p3_validity", df)
    a, b = M["no validity rule"], M["validity rule"]
    adopt = (b[0] - a[0] <= 0.2) and (b[1] - a[1] <= 0.2)
    why = f"static {b[0]:.2f} vs {a[0]:.2f}, drop {b[1]:.2f} vs {a[1]:.2f} (old metric) -> " + ("adopt" if adopt else "reject (worsens by > 0.2 pp)")
    set_state(p3_clip=adopt, p3_why=why)
    md = ["# P3: validity rule\n", f"Rule (pre-registered): {RULES['P3']}\n", f"**Choice: {'adopt' if adopt else 'reject'}** — {why}.\n", md_table(df)]
    open(os.path.join(OUT, "P3_REPORT.md"), "w").write("\n".join(md))
    print("\n".join(md))


def p4_run(jobs):
    st = state()
    base = dict(with_guard(dict(D6[1]), st["p1_guard"]), cover_r=int(st["p2_r"]))
    if st.get("p3_clip"):
        base["ref_clip"] = True
    arms = [(f"η = {e:g}", dict(base, eta=e)) for e in (1.0, 0.5)]
    res = run([(("P4", nm, c), ours(ov, c, sd)) for nm, ov in arms for c in ("σ=0.67", "drop") for sd in TUNE], jobs)
    S = {(nm, c): osumm(res.get(("P4", nm, c), []), c) for nm, _ in arms for c in ("σ=0.67", "drop")}
    rows = [{"step": nm, "static σ=0.67 joint / old (%)": f"{cell(S[(nm, 'σ=0.67')]['excess_j'])} / {cell(S[(nm, 'σ=0.67')]['excess'])}",
             "drop joint / old (%)": f"{cell(S[(nm, 'drop')]['excess_j'])} / {cell(S[(nm, 'drop')]['excess'])}",
             "recovery (min) [seeds]": f"{cell(S[(nm, 'drop')].get('recovery'))} [{S[(nm, 'drop')].get('recovered')}]"} for nm, _ in arms]
    df = pd.DataFrame(rows)
    save("tab_p4_eta", df)
    ok = all(S[("η = 0.5", c)][k][0] <= S[("η = 1", c)][k][0] for c in ("σ=0.67", "drop") for k in ("excess", "excess_j"))
    eta = 0.5 if ok else 1.0
    set_state(p4_eta=eta, p4_why=("η = 0.5 at least as good on both" if ok else "η = 0.5 not at least as good on both -> keep η = 1"))
    md = ["# P4: step size\n", f"Rule (pre-registered): {RULES['P4']}\n", f"**Choice: η = {eta:g}.**\n", md_table(df)]
    open(os.path.join(OUT, "P4_REPORT.md"), "w").write("\n".join(md))
    print("\n".join(md))
    print_final()


def print_final():
    st = state()
    ov = final_ov()
    msg = ["# FINAL VERSION (Phase 1)\n", f"`{SCO}` + `{ov}`\n",
           f"- P1 guard weights: {st.get('p1_guard')} — {st.get('p1_why')}", f"- P2 starvation fix: r = {st.get('p2_r')} — {st.get('p2_why')}",
           f"- P3 validity rule: {'on' if st.get('p3_clip') else 'off'} — {st.get('p3_why')}", f"- P4 step size: η = {st.get('p4_eta')} — {st.get('p4_why')}",
           f"- Oracle gap: {st.get('p1_oracle_gap')}"]
    open(os.path.join(OUT, "FINAL_VERSION.md"), "w").write("\n".join(msg) + "\n")
    set_state(final_ov=ov)
    print("\n".join(msg))


# ---------------------------------------------------------------------------------------------- Phase 2 configs
SIGS = ["σ=0", "σ=0.25", "σ=0.5", "σ=0.67"]
REG = {"regret_log": True, "pos_log": True, "step_log": True}
GAMES = [("drop φ=0.2", {"kind": "drop_fraction", "frac": 0.05, "phi": 0.2}), ("drop φ=0.5", {"kind": "drop_fraction", "frac": 0.05, "phi": 0.5}),
         ("selective DoS", {"kind": "selective_dos", "frac": 0.05})] + \
        [(f"favour-new f={f:g}", {"kind": "favor_new", "frac": 0.05, "favor_f": f}) for f in (0.2, 0.5, 0.8)] + \
        [("geo spoof +50 ms", {"kind": "passive", "frac": 0.05, "geo_spoof_ms": 50.0}), ("none (fair share)", {"kind": "passive", "frac": 0.05})]
CAPS = [("honest", {"beta_ch": 0.0}), ("persistent", {"byz_strategy": "persistent"}), ("bait-and-switch", {"byz_strategy": "bait_switch"}),
        ("extreme β=0.2", {"byz_strategy": "extreme"}), ("extreme β=0.3", {"byz_strategy": "extreme", "beta_ch": 0.3})]


def ablations(ov):
    k1 = dict(ov, mom_k=1)
    a = [("final", ov),
         ("− band (no step limit)", dict({k: v for k, v in ov.items() if k != "ref_clip"}, ref_theta_guard=20.0, ref_theta_middle=20.0)),
         ("− median-of-means (k = 1)", k1),
         ("− geo-correction", dict(ov, geo_correct=False)),
         ("− coverage fix", {k: v for k, v in ov.items() if k != "cover_r"}),
         ("− log-utilisation (delay loss, η = 10)", dict({k: v for k, v in ov.items() if k not in ("loss",)}, eta=10.0)),
         ("− committee-only probing (all relays probe)", dict(ov, committee_size=20000))]
    return a


def f_groups(jobs, items):
    ov = final_ov()
    ov0 = final_ov(checks=False)
    g = []
    if "F1" in items or "F5" in items or "F6" in items:
        for c in SIGS:
            logs = dict(REG, list_log=True, load_log_from=W6, implied_log_from=W6) if c == "σ=0.67" else (dict(REG, load_log_from=W6) if c == "σ=0" else {})
            g += [(("F1", "ours", c), ours(ov, c, sd, logs=logs)) for sd in SEEDS]
        for b in list(OWN_BASE) + list(CONS_BASE):
            g += base_cfgs("F1b", b, SIGS, SEEDS)
    if "F2" in items:
        for c in ("switch", "drop"):
            g += [(("F2", "ours", c), ours(ov, c, sd, logs=REG)) for sd in SEEDS]
        for b in list(OWN_BASE) + list(CONS_BASE):
            g += base_cfgs("F2b", b, ["switch", "drop"], SEEDS)
    if "F3" in items:
        g += [(("F3", "ours", "long12"), ours(ov0, "long12", sd, logs=REG)) for sd in SEEDS]
        for b in ("flashflow", "peerflow"):
            g += ff_long("F3b", b, SEEDS)
    if "F4" in items:
        for nm, a in CAPS:
            logs = dict(REG, drift_log=True, implied_log_from=W6) if nm.startswith("extreme β=0.2") else dict(drift_log=True)
            g += [(("F4", nm), ours(ov, ("cap", a), sd, logs=logs)) for sd in SEEDS]
    if "F7" in items:
        for nm, a in GAMES:
            g += [(("F7", nm), ours(ov0, ("adv", a), sd, logs={"att_lat_log": True, "implied_log_from": W6})) for sd in SEEDS5]
    if "F8" in items:
        for n in (5, 20):
            adv = {"adversary": {"kind": "mirageflow", "frac": 0.05, "cluster_n": n}}
            g += [(("F8", "ours", n), ours(ov0, ("adv", adv["adversary"]), sd)) for sd in SEEDS5]
            for b, extra in (("flashflow", [X.OWN]), ("sbws", [{"sbws": {"avg_days": 5.0}}, X.OWN])):
                g += [(("F8", b, n), F.build(SC, E.base(R4H, latency=False), F.S067, adv, *extra, seed=sd, scheme=b)) for sd in SEEDS5]
    if "F9" in items:
        for nm, a in ablations(ov0):
            if nm == "final":
                continue
            g += [(("F9", nm, c), ours(a, c, sd, logs={"step_log": True})) for c in ("σ=0.67", "drop") for sd in SEEDS5]
        nb = dict(ablations(ov0))["− band (no step limit)"]
        g += [(("F9", "− band (no step limit)", "cap"), ours(nb, ("cap", {"byz_strategy": "extreme"}), sd, logs={"step_log": True})) for sd in SEEDS5]
        g += [(("F9", "final", "cap"), ours(ov0, ("cap", {"byz_strategy": "extreme"}), sd, logs={"step_log": True})) for sd in SEEDS5]
        g += [(("F9", "final", c), ours(ov0, c, sd, logs={"step_log": True})) for c in ("σ=0.67", "drop") for sd in SEEDS5]
    if "F10" in items:
        for n in (1500, 3000):
            scale, sov = O.scale_ov(n)
            for c in ("σ=0.67", "drop"):
                g += [(("F10", n, "ours", c), ours(ov0, c, sd, scale=scale, extra=(sov,))) for sd in SEEDS3]
            for nm, cf in r3_d3_ff(n):
                g.append((("F10", n, "flashflow", nm), cf))
    return g


def r3_d3_ff(n):
    """FlashFlow at scale, built exactly as in r3.d3_run (reused from the cache)."""
    scale, sov = O.scale_ov(n)
    out = []
    for sd in SEEDS3:
        out.append(("σ=0.67", F.build(scale, E.base(R4H, latency=True), sov, F.S067, {"metrics": {"lat_hist_from": R1H * 3, "joint_opt": True}},
                                      {}, X.OWN, seed=sd, scheme="flashflow")))
        out.append(("drop", F.build(scale, E.base(R2H, latency=True), sov, F.S067, F.STEPC, {"metrics": {"lat_hist_from": STEP + 180, "joint_opt": True}},
                                    {}, X.OWN, seed=sd, scheme="flashflow")))
    return out


# ---------------------------------------------------------------------------------------------- estimate
def estimate(jobs=11):
    """Single-core seconds: Ours (k = 8, 654 relays) ≈ 15 s per simulated hour (+10 % with latency and the joint metric);
    3,000 relays ≈ 4.5×; baselines from the cache measurements (CAR 28 s/h, PredicTor 75 s/h, others ≤ 3 s/h)."""
    h = 16.5
    p1 = (3 * 2 * 3 + 3 + 2 * 3) * 8 * h
    p2 = 3 * 3 * (18 + 12) * h
    p3 = 2 * (5 * 12 + 2 * 3 * 8) * h
    p4 = 2 * 2 * 3 * 8 * h
    f1 = 40 * 8 * h + 40 * 4 * (28 + 75 + 9) / 3 * 1.2
    f2 = 20 * 8 * h + 20 * 2 * (28 + 75 + 9) / 3
    f3 = 10 * 18 * h + 20 * 12 * 2
    f4 = 50 * 12 * h
    f7 = 40 * 8 * h
    f8 = 10 * 8 * h + 20 * 4 * 2
    f9 = (6 * 2 * 5 * 8 + 10 * 12 + 10 * 8) * h * 1.3
    f10 = 12 * 8 * h * 3.5
    tot = {"Phase 1 (P1–P4)": p1 + p2 + p3 + p4, "F1": f1, "F2": f2, "F3": f3, "F4": f4, "F7": f7, "F8": f8, "F9": f9, "F10": f10}
    for k, v in tot.items():
        print(f"  {k}: ≈ {v / jobs / 60:.0f} min")
    t = sum(tot.values()) / jobs / 3600
    print(f"  total compute ≈ {t:.1f} h on {jobs} workers (+ ≈ 0.5 h analysis, figures and documents)")
    return t


# ---------------------------------------------------------------------------------------------- main
def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--item", required=True)
    ap.add_argument("--jobs", type=int, default=11)
    a = ap.parse_args()
    os.makedirs(OUT, exist_ok=True)
    it = a.item
    if it == "estimate":
        estimate(a.jobs)
    elif it == "rules":
        set_state(rules=RULES)
        print(json.dumps(RULES, indent=1, ensure_ascii=False))
    elif it in ("P1", "P2", "P3", "P4"):
        {"P1": p1_run, "P2": p2_run, "P3": p3_run, "P4": p4_run}[it](a.jobs)
    elif it == "final":
        print_final()
    elif it.startswith("F"):
        items = it.split(",")
        F.run if False else None
        res = run(f_groups(a.jobs, items), a.jobs)
        print(f"{it}: {sum(len(v) for v in res.values())} runs reduced")
    elif it in globals() and callable(globals()[it]):
        globals()[it](a.jobs)


if __name__ == "__main__":
    main()
