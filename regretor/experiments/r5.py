"""Final checks C1-C7 before freezing the campaign (results/data/final2/checks/; cache results/cache_final2).

python -m regretor.experiments.r5 --item rules
python -m regretor.experiments.r5 --item C1 --jobs 11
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
from .r4 import W6, R1H, R2H, R4H, R12H, STEP, SEEDS, TUNE, SC, SCO, ms, cell, md_table, osumm, final_ov

OUT = os.path.join(r4.OUT, "checks")
FIGD = r4.FIGD
SWITCHA = {"capacity": {"process": "switch", "H_change": 360, "switch_phase": 97 - 360}}   # switches at 97 + 360 j (as Ours after W6)
FIRST = 97


def save(name, df):
    os.makedirs(OUT, exist_ok=True)
    df.to_csv(os.path.join(OUT, name + ".csv"), index=False)


def report(name, lines):
    os.makedirs(OUT, exist_ok=True)
    open(os.path.join(OUT, name + ".md"), "w").write("\n".join(lines) + "\n")
    print("\n".join(lines))


RULES = {
    "C1": "Pass if (i) max relative difference in F* between waterfill.joint_optimum and cvxpy (CLARABEL) on 20 snapshots ≤ 1e-6; "
          "(ii) 0 rounds with F*_joint > F*_conditional (tolerance 1e-9 relative) in all F1–F3 runs; (iii) 0 rounds where the solver "
          "ended with rel > 1e-7 or at the 60-iteration cap, and the replayed F*_joint equals the logged one; (iv) a cold-started window "
          "matches the warm-started values within 1e-6. Otherwise fix the solver and recompute every joint number.",
    "C2": "Aligned switching windows: every scheme switches at offsets 97 + 360 j from the start of its measurement phase; excess is "
          "measured from the first switch (offset 97) to the end of the run (2 switches in the 2-h runs, 12 in the 12-h runs).",
    "C4": "Recovery = minutes after the drop until the 1-min excess stays within 1.5× the mean over the 30 min before the drop; on both "
          "metrics.",
    "C5_explain": "Underused relays explain the regret if, in at least 50 % of (seed, position, 1-h interval) cases in the static "
                  "σ = 0.67 runs, the best relay in hindsight (all relays) has a mean reference share below 0.5 × its water-filling "
                  "optimal share (measurement-phase average).",
    "C5_fix": "Only if C5_explain holds: test the share floor (π̄(u) ≥ e^{-θ_p} × its share at the last update where ≥ ⌈r/2⌉ members "
              "read it). Adopt if, on tuning seeds, it lowers the interval regret (static σ = 0.67, middle, 1 h, comparator ≥ 0.01 % "
              "of capacity) AND the 12-h drift (hours 9–12 minus hours 3–6, old metric) without raising static σ = 0.67 or drop excess "
              "(old metric) by more than 0.2 pp.",
    "C6": "Eligibility: seats only for choosers whose expected client circuits to a typical successor per period (N × chooser share × "
          "15 rounds × Σπ̄²) are at least their probe circuits to it (k × q_eff(Σπ̄²), q_eff including coverage r/100); fall back to all "
          "choosers if none is eligible. Adopt if, on tuning seeds, the smallest-seat-decile A3 probe:client ratio falls below 1 "
          "without raising static σ = 0.67 or drop excess (old metric) by more than 0.2 pp or extreme-capture (β = 0.2) share by more "
          "than 0.5 pp.",
    "C7": "Cold start: excess over the 6-h warm-up from consensus weights (F1 runs); time until the 5-min smoothed excess stays within "
          "1 pp of the measurement-phase level.",
}


# ---------------------------------------------------------------------------------------------- C1
def _msgs_n(env, cfg, t):
    act = env.active_clients(t)
    cid = np.repeat(act, env.rate)
    rate = cfg["adversary"]["byz_client_rate"]
    byz = env.byz_client[cid]
    n = len(cid)
    if rate > 1 and byz.any():
        n += int(byz.sum()) * (rate - 1)
    return n


def replay(cfg, logged=None, cold_window=None):
    """Replay the environment of a run and the warm-started solver; return counts and the comparison with the logged F*."""
    from ..env import Env
    from ..waterfill import joint_optimum
    env = Env(cfg)
    x0 = None
    bad_rel = cap = 0
    maxdiff = 0.0
    cold = []
    for t in range(cfg["time"]["rounds"]):
        env.step(t)
        env.directory(t)
        n = _msgs_n(env, cfg, t)
        info = {}
        Fj, x0, rel = joint_optimum(env.c, env.bg, float(n), env.guard, env.exit, x0=x0, info=info)
        bad_rel += rel > 1e-7
        cap += info["iters"] >= 60
        if logged is not None and np.isfinite(logged[t]):
            maxdiff = max(maxdiff, abs(Fj - logged[t]) / logged[t])
        if cold_window is not None and cold_window[0] <= t < cold_window[1]:
            Fc, _, _ = joint_optimum(env.c, env.bg, float(n), env.guard, env.exit, iters=500, tol=1e-13)
            cold.append(abs(Fc - Fj) / Fc)
    return dict(rounds=cfg["time"]["rounds"], rel_gt_tol=int(bad_rel), at_cap=int(cap), max_rel_diff_vs_logged=maxdiff,
                cold_max_rel=float(max(cold)) if cold else np.nan)


def qp_check(c, a, n, g, ex):
    import cvxpy as cp
    from ..waterfill import joint_optimum
    Fj, _, _ = joint_optimum(c, a, n, g, ex, iters=500, tol=1e-14)
    gi, ei = np.flatnonzero(g), np.flatnonzero(ex)
    xg, xm, xe = cp.Variable(len(gi), nonneg=True), cp.Variable(len(c), nonneg=True), cp.Variable(len(ei), nonneg=True)
    Pg = np.zeros((len(c), len(gi))); Pg[gi, np.arange(len(gi))] = 1
    Pe = np.zeros((len(c), len(ei))); Pe[ei, np.arange(len(ei))] = 1
    y = a + Pg @ xg + xm + Pe @ xe
    prob = cp.Problem(cp.Minimize(cp.sum(cp.multiply(1.0 / c, cp.square(y)))), [cp.sum(xg) == n, cp.sum(xm) == n, cp.sum(xe) == n])
    prob.solve(solver="CLARABEL", tol_gap_abs=1e-12, tol_gap_rel=1e-12, tol_feas=1e-12)
    return Fj, float(prob.value)


def _qp_task(args):
    from ..env import Env
    cfg, t = args
    env = Env(cfg)
    for s in range(t + 1):
        env.step(s)
    n = _msgs_n(env, cfg, t)
    Fj, Fq = qp_check(env.c.astype(float), env.bg.astype(float), float(n), env.guard, env.exit)
    return dict(seed=cfg["seed"], round=t, capacity=cfg["capacity"]["process"], adversary=cfg["adversary"]["kind"],
                F_waterfill=Fj, F_cvxpy=Fq, rel_diff=abs(Fj - Fq) / Fq)


def _replay_task(args):
    cfg, path, cw = args
    import pickle
    lg = None
    if path and os.path.exists(path):
        o = pickle.load(open(path, "rb"))
        lg = np.asarray(o.get("Fjoint")) if o.get("Fjoint") is not None else None
    r = replay(cfg, lg, cw)
    r.update(seed=cfg["seed"], capacity=cfg["capacity"]["process"], scheme=cfg["scheme"])
    return r


def env_key(cfg):
    return json.dumps({k: cfg.get(k) for k in ("seed", "capacity", "clients", "adversary", "network", "time")}, sort_keys=True, default=str)


def c1_run(jobs):
    from multiprocessing import get_context
    groups = r4.f_groups(jobs, ["F1", "F2", "F3"])
    res = r4.run(groups, jobs)
    # (ii) F*_joint > F*_conditional
    viol, tot = 0, 0
    for os_ in res.values():
        for o in os_:
            if "Fjoint_raw" not in o:
                continue
            fj, fs = o["Fjoint_raw"], o["Fstar_raw"]
            ok = np.isfinite(fj) & np.isfinite(fs)
            viol += int(np.sum(fj[ok] > fs[ok] * (1 + 1e-9)))
            tot += int(ok.sum())
    # (iii) replay every distinct environment sequence
    seen = {}
    for _, c in groups:
        if not c["metrics"].get("joint_opt"):
            continue
        seen.setdefault(env_key(c), c)
    tasks = []
    cold_done = False
    for c in seen.values():
        path = os.path.join(common.CACHE, common._key(c) + ".pkl")
        cw = None
        if not cold_done and c["time"]["rounds"] > W6 + R1H + 15:
            cw, cold_done = (W6 + R1H, W6 + R1H + 15), True
        tasks.append((c, path, cw))
    with get_context("fork").Pool(jobs) as pool:
        rp = pool.map(_replay_task, tasks)
    rdf = pd.DataFrame(rp)
    save("tab_c1_replay", rdf)
    # (i) 20 QP snapshots
    snaps = []
    pool_cfgs = list(seen.values())
    rng = np.random.default_rng(7)
    for i in range(20):
        c = pool_cfgs[int(rng.integers(len(pool_cfgs)))]
        snaps.append((c, int(rng.integers(0, min(c["time"]["rounds"], 1500)))))
    with get_context("fork").Pool(min(jobs, 10)) as pool:
        qp = pool.map(_qp_task, snaps)
    qdf = pd.DataFrame(qp)
    save("tab_c1_qp", qdf)
    passed = (qdf.rel_diff.max() <= 1e-6) and viol == 0 and rdf.rel_gt_tol.sum() == 0 and rdf.at_cap.sum() == 0 and \
             rdf.max_rel_diff_vs_logged.max() <= 1e-9 and (rdf.cold_max_rel.dropna().max() <= 1e-6)
    r4.set_state(c1_passed=bool(passed))
    lines = ["# C1: joint-optimum validation\n", f"Rule: {RULES['C1']}\n", f"**{'PASS' if passed else 'FAIL'}.**\n",
             f"- (i) 20 snapshots vs cvxpy/CLARABEL: max relative difference in F* = {qdf.rel_diff.max():.2e} (median {qdf.rel_diff.median():.2e}).",
             f"- (ii) F*_joint > F*_conditional: {viol} of {tot:,} rounds (all F1–F3 runs with the joint metric).",
             f"- (iii) {len(rdf)} distinct environment sequences replayed ({int(rdf.rounds.sum()):,} rounds): rel > tol in {int(rdf.rel_gt_tol.sum())}, "
             f"60-iteration cap in {int(rdf.at_cap.sum())}; max relative difference between replayed and logged F*_joint = "
             f"{rdf.max_rel_diff_vs_logged.max():.2e}.",
             f"- (iv) cold-started recomputation of one 15-round window: max relative difference {rdf.cold_max_rel.dropna().max():.2e}.\n",
             "## Snapshots\n", md_table(qdf.round(10))]
    report("C1_REPORT", lines)


# ---------------------------------------------------------------------------------------------- C1b
FIXD = os.path.join(r4.OUT, "checks", "fjoint_fixed")


def env_hash(cfg):
    import hashlib
    return hashlib.sha1(env_key(cfg).encode()).hexdigest()[:20]


def _replay_fixed(args):
    """Replay one environment sequence with the fixed solver; store F*_joint; compare with the logged series."""
    import pickle
    from ..env import Env
    from ..waterfill import joint_optimum
    cfg, path = args
    env = Env(cfg)
    T = cfg["time"]["rounds"]
    Fj = np.empty(T)
    x0 = None
    cap = 0
    for t in range(T):
        env.step(t)
        env.directory(t)
        info = {}
        Fj[t], x0, _ = joint_optimum(env.c, env.bg, float(_msgs_n(env, cfg, t)), env.guard, env.exit, x0=x0, info=info)
        cap += info["iters"] >= 1000
    os.makedirs(FIXD, exist_ok=True)
    np.save(os.path.join(FIXD, env_hash(cfg) + ".npy"), Fj)
    old = None
    if os.path.exists(path):
        o = pickle.load(open(path, "rb"))
        old = np.asarray(o.get("Fjoint"), float) if o.get("Fjoint") is not None else None
    d = np.abs(Fj - old) / Fj if old is not None and len(old) == T else np.full(T, np.nan)
    return dict(seed=cfg["seed"], capacity=cfg["capacity"]["process"], adversary=cfg["adversary"]["kind"], relays=cfg["network"].get("frac", "654"),
                rounds=T, rounds_changed=int(np.nansum(d > 0)), max_rel_change=float(np.nanmax(d)) if np.isfinite(d).any() else np.nan,
                at_new_cap=int(cap))


def _qp_task2(args):
    from ..env import Env
    cfg, t = args
    env = Env(cfg)
    for s_ in range(t + 1):
        env.step(s_)
    n = _msgs_n(env, cfg, t)
    Fj, Fq = qp_check(env.c.astype(float), env.bg.astype(float), float(n), env.guard, env.exit)
    return dict(seed=cfg["seed"], round=t, capacity=cfg["capacity"]["process"], adversary=cfg["adversary"]["kind"],
                relays=len(env.c), F_waterfill=Fj, F_cvxpy=Fq, rel_diff=abs(Fj - Fq) / Fq)


def c1b_run(jobs):
    """Fixed solver (cap 1000): recompute F*_joint for every environment sequence behind every F1–F10 run; 20 diverse QP snapshots."""
    from multiprocessing import get_context
    groups = r4.f_groups(jobs, ["F1", "F2", "F3", "F4", "F7", "F8", "F9", "F10"]) + c2_cfgs() + c3_cfgs() + c4_cfgs()
    seen = {}
    for _, c in groups:
        if c["metrics"].get("joint_opt"):
            seen.setdefault(env_key(c), c)
    tasks = [(c, os.path.join(common.CACHE, common._key(c) + ".pkl")) for c in seen.values()]
    tasks.sort(key=lambda x: -x[0]["time"]["rounds"] * (5 if x[0]["network"].get("frac") else 1))
    with get_context("fork").Pool(jobs) as pool:
        rp = pool.map(_replay_fixed, tasks, chunksize=1)
    rdf = pd.DataFrame(rp)
    save("tab_c1b_recompute", rdf)
    # diverse snapshots: after switches / drops, attackers, both scaled networks
    pool_cfgs = list(seen.values())
    rng = np.random.default_rng(11)
    picks = []
    kinds = {}
    for c in pool_cfgs:
        kinds.setdefault((c["capacity"]["process"], c["adversary"]["kind"], str(c["network"].get("frac"))), []).append(c)
    keys = sorted(kinds, key=str)
    for i in range(20):
        k = keys[i % len(keys)]
        c = kinds[k][int(rng.integers(len(kinds[k])))]
        T = c["time"]["rounds"]
        lo = {"switch": T // 3, "step": int(c["capacity"].get("step_round", STEP)) + 1}.get(c["capacity"]["process"], 0)
        picks.append((c, int(rng.integers(lo, T))))
    with get_context("fork").Pool(min(jobs, 10)) as pool:
        qp = pool.map(_qp_task2, picks)
    qdf = pd.DataFrame(qp)
    save("tab_c1b_qp", qdf)
    ok = (qdf.rel_diff.max() <= 1e-6) and int(rdf.at_new_cap.sum()) == 0
    r4.set_state(c1b_passed=bool(ok))
    lines = ["# C1b: solver fixed (iteration cap 60 → 1000) and every joint number recomputed\n",
             f"**{'PASS' if ok else 'FAIL'}.**\n",
             f"- {len(rdf)} distinct environment sequences ({int(rdf.rounds.sum()):,} rounds) behind every F1–F10 and C2–C4 run with the joint "
             f"metric replayed with the fixed solver; rounds whose F*_joint changed: {int(rdf.rounds_changed.sum())}; largest relative change "
             f"{np.nanmax(rdf.max_rel_change):.2e}; rounds at the new cap: {int(rdf.at_new_cap.sum())}.",
             "- The reports now take F*_joint from these recomputed series (excess_joint = F / F*_joint − 1, with F from each run's log).",
             f"- 20 diverse snapshots (after switches and drops, attacker configurations, 654 / 1,500 / 3,000 relays) against cvxpy/CLARABEL: "
             f"max relative difference {qdf.rel_diff.max():.2e}; {qdf.F_cvxpy.nunique()} distinct optima.\n",
             md_table(qdf.round(10))]
    report("C1b_REPORT", lines)


# ---------------------------------------------------------------------------------------------- C2
def c2_cfgs():
    out = []
    for b in list(r4.OWN_BASE) + list(r4.CONS_BASE):
        own = b in r4.OWN_BASE
        extra = ([r4.OWN_BASE[b][1]] if own else []) + ([X.OWN] if own else [])
        for sd in SEEDS:
            out.append((("C2", b, "switch"), F.build(SC, E.base(R2H, latency=True), SWITCHA, F.S067,
                                                    {"metrics": {"lat_hist_from": FIRST, "joint_opt": True}}, *extra, seed=sd, scheme=b)))
    for b in ("flashflow", "peerflow"):
        for sd in SEEDS:
            out.append((("C2", b, "long12"), F.build(SC, E.base(R12H, latency=False), SWITCHA, F.S067, {"metrics": {"joint_opt": True}},
                                                    X.OWN, seed=sd, scheme=b)))
    return out


def c2_run(jobs):
    old = r4.run(r4.f_groups(jobs, ["F2", "F3"]), jobs)
    new = r4.run(c2_cfgs(), jobs)
    rows = []
    for k in ["ours"] + list(r4.OWN_BASE) + list(r4.CONS_BASE):
        if k == "ours":
            os_ = old.get(("F2", "ours", "switch"), []); off = W6
            o_old = os_
        else:
            os_ = new.get(("C2", k, "switch"), []); off = 0
            o_old = old.get(("F2b", k, "switch"), [])
        w_new = slice(off + FIRST, off + R2H)
        w_old = slice((W6 if k == "ours" else 0) + R1H // 2, None)
        rows.append({"scheme": RR.NAMES[k], "guards": RR.GUARDS[k],
                     "old window: joint / old (%)": f"{cell(ms([100 * np.nanmean(o['excess_joint'][w_old]) for o in o_old]))} / {cell(ms([100 * np.nanmean(o['excess'][w_old]) for o in o_old]))}",
                     "aligned: joint (%)": cell(ms([100 * np.nanmean(o["excess_joint"][w_new]) for o in os_])),
                     "aligned: old metric (%)": cell(ms([100 * np.nanmean(o["excess"][w_new]) for o in os_])),
                     "_j": [100 * np.nanmean(o["excess_joint"][w_new]) for o in os_]})
    df = pd.DataFrame(rows)
    save("tab_c2_switch_aligned", df.drop(columns=["_j"]))
    lrows = []
    for k in ("ours", "flashflow", "peerflow"):
        if k == "ours":
            os_, off, o_old = old.get(("F3", "ours", "long12"), []), W6, old.get(("F3", "ours", "long12"), [])
        else:
            os_, off, o_old = new.get(("C2", k, "long12"), []), 0, old.get(("F3b", k, "long12"), [])
        for met, fld in (("joint", "excess_joint"), ("old metric", "excess")):
            r = {"scheme": RR.NAMES[k], "metric": met,
                 "aligned, first switch to end (%)": cell(ms([100 * np.nanmean(o[fld][off + FIRST:off + R12H]) for o in os_]))}
            for h in (0, 3, 6, 9):
                r[f"{h}–{h + 3} h aligned (%)"] = cell(ms([100 * np.nanmean(o[fld][off + h * R1H:off + (h + 3) * R1H]) for o in os_]))
                if k != "ours":
                    r[f"{h}–{h + 3} h old (%)"] = cell(ms([100 * np.nanmean(o[fld][h * R1H:(h + 3) * R1H]) for o in o_old]))
            lrows.append(r)
    ldf = pd.DataFrame(lrows).fillna("")
    save("tab_c2_long_aligned", ldf)
    report("C2_REPORT", ["# C2: switching alignment\n", f"Rule: {RULES['C2']}\n",
                         "Before: Ours switched at offset 97 after its warm-up, while the baselines' first switch came at round 457, so their "
                         "'from 30 min' window included 46 unswitched minutes. Ours' runs already follow the aligned schedule (only the "
                         "window changes); every baseline is rerun with the switches at 97 + 360 j.\n",
                         "## Hourly switching (2 h, 10 seeds)\n", md_table(df.drop(columns=["_j"])), "\n## 12-h runs (10 seeds)\n", md_table(ldf)])


# ---------------------------------------------------------------------------------------------- C3, C4
FFP = (1.0, 4.0, 24.0)


def c3_cfgs():
    out = []
    for per in FFP:
        ff = {"flashflow": {"stagger": True, "period_h": per, "publish_h": 1.0}}
        for sd in SEEDS:
            out.append((("C3", per, "σ=0.67"), F.build(SC, E.base(R4H, latency=True), F.S067, {"metrics": {"lat_hist_from": 3 * R1H, "joint_opt": True}},
                                                      ff, X.OWN, seed=sd, scheme="flashflow")))
            out.append((("C3", per, "drop"), F.build(SC, E.base(R2H, latency=True), F.STEPC, F.S067, {"metrics": {"lat_hist_from": STEP + 180, "joint_opt": True}},
                                                    ff, X.OWN, seed=sd, scheme="flashflow")))
            out.append((("C3", per, "switch"), F.build(SC, E.base(R2H, latency=True), SWITCHA, F.S067, {"metrics": {"lat_hist_from": FIRST, "joint_opt": True}},
                                                      ff, X.OWN, seed=sd, scheme="flashflow")))
    return out


def recovery(ex, step, pre_win=180, k=6, tol=1.5):
    pre = float(np.nanmean(ex[step - pre_win:step]))
    s = F.smooth(np.asarray(ex[step:], float), k)
    ok = s <= tol * pre
    for i in range(len(ok)):
        if ok[i:].all():
            return i * k * 10 / 60
    return np.nan


def rec_cell(os_, step, fld):
    rr = [recovery(np.asarray(o[fld], float), step) for o in os_]
    v = [x for x in rr if not np.isnan(x)]
    return f"{cell(ms(v)) if v else '–'} [{len(v)}/{len(rr)}]"


def c3_run(jobs):
    res = r4.run(c3_cfgs(), jobs)
    rows = []
    for per in FFP:
        s67 = r4.bsumm(res.get(("C3", per, "σ=0.67"), []), "σ=0.67")
        d = res.get(("C3", per, "drop"), [])
        sw = res.get(("C3", per, "switch"), [])
        rows.append({"FlashFlow re-measurement": f"every {per:g} h, staggered (published hourly)",
                     "static σ=0.67 joint / old (%)": f"{cell(s67.get('excess_j'))} / {cell(s67.get('excess'))}",
                     "RTT > 25 s static (%)": cell(s67.get("overloaded h3-4")),
                     "drop 30–60 min joint / old (%)": f"{cell(ms([100 * np.nanmean(o['excess_joint'][STEP + 180:STEP + 360]) for o in d]))} / "
                                                       f"{cell(ms([100 * np.nanmean(o['excess'][STEP + 180:STEP + 360]) for o in d]))}",
                     "recovery joint (min) [seeds]": rec_cell(d, STEP, "excess_joint"), "recovery old (min) [seeds]": rec_cell(d, STEP, "excess"),
                     "switching aligned joint / old (%)": f"{cell(ms([100 * np.nanmean(o['excess_joint'][FIRST:]) for o in sw]))} / "
                                                          f"{cell(ms([100 * np.nanmean(o['excess'][FIRST:]) for o in sw]))}"})
    df = pd.DataFrame(rows)
    save("tab_c3_flashflow", df)
    report("C3_REPORT", ["# C3: FlashFlow sensitivity (own guards, 10 seeds)\n",
                         "Each relay is re-measured once per period at its own offset (true capacity × LN(0.056)); the latest measurements "
                         "are published every hour and guards re-drawn then. The F1/F2 FlashFlow arm re-measured every relay at once every 24 h.\n",
                         md_table(df)])


def c3b_cfgs():
    out = []
    for per in FFP:
        ff = {"flashflow": {"stagger": True, "period_h": per, "publish_h": 1.0}}
        out += [(("C3b", per), F.build(SC, E.base(R4H, latency=False), F.STEPC, F.S067, {"metrics": {"joint_opt": True}}, ff, X.OWN,
                                       seed=sd, scheme="flashflow")) for sd in SEEDS]
    return out


def c3b_run(jobs):
    """C3 addendum: the 2-h drop runs end at the first hourly publication after the drop, so FlashFlow's recovery could not be
    observed; the same drop over 4 h."""
    res = r4.run(c3b_cfgs(), jobs)
    rows = []
    for per in FFP:
        d = res.get(("C3b", per), [])
        rows.append({"FlashFlow re-measurement": f"every {per:g} h, staggered (published hourly)",
                     "30–60 min after drop, joint / old (%)": f"{cell(ms([100 * np.nanmean(o['excess_joint'][STEP + 180:STEP + 360]) for o in d]))} / "
                                                             f"{cell(ms([100 * np.nanmean(o['excess'][STEP + 180:STEP + 360]) for o in d]))}",
                     "2–3 h after drop, joint / old (%)": f"{cell(ms([100 * np.nanmean(o['excess_joint'][STEP + 720:STEP + 1080]) for o in d]))} / "
                                                         f"{cell(ms([100 * np.nanmean(o['excess'][STEP + 720:STEP + 1080]) for o in d]))}",
                     "recovery joint (min) [seeds]": rec_cell(d, STEP, "excess_joint"), "recovery old (min) [seeds]": rec_cell(d, STEP, "excess")})
    df = pd.DataFrame(rows)
    save("tab_c3b_flashflow_drop_4h", df)
    with open(os.path.join(OUT, "C3_REPORT.md"), "a") as f:
        f.write("\n## Addendum C3b: the drop over 4 h (10 seeds)\n\nThe 2-h drop runs end at the first hourly publication after the drop, so "
                "recovery could not be observed there.\n\n" + md_table(df))
    print(md_table(df))


def c4_cfgs():
    ov = final_ov()
    a0 = {k: v for k, v in ov.items() if k not in ("cover_r", "ref_clip")}
    a1 = dict(a0, cover_r=ov["cover_r"])
    return [(("C4", nm, "drop"), r4.ours(o, "drop", sd)) for nm, o in (("A0: round-3 D6 + guard emulation", a0), ("A1: + coverage r = 15", a1))
            for sd in SEEDS]


def c4_run(jobs):
    f2 = r4.run(r4.f_groups(jobs, ["F2"]), jobs)
    c3 = r4.run(c3_cfgs(), jobs)
    att = r4.run(c4_cfgs(), jobs)
    rows = []
    for k in ["ours"] + list(r4.OWN_BASE) + list(r4.CONS_BASE):
        os_ = f2.get(("F2", "ours", "drop") if k == "ours" else ("F2b", k, "drop"), [])
        st = W6 + STEP if k == "ours" else STEP
        rows.append({"scheme": RR.NAMES[k], "recovery, joint (min) [seeds]": rec_cell(os_, st, "excess_joint"),
                     "recovery, old metric (min) [seeds]": rec_cell(os_, st, "excess")})
    for per in FFP:
        d = c3.get(("C3", per, "drop"), [])
        rows.append({"scheme": f"FlashFlow, staggered every {per:g} h", "recovery, joint (min) [seeds]": rec_cell(d, STEP, "excess_joint"),
                     "recovery, old metric (min) [seeds]": rec_cell(d, STEP, "excess")})
    df = pd.DataFrame(rows)
    save("tab_c4_recovery", df)
    arows = []
    for nm in ("A0: round-3 D6 + guard emulation", "A1: + coverage r = 15"):
        os_ = att.get(("C4", nm, "drop"), [])
        arows.append({"version": nm, "recovery old (min) [seeds]": rec_cell(os_, W6 + STEP, "excess"),
                      "recovery joint (min) [seeds]": rec_cell(os_, W6 + STEP, "excess_joint"),
                      "30–60 min old (%)": cell(ms([100 * np.nanmean(o["excess"][W6 + STEP + 180:W6 + STEP + 360]) for o in os_]))})
    os_ = f2.get(("F2", "ours", "drop"), [])
    arows.append({"version": "A2: + validity rule = final", "recovery old (min) [seeds]": rec_cell(os_, W6 + STEP, "excess"),
                  "recovery joint (min) [seeds]": rec_cell(os_, W6 + STEP, "excess_joint"),
                  "30–60 min old (%)": cell(ms([100 * np.nanmean(o["excess"][W6 + STEP + 180:W6 + STEP + 360]) for o in os_]))})
    adf = pd.DataFrame(arows)
    save("tab_c4_attribution", adf)
    f9 = pd.read_csv(os.path.join(r4.OUT, "tab_f9_ablation.csv"))
    report("C4_REPORT", ["# C4: recovery on both metrics (30-min pre-drop window, 10 seeds)\n", f"Rule: {RULES['C4']}\n", md_table(df),
                         "\n## Why recovery is slower than round 3's (23 min): stepwise from the round-3 version (report seeds)\n", md_table(adf),
                         "\n## F9 ablation (5 seeds), recovery column\n", md_table(f9[["arm", "recovery (min) [seeds]"]])])


# ---------------------------------------------------------------------------------------------- C5
def c5_log_cfgs():
    ov = final_ov()
    logs = dict(r4.REG, readers_log=True, load_log_from=W6)
    return [(("C5", "log"), r4.ours(ov, "σ=0.67", sd, logs=logs)) for sd in SEEDS]


def c5_run(jobs):
    from ..waterfill import optimum
    res = r4.run(c5_log_cfgs(), jobs)
    os_ = res.get(("C5", "log"), [])
    per_h, w0 = R1H // 15, W6 // 15
    rows, under, bounds = [], [], []
    rng = np.random.default_rng(1)
    eta, thp = 1.0, 0.25
    for o in os_:
        cs = RR.cap_share(o)
        L = o["load_log"]
        xm, xe, _, _ = optimum(L["c"], L["gl"] + L["bg"], float(L["ml"].sum()), float(L["el"].sum()), r3.xe_mask(o))
        wl = o["_wlog"]
        for pos in ("mid", "exit"):
            su = np.arange(len(cs)) if pos == "mid" else np.flatnonzero(r3.xe_mask(o))
            opt = (xm if pos == "mid" else xe)[su]
            opt = opt / max(opt.sum(), 1e-300)
            seq = [w[f"rg_{pos}"] for w in wl if f"rg_{pos}" in w][w0:]
            rd = o["_rd"][pos][w0:] if o.get("_rd") else []
            keep = cs[su] >= 1e-4
            for i in range(0, len(seq) - per_h + 1, per_h):
                P = np.array([s[0] for s in seq[i:i + per_h]], float)
                Ls = np.array([s[1] for s in seq[i:i + per_h]], float)
                tot = Ls.sum(0)
                u_all = int(np.argmin(tot))
                u = int(np.flatnonzero(keep)[np.argmin(tot[keep])])
                reg = float((np.sum(P * Ls) - tot[u]) / per_h)
                nread = np.array([r_[0] for r_ in rd[i:i + per_h]], float) if rd else None
                qd = np.array([r_[1] for r_ in rd[i:i + per_h]], float) if rd else None
                ratio_all = float(P[:, u_all].mean() / max(opt[u_all], 1e-300))
                under.append(ratio_all < 0.5)
                row = {"seed": o["cfg"]["seed"], "position": pos, "interval": i // per_h, "regret (log units, ≥0.01 % cap)": reg,
                       "best relay (all): capacity share (%)": 100 * cs[su][u_all], "ref / optimal share (all)": ratio_all,
                       "best relay (≥0.01 %): capacity share (%)": 100 * cs[su][u], "ref / optimal share (≥0.01 %)": float(P[:, u].mean() / max(opt[u], 1e-300)),
                       "readers of best relay (mean per update)": float(nread[:, u_all].mean()) if nread is not None else np.nan,
                       "readers, median relay": float(np.median(nread.mean(0))) if nread is not None else np.nan}
                if qd is not None:
                    # delay regret for 1,000 sampled clients (seconds per circuit at this hop)
                    tot_d = qd.sum(0)
                    best_d = tot_d[keep].min()
                    acc = np.zeros(1000)
                    for t in range(per_h):
                        cdf = np.cumsum(P[t]); cdf /= cdf[-1]
                        acc += qd[t, np.searchsorted(cdf, rng.random(1000))]
                    row["delay regret, 1,000 clients (ms per circuit)"] = 1000 * float(np.mean((acc - best_d) / per_h))
                # lemma bound: KL + step + bias (implied losses from consecutive references; exact bias)
                Pn = np.array([s[0] for s in seq[i + 1:i + per_h + 1]], float) if i + per_h < len(seq) else None
                if Pn is not None:
                    ok = (P > 0) & (Pn > 0)
                    lt = np.where(ok, -np.log(np.where(ok, Pn, 1) / np.where(ok, P, 1)) / eta, 0.0)
                    lt -= (P * lt).sum(1, keepdims=True)
                    lv = Ls - (P * Ls).sum(1, keepdims=True)
                    kl = float(np.log(1.0 / max(P[0, u], 1e-300)) / (eta * per_h))
                    step = float(np.mean(eta / 2 * (P * lt ** 2).sum(1)))
                    bias = float(np.mean(np.abs((P * (lv - lt)).sum(1)) + np.abs(lv[:, u] - lt[:, u])))
                    a2 = pd.read_csv(os.path.join(r4.OUT, "tab_a2_implied_loss.csv"))
                    a2b = a2[(a2.run == "static σ=0.67") & (a2.position == pos)]["share-weighted"].iloc[0]
                    bounds.append({"seed": o["cfg"]["seed"], "position": pos, "measured regret": reg + float(np.mean(lv[:, u] * 0)),
                                   "KL term": kl, "constant-step term": step, "bias term (exact)": bias,
                                   "bias term (A2: 2 × share-weighted |Eℓ̃−ℓ|)": 2 * float(str(a2b).split("±")[0])})
                rows.append(row)
    df = pd.DataFrame(rows)
    save("tab_c5_best_relays", df)
    frac_under = float(np.mean(under)) if under else np.nan
    explain = frac_under >= 0.5
    bdf = pd.DataFrame(bounds)
    if len(bdf):
        bdf["bound (KL + step + exact bias)"] = bdf["KL term"] + bdf["constant-step term"] + bdf["bias term (exact)"]
        bdf["bound (KL + step + A2 bias)"] = bdf["KL term"] + bdf["constant-step term"] + bdf["bias term (A2: 2 × share-weighted |Eℓ̃−ℓ|)"]
    save("tab_c5_lemma", bdf)
    agg = df.groupby("position").agg(**{c: (c, "median") for c in df.columns if c not in ("seed", "position", "interval")}).reset_index()
    bagg = bdf.groupby("position").mean(numeric_only=True).reset_index().drop(columns=["seed"]) if len(bdf) else bdf
    r4.set_state(c5_frac_under=frac_under, c5_explain=bool(explain))
    lines = ["# C5: regret diagnosis (static σ = 0.67, 10 seeds, 1-h intervals of the measurement phase)\n",
             f"Rule (explain): {RULES['C5_explain']}\n",
             f"**Best relay in hindsight held below half its optimal share in {100 * frac_under:.0f} % of intervals → "
             f"{'underused relays explain the regret; the fix is tested on tuning seeds (C5fix)' if explain else 'underused relays do NOT explain the regret; no fix tested'}.**\n",
             "## Best relay in hindsight (medians over seeds and intervals)\n", md_table(agg.round(4)),
             "\n## Measured regret vs the regret-of-the-reference lemma (per update, log units; means over seeds and intervals)\n",
             "Bound = ln(1/π_start(u*))/(ηT) + (η/2)·mean Σπ ℓ̃² + bias, with ℓ̃ the implied loss from consecutive references (exact Hedge "
             "identity) and the bias either measured exactly (|<π, ℓ − ℓ̃>| + |ℓ(u*) − ℓ̃(u*)|) or from A2.\n", md_table(bagg.round(4))]
    report("C5_REPORT", lines)


def c5fix_run(jobs):
    st = r4.state()
    if not st.get("c5_explain"):
        print("C5fix skipped: underused relays do not explain the regret")
        r4.set_state(c5_adopt=False)
        return
    ov = final_ov()
    arms = [("final", ov), ("final + share floor", dict(ov, share_floor=True))]
    groups = []
    for nm, o in arms:
        groups += [(("C5f", nm, c), r4.ours(o, c, sd, logs=r4.REG)) for c in ("σ=0.67", "drop", "long12") for sd in TUNE]
    res = r4.run(groups, jobs)
    M, rows = {}, []
    per_h, w0 = R1H // 15, W6 // 15
    for nm, _ in arms:
        s67 = osumm(res.get(("C5f", nm, "σ=0.67"), []), "σ=0.67")
        sd_ = osumm(res.get(("C5f", nm, "drop"), []), "drop")
        lo = res.get(("C5f", nm, "long12"), [])
        regs = []
        for o in res.get(("C5f", nm, "σ=0.67"), []):
            seq = RR.regret_seq(o, "mid")[w0:]
            cs = RR.cap_share(o)
            regs += RR.regrets(seq, per_h, cs >= 1e-4)
        drift = [100 * (np.nanmean(o["excess"][W6 + 9 * R1H:W6 + 12 * R1H]) - np.nanmean(o["excess"][W6 + 3 * R1H:W6 + 6 * R1H])) for o in lo]
        M[nm] = dict(reg=float(np.mean(regs)), drift=float(np.mean(drift)), s=s67["excess"][0], d=sd_["excess"][0])
        rows.append({"arm": nm, "interval regret (static, middle, 1 h)": f"{np.mean(regs):.3f}", "12-h drift (pp, h9–12 minus h3–6)": cell(ms(drift)),
                     "static σ=0.67 old / joint (%)": f"{cell(s67['excess'])} / {cell(s67['excess_j'])}",
                     "drop old / joint (%)": f"{cell(sd_['excess'])} / {cell(sd_['excess_j'])}"})
    a, b = M["final"], M["final + share floor"]
    adopt = b["reg"] < a["reg"] and b["drift"] < a["drift"] and b["s"] - a["s"] <= 0.2 and b["d"] - a["d"] <= 0.2
    r4.set_state(c5_adopt=bool(adopt))
    df = pd.DataFrame(rows)
    save("tab_c5_fix", df)
    report("C5_FIX_REPORT", ["# C5 fix: share floor (tuning seeds)\n", f"Rule: {RULES['C5_fix']}\n", f"**{'ADOPT' if adopt else 'REJECT'}.**\n", md_table(df)])


# ---------------------------------------------------------------------------------------------- C6
def c6_run(jobs):
    ov = final_ov()
    arms = [("final", ov), ("final + eligibility", dict(ov, cp_eligible=True))]
    groups = []
    for nm, o in arms:
        groups += [(("C6", nm, "σ=0.67"), r4.ours(o, "σ=0.67", sd, logs={"load_log_from": W6})) for sd in TUNE]
        groups += [(("C6", nm, "drop"), r4.ours(o, "drop", sd)) for sd in TUNE]
        groups += [(("C6", nm, "cap"), r4.ours(o, ("cap", {"byz_strategy": "extreme"}), sd)) for sd in TUNE]
    res = r4.run(groups, jobs)
    k = int(ov.get("mom_k", 1))
    rows, M = [], {}
    for nm, o_ in arms:
        s67 = osumm(res.get(("C6", nm, "σ=0.67"), []), "σ=0.67")
        sd_ = osumm(res.get(("C6", nm, "drop"), []), "drop")
        cp = ms([F.share(o, slice(W6 + R1H, None)) for o in res.get(("C6", nm, "cap"), [])])
        rat, small = [], []
        for o in res.get(("C6", nm, "σ=0.67"), []):
            L = o["load_log"]
            refm = L["ref_mid"] / L["ref_mid"].sum()
            gw = (L["gw"] if L["gw"] is not None else L["wg"])
            gw = gw / gw.sum()
            N = float(L["gl"].sum())
            s_typ = float(np.sum(refm ** 2))
            q_t = min(1.0, max(1000 * s_typ, 0.002)) + (1 - min(1.0, max(1000 * s_typ, 0.002))) * 15 / 100.0
            w = gw.copy()
            if o_.get("cp_eligible"):
                ok = N * gw * 15 * s_typ >= k * q_t
                if ok.any():
                    w = np.where(ok, gw, 0.0)
            members = np.flatnonzero(w > 0)
            pw = w[members] / w[members].sum()
            q = np.minimum(1.0, np.maximum(1000.0 * refm, 0.002))
            meds = np.array([np.median(k * q / np.maximum(L["gl"][v] * 15 * refm, 1e-9)) for v in members])
            oo = np.argsort(w[members])
            sm = meds[oo][np.cumsum(pw[oo]) <= 0.1]
            o2 = np.argsort(meds)
            rat.append(float(meds[o2][np.searchsorted(np.cumsum(pw[o2]), 0.5)]))
            small.append(float(np.median(sm)) if len(sm) else float(meds[oo][0]))
        M[nm] = dict(s=s67["excess"][0], d=sd_["excess"][0], c=cp[0], small=float(np.median(small)))
        rows.append({"arm": nm, "static σ=0.67 old / joint (%)": f"{cell(s67['excess'])} / {cell(s67['excess_j'])}",
                     "drop old / joint (%)": f"{cell(sd_['excess'])} / {cell(sd_['excess_j'])}", "extreme capture β=0.2 (%)": cell(cp),
                     "A3 probe:client ratio, median member": f"{np.median(rat):.3f}", "smallest seat-decile members": f"{np.median(small):.3f}"})
    a, b = M["final"], M["final + eligibility"]
    adopt = b["small"] < 1 and b["s"] - a["s"] <= 0.2 and b["d"] - a["d"] <= 0.2 and b["c"] - a["c"] <= 0.5
    r4.set_state(c6_adopt=bool(adopt))
    df = pd.DataFrame(rows)
    save("tab_c6_eligibility", df)
    report("C6_REPORT", ["# C6: committee eligibility (tuning seeds)\n", f"Rule: {RULES['C6']}\n", f"**{'ADOPT' if adopt else 'REJECT'}.**\n", md_table(df),
                         "\nThe simulator's client population is scaled (20,000 clients for 654 relays), so per-pair circuit counts are smaller "
                         "than on the real network; A4 gives the real-network byte ratio for the final version."])


# ---------------------------------------------------------------------------------------------- C7
def c7_run(jobs):
    res = r4.run([x for x in r4.f_groups(jobs, ["F1"]) if x[0][0] == "F1" and x[0][2] in ("σ=0", "σ=0.67")], jobs)
    plt = RR.plt_setup()
    fig, ax = plt.subplots(figsize=(3.15, 1.25), constrained_layout=True)
    rows, trows = [], []
    for c, col in (("σ=0", "#0047AB"), ("σ=0.67", "#D55E00")):
        os_ = res.get(("F1", "ours", c), [])
        for fld, ls in (("excess_joint", "-"), ("excess", ":")):
            A = np.array([np.asarray(o[fld][:W6 + R2H], float) for o in os_])
            m = pd.Series(100 * np.nanmean(A, 0)).rolling(30, min_periods=1).mean().values
            t = np.arange(len(m)) * 10 / 3600
            ax.plot(t[:W6], m[:W6], color=col, ls=ls, lw=1.0, label=f"{c[2:] if False else c}, {'joint' if fld == 'excess_joint' else 'old'}")
            fin = float(np.nanmean(m[W6:]))
            ok = np.abs(m[:W6] - fin) <= 1.0
            ti = next((i for i in range(W6) if ok[i:].all()), None)
            trows.append({"σ": c[2:], "metric": "joint" if fld == "excess_joint" else "old", "start (first 10 min, %)": f"{np.nanmean(m[:60]):.2f}",
                          "measurement-phase level (%)": f"{fin:.2f}", "time to within 1 pp (h)": f"{ti * 10 / 3600:.2f}" if ti is not None else "not reached"})
            rows += [{"sigma": c, "metric": fld, "hours": a, "excess_pct": b} for a, b in zip(t[:W6:18], m[:W6:18])]
    ax.set_yscale("log"); ax.set_xlabel("hours from cold start (consensus weights)"); ax.set_ylabel("excess (%)")
    ax.legend(frameon=False, loc="center left", bbox_to_anchor=(1.0, 0.5), handlelength=1.4)
    bad = RR.savefig(fig, "fig_coldstart", pd.DataFrame(rows))
    tdf = pd.DataFrame(trows)
    save("tab_c7_coldstart", tdf)
    report("C7_REPORT", ["# C7: cold start over the 6-h warm-up (10 seeds; guards re-drawn hourly from the averaged reference)\n",
                         f"Rule: {RULES['C7']}\n", md_table(tdf), f"\nFigure `results/figures/final2/fig_coldstart.pdf` (overlap check: {len(bad)} issues)."])


# ---------------------------------------------------------------------------------------------- reducer + main
_red = F._reduce


def reduce_c(path):
    import pickle
    r = _red(path)
    if "error" in r:
        return r
    with open(path, "rb") as f:
        o = pickle.load(f)
    wl = (o.get("scheme_stats") or {}).get("wlog") or []
    if wl and any("rd_mid" in w for w in wl):
        r["_rd"] = {pos: [w[f"rd_{pos}"] for w in wl if f"rd_{pos}" in w] for pos in ("mid", "exit")}
    if "Fjoint" in o:
        r["Fjoint_raw"] = np.asarray(o["Fjoint"], float)
        r["Fstar_raw"] = np.asarray(o["Fstar"], float)
    return r


F._reduce = reduce_c


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--item", required=True)
    ap.add_argument("--jobs", type=int, default=11)
    a = ap.parse_args()
    os.makedirs(OUT, exist_ok=True)
    if a.item == "rules":
        r4.set_state(check_rules=RULES)
        print(json.dumps(RULES, indent=1, ensure_ascii=False))
        return
    {"C1": c1_run, "C1b": c1b_run, "C3b": c3b_run, "C2": c2_run, "C3": c3_run, "C4": c4_run, "C5": c5_run, "C5fix": c5fix_run, "C6": c6_run, "C7": c7_run}[a.item](a.jobs)


if __name__ == "__main__":
    main()
