"""Round 7: queue-curve robustness (R1), delay metric (R2), oracle ladder (R3), tuning (R4), synchronised capacity cap (R5),
spare-capacity reading (R6, exploratory), final campaign on one queue curve (R7). Fresh cache results/cache_r7; outputs
results/data/r7/, results/figures/r7/. Reuses r6.py (round-5 helpers) and r7.py (round-6 campaign/figures).

python -m regretor.experiments.r8 --item rules
python -m regretor.experiments.r8 --item fit        # needs the Shadow cell-level file
python -m regretor.experiments.r8 --item R1 --jobs 11
"""
import argparse
import glob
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
from . import r7 as R7

common.CACHE = os.path.join(common.RESULTS, "cache_r7")
r4.OLD_CACHES = [os.path.join(common.RESULTS, d) for d in ("cache_r6", "cache_r5", "cache_final2", "cache_r3", "cache_fix",
                                                           "cache_overnight", "cache_final")]
OUT = os.path.join(common.DATA_DIR, "r7")
FIGD = os.path.join(common.FIG_DIR, "r7")
STATE = os.path.join(OUT, "choices.json")
P.OUT, P.FIGD = OUT, FIGD
R7.OUT, R7.FIGD, R7.STATE = OUT, FIGD, STATE
W6, R1H, R2H, R4H, R12H, STEP = r4.W6, r4.R1H, r4.R2H, r4.R4H, r4.R12H, r4.STEP
TUNE, SEEDS = r4.TUNE, r4.SEEDS
S10, S5, S3 = SEEDS, SEEDS[:5], SEEDS[:3]
ms, cell, md_table, osumm = r4.ms, r4.cell, r4.md_table, r4.osumm
ROOT = os.path.normpath(os.path.join(os.path.dirname(common.__file__), "..", ".."))
CURVES_F = os.path.join(OUT, "w_curves.json")
CURVE_NAMES = ["isotonic", "central", "low", "high"]
CURVE_LABEL = {"isotonic": "isotonic (Shadow, round 6)", "central": "smooth central", "low": "smooth low-slope (5 %)",
               "high": "smooth high-slope (95 %)"}
DLY = {"metrics": {"delay_opt": True}}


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


# ---------------------------------------------------------------------------------------------- curves
def curves():
    if not os.path.exists(CURVES_F):
        raise SystemExit("run --item fit first (needs the Shadow cell-level data)")
    return json.load(open(CURVES_F))


def Qc(name):
    cv = curves()[name]
    return {"queue": {"model": "shadow", "w_rho": cv["w_rho"], "w_s": cv["w_s"]}, **DLY}


# ---------------------------------------------------------------------------------------------- versions
def r6_final():
    """Round-6 final version: leg-only path minimum, no cap."""
    return dict(P.chosen_ov(), pm_leg_only=True)


ETAS, KS, LOSSES = [0.3, 0.5, 1.0], [8, 16], ["logutil", "logdelay"]


def r4_arm(eta, k, loss):
    o = dict(r6_final(), eta=float(eta), mom_k=int(k))
    if loss == "logdelay":
        o["logdelay"] = True
    return o


def r4_name(eta, k, loss):
    return f"η={eta:g}, k={k}, {loss}"


def r4_ov():
    st = state()
    if "r4_choice" not in st:
        raise SystemExit("run R4 first")
    return dict(st["r4_spec"])


T_PERIOD = 0.15                                # s per relay per test when testing every period (real-network share ≤ 0.2 %)
CAPS_R5 = [("cap θ=0.7, daily", {"cap_theta": 0.7, "cap_period_rounds": 8640, "cap_err": 0.056, "cap_avg_n": 1}),
           ("cap θ=1.0, daily", {"cap_theta": 1.0, "cap_period_rounds": 8640, "cap_err": 0.056, "cap_avg_n": 1}),
           ("cap θ=0.7, every period", {"cap_theta": 0.7, "cap_period_rounds": 15, "cap_err": round(0.056 * np.sqrt(30.0 / T_PERIOD), 4), "cap_avg_n": 24}),
           ("cap θ=1.0, every period", {"cap_theta": 1.0, "cap_period_rounds": 15, "cap_err": round(0.056 * np.sqrt(30.0 / T_PERIOD), 4), "cap_avg_n": 24})]


def cap_ov(base, o):
    return dict(base, cap_mode="speedtest", cap_sync=True, **o)


def final_ov():
    st = state()
    if "r5_adopt" not in st:
        raise SystemExit("run R5 first")
    ov = r4_ov()
    if st["r5_adopt"]:
        ov = cap_ov(ov, dict(CAPS_R5)[st["r5_adopt"]])
    return ov


def ours(ov, cond, sd, curve="central", logs=None):
    return r4.ours(ov, cond, sd, scale=r4.SC, extra=(Qc(curve),), logs=logs)


def base(k, cond, sd, curve="central", fixed_guards=False, rounds=None):
    old = P.Q
    P.Q = Qc(curve)
    try:
        return P.bcfg(k, cond, sd, latency=True, fixed_guards=fixed_guards, rounds=rounds)
    finally:
        P.Q = old


favp, PASSIVE, MIRAGE = R7.favp, R7.PASSIVE, R7.MIRAGE
COMBO = favp(0.95, mirage_n=20)

# ---------------------------------------------------------------------------------------------- rules
RULES = {
    "fit": "R1 curves from the Shadow cell-level data (relay × 150-s window cells, utilisation and oracle queueing delay): a smooth, "
           "strictly increasing curve = monotone penalised least squares on a 0.02 grid of ρ ∈ [0, 1] (first differences ≥ 1e-6 s, "
           "second-difference penalty chosen by 5-fold CV over cells), cells with ρ > 1 assigned to ρ = 1. The parametric form "
           "a + b·ρ/(1−ρ)^γ is fitted for reference. 90 % band: 1,000 bootstrap resamples of cells (by relay); slope statistic "
           "w(0.9) − w(0.1); the low- / high-slope curves are the bootstrap fits at the 5th / 95th percentile of that statistic. "
           "Isotonic = shadow/results/w_fit.json (round 6).",
    "R1": "Report only (tuning seeds, round-6 final version): static σ = 0.67 and drop under the four curves; joint, delay and old excess, "
          "tails, recovery. All later items use the smooth central curve; the isotonic and band results are reported alongside the headline (R7).",
    "R2": "Delay excess = D/D* − 1 with D = Σ_u y_u·w(ρ_u) on the simulator's curve (w extended linearly above ρ = 1 with its last "
          "slope; backlog waits are not in D, they show in the RTT tails) and D* = Σ y*·w(y*/c) at the joint optimum (equal-ρ KKT; validated against a cvxpy epigraph LP on 10 snapshots; pass if |D*_wf/D*_lp − 1| ≤ 1e-3). Both metrics are "
          "reported for every scheme in F1/F2, quadratic joint excess first, plus mean and p90 circuit RTT.",
    "R3": "Report only (tuning seeds, central curve, static σ = 0.67): oracle ladder (a) exact ρ, (b) exact queueing delay through w⁻¹, "
          "(c) the real reading k = 8, (d) k = 32; share of the gap to FlashFlow (24 h) explained by each step.",
    "R4": "Tuning seeds, central curve: η ∈ {0.3, 0.5, 1} × k ∈ {8, 16} × loss ∈ {logutil, logdelay (L = ln((q̂+q0)/(q̄+q0)), q0 = w(0))}. "
          "Choose the lowest static σ = 0.67 joint excess among arms that recover (old metric) in all seeds and whose aligned switching joint "
          "excess ≤ the current version (η = 1, k = 8, logutil) + 1 pp. If none: keep the current version.",
    "R5": "Synchronised speed test (cap_sync: every relay tested in the same random slot of each test period; no MirageFlow inflation; no "
          "lever beyond true capacity) on R4's version, tuning seeds. Variants θcap ∈ {0.7, 1.0} × tests (i) daily (30-s test, error LN(0.056), "
          "cap from the latest test) and (ii) every 2.5-min period (0.15-s test per relay so real-network test traffic ≤ 0.2 %, error "
          "LN(0.056·√(30/0.15)) = LN(0.79), cap from exp(mean log) of the last 24 tests = 1 h). Adopt the variant with the lowest static "
          "joint excess among those with: favour probes a = 0.99 (false alarm 0.1) middle and exit shares each ≤ 2.5× the passive share in "
          "that position; the combined attack (MirageFlow n = 20 + favour probes a = 0.95) likewise ≤ 2.5×; MirageFlow n = 20 middle and exit "
          "shares each ≤ 2× passive; aligned switching joint ≤ no cap + 1.5 pp; recovery (old metric) in all seeds. If none: no cap.",
    "R6": "EXPLORATORY, not adopted regardless of outcome (tuning seeds): spare-capacity reading (reading = 'spare') vs R4's version: static, "
          "aligned switching, drop, favour probes a = 0.99, MirageFlow n = 20.",
    "R7": "Final campaign of R4's version (+ R5's cap if adopted), central curve for every item, report seeds 3000–3009 (F7/F8 5 seeds, "
          "F9 3 seeds). Sensitivity: F1 σ = 0.67, aligned switching and drop for Ours and FlashFlow (24 h) under the isotonic, low- and "
          "high-slope curves on report seeds 3000–3004 (cut from 10 to 5 to meet the time budget).",
}


# ---------------------------------------------------------------------------------------------- fit (R1 curves)
def find_cells():
    pats = ["shadow/results/s1/*cell*.csv", "shadow/results/s1/*cells*.csv", "shadow/results/*cell*.csv", "shadow/results/s1/q2_cells*.csv"]
    for p in pats:
        f = sorted(glob.glob(os.path.join(ROOT, p)))
        if f:
            return f[0]
    return None


def _cols(df):
    lc = {c.lower(): c for c in df.columns}
    u = next((lc[k] for k in ("util", "utilisation", "utilization", "rho", "util_mean") if k in lc), None)
    q = next((lc[k] for k in ("oracle", "oracle_s", "oracle_mean_s", "q", "q_s", "qdelay", "qdelay_s", "oracle_mean") if k in lc), None)
    r = next((lc[k] for k in ("relay", "fp", "fingerprint", "relay_id", "u") if k in lc), None)
    return u, q, r


GRID = np.round(np.arange(0, 1.0001, 0.02), 4)


def mono_fit(x, y, lam, wts=None):
    """Monotone penalised least squares on GRID (linear interpolation basis), strictly increasing (Δ ≥ 1e-6 s)."""
    import cvxpy as cp
    x = np.clip(x, 0, 1)
    idx = np.minimum((x / 0.02).astype(int), len(GRID) - 2)
    fr = (x - GRID[idx]) / 0.02
    n, m = len(x), len(GRID)
    A = np.zeros((n, m))
    A[np.arange(n), idx] = 1 - fr
    A[np.arange(n), idx + 1] += fr
    w = cp.Variable(m)
    wt = np.ones(n) if wts is None else wts
    obj = cp.sum(cp.multiply(wt, cp.square(A @ w - y))) / wt.sum() + lam * cp.sum_squares(cp.diff(w, 2))
    cp.Problem(cp.Minimize(obj), [cp.diff(w) >= 1e-6, w >= 0]).solve(solver="CLARABEL")
    return np.asarray(w.value, float)


def fit(jobs):
    f = find_cells()
    if f is None:
        raise SystemExit("Shadow cell-level data not found under shadow/results/ (looked for *cell*.csv)")
    df = pd.read_csv(f)
    u, q, r = _cols(df)
    if u is None or q is None:
        raise SystemExit(f"cannot identify utilisation / delay columns in {f}: {list(df.columns)}")
    df = df[[c for c in (u, q, r) if c]].dropna()
    x, y = df[u].values.astype(float), df[q].values.astype(float)
    if np.nanmedian(y) > 1.0:          # milliseconds → seconds
        y = y / 1000.0
    grp = df[r].values if r else np.arange(len(df))
    # λ by 5-fold CV over relays
    rng = np.random.default_rng(7)
    ug = np.unique(grp)
    fold = dict(zip(ug, rng.integers(0, 5, len(ug))))
    fi = np.array([fold[g] for g in grp])
    cvs = {}
    for lam in (1e-6, 1e-5, 1e-4, 1e-3, 1e-2):
        err = 0.0
        for k in range(5):
            tr, te = fi != k, fi == k
            wv = mono_fit(x[tr], y[tr], lam)
            err += float(np.sum((np.interp(np.clip(x[te], 0, 1), GRID, wv) - y[te]) ** 2))
        cvs[lam] = err
    lam = min(cvs, key=cvs.get)
    central = mono_fit(x, y, lam)
    B = []
    gi = {g: np.flatnonzero(grp == g) for g in ug}
    for b in range(1000):
        pick = rng.choice(ug, len(ug), replace=True)
        ii = np.concatenate([gi[g] for g in pick])
        B.append(mono_fit(x[ii], y[ii], lam))
    B = np.array(B)
    i1, i9 = int(np.argmin(np.abs(GRID - 0.1))), int(np.argmin(np.abs(GRID - 0.9)))
    sl = B[:, i9] - B[:, i1]
    lo_i = int(np.argsort(sl)[int(0.05 * (len(sl) - 1))])
    hi_i = int(np.argsort(sl)[int(0.95 * (len(sl) - 1))])
    # parametric reference fit a + b ρ/(1−ρ)^γ on ρ < 0.98
    from scipy.optimize import curve_fit
    msk = x < 0.98
    try:
        par, _ = curve_fit(lambda z, a, b, g: a + b * z / (1 - z) ** g, x[msk], y[msk], p0=[0.005, 0.005, 1.0], maxfev=20000)
        par = [float(v) for v in par]
    except Exception as e:                       # noqa: BLE001
        par = str(e)
    iso = json.load(open(os.path.join(ROOT, "shadow", "results", "w_fit.json")))
    cv = {"isotonic": {"w_rho": iso.get("w_rho", iso.get("util")), "w_s": iso.get("w_s", iso.get("q_s"))},
          "central": {"w_rho": GRID.tolist(), "w_s": central.tolist()},
          "low": {"w_rho": GRID.tolist(), "w_s": B[lo_i].tolist()},
          "high": {"w_rho": GRID.tolist(), "w_s": B[hi_i].tolist()},
          "meta": {"source": os.path.relpath(f, ROOT), "n_cells": int(len(x)), "n_relays": int(len(ug)), "lambda": lam,
                   "cv_sse": {str(k): v for k, v in cvs.items()}, "slope_stat_w0.9_minus_w0.1_s": {
                       "central": float(central[i9] - central[i1]), "p5": float(sl[lo_i]), "p95": float(sl[hi_i])},
                   "parametric_a_b_gamma": par}}
    json.dump(cv, open(CURVES_F, "w"), indent=1)
    rows = [{"ρ": g, **{CURVE_LABEL[n]: f"{1000 * np.interp(g, cv[n]['w_rho'], cv[n]['w_s']):.2f}" for n in CURVE_NAMES}}
            for g in (0.0, 0.1, 0.2, 0.3, 0.4, 0.5, 0.6, 0.7, 0.8, 0.9, 1.0)]
    df_ = pd.DataFrame(rows)
    save("tab_r1_curves", df_)
    report("R1_CURVES", ["# R1 curves: w(ρ) in ms (Shadow cell-level data)\n", f"Rule: {RULES['fit']}\n", f"Source: `{cv['meta']['source']}`, "
                         f"{cv['meta']['n_cells']} cells, {cv['meta']['n_relays']} relays; λ = {lam:g} (CV); parametric a, b, γ = {par}.\n",
                         md_table(df_)])
    set_state(fit="done", fit_meta=cv["meta"])


# ---------------------------------------------------------------------------------------------- D0
def d0(jobs):
    import pickle
    picks, seen = [], set()
    for f in sorted(glob.glob(os.path.join(common.RESULTS, "cache_r6", "*.pkl"))):
        if len(picks) >= 6:
            break
        try:
            o = pickle.load(open(f, "rb"))
        except Exception:                        # noqa: BLE001
            continue
        c = o.get("cfg")
        if not c or "error" in o or c["time"]["rounds"] > W6 + R2H:
            continue
        kind = (c["scheme"], c["adversary"]["kind"], bool((c.get("ours") or {}).get("cap_mode")))
        if kind in seen:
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
        rows.append({"cache": "cache_r6", "scheme": kind[0], "adversary": kind[1], "cap": kind[2], "identical": same})
    df = pd.DataFrame(rows)
    prev = pd.read_csv(os.path.join(common.DATA_DIR, "r6", "tab_d0_nonregression.csv"))
    sv, r3.save = r3.save, (lambda name, d: None)
    try:
        ok = r3.d0_check(jobs)
    finally:
        r3.save = sv
    allok = bool(ok and df.identical.all())
    save("tab_d0_nonregression", pd.concat([prev, df], ignore_index=True))
    print(df.to_string(index=False))
    set_state(d0=f"{'ALL IDENTICAL' if allok else 'MISMATCH'} ({len(df)} round-6 configs + the round-3 set)")
    print("D0:", "ALL IDENTICAL" if allok else "MISMATCH")


# ---------------------------------------------------------------------------------------------- summaries
def dwin(cond):
    return r4.owin(cond)


def dsum(os_, sl):
    """Delay excess and mean circuit RTT over a window."""
    out = {}
    if os_ and "excess_delay" in os_[0]:
        out["excess_d"] = ms([100 * float(np.nanmean(o["excess_delay"][sl])) for o in os_])
    if os_ and "lat_mean" in os_[0]:
        out["rtt_mean"] = ms([float(np.nanmean(o["lat_mean"][sl])) for o in os_])
    return out


def osum(os_, cond):
    r = dict(P.osum(os_, cond))
    w = slice(W6 + C.FIRST, W6 + R2H) if cond == "switch" else dwin(cond)
    r.update(dsum(os_, w))
    return r


def bsum(os_, cond):
    r = dict(P.bsum(os_, cond, lat=os_))
    r.update(dsum(os_, P.bwin(cond)))
    return r


def row(nm, s, cond=None):
    r = {"version": nm, "excess, joint (%)": cell(s.get("excess_j")), "excess, delay (%)": cell(s.get("excess_d")),
         "excess, old (%)": cell(s.get("excess")), "mean RTT (s)": cell(s.get("rtt_mean"), 3), "p90 RTT (s)": cell(s.get("p90 h3-4"), 3),
         "RTT > 25 s (%)": cell(s.get("overloaded h3-4"))}
    if cond == "drop":
        r["recovery joint / old (min) [seeds]"] = f"{s.get('rec_j', '')} / {s.get('rec_o', '')}"
    return r


# ---------------------------------------------------------------------------------------------- R1
def r1(jobs):
    ov = r6_final()
    g = [(("R1", cv, c), ours(ov, c, sd, curve=cv)) for cv in CURVE_NAMES for c in ("σ=0.67", "drop") for sd in TUNE]
    g += [(("R1ff", cv), base("flashflow", "σ=0.67", sd, curve=cv)) for cv in CURVE_NAMES for sd in TUNE]
    res = run(g, jobs)
    rows = []
    for cv in CURVE_NAMES:
        for c in ("σ=0.67", "drop"):
            r = row(CURVE_LABEL[cv], osum(res.get(("R1", cv, c), []), c), c)
            r = {"condition": "static σ=0.67" if c != "drop" else "drop (30–60 min)", **r}
            rows.append(r)
        f = bsum(res.get(("R1ff", cv), []), "σ=0.67")
        rows.append({"condition": "static σ=0.67", **row(CURVE_LABEL[cv] + " — FlashFlow 24 h", f)})
    df = pd.DataFrame(rows).fillna("")
    save("tab_r1_curve_robustness", df)
    report("R1_REPORT", ["# R1: queue-curve robustness (round-6 final version; tuning seeds 1000–1002)\n", f"Rule: {RULES['R1']}\n", md_table(df)])


# ---------------------------------------------------------------------------------------------- R2 validation
def hull_lines(wr, ws, hi=1.3, step=0.0005):
    """Supporting lines (a, b) of the lower convex envelope of φ(ρ) = ρ·w(ρ), ρ ∈ [0, hi]: φ̂(ρ) = max_j a_j + b_j ρ."""
    wr, ws = np.asarray(wr, float), np.asarray(ws, float)
    r_ = np.arange(0, hi + step / 2, step)
    w_ = np.interp(np.minimum(r_, 1.0), wr, ws) + np.maximum(r_ - 1.0, 0.0) * (ws[-1] - ws[-2]) / (wr[-1] - wr[-2])
    ph = r_ * w_
    H = []
    for i in range(len(r_)):                    # monotone chain, lower hull
        while len(H) >= 2:
            (x1, y1), (x2, y2) = (r_[H[-2]], ph[H[-2]]), (r_[H[-1]], ph[H[-1]])
            if (x2 - x1) * (ph[i] - y1) - (y2 - y1) * (r_[i] - x1) <= 0:
                H.pop()
            else:
                break
        H.append(i)
    out = []
    for i, j in zip(H[:-1], H[1:]):
        b = (ph[j] - ph[i]) / (r_[j] - r_[i])
        out.append((ph[i] - b * r_[i], b))
    return out


def r2(jobs):
    """D* (joint water-fill) vs a cvxpy epigraph LP on 10 snapshots of a drop run (central curve; also isotonic)."""
    import cvxpy as cp
    from ..sim import Sim
    from ..waterfill import joint_optimum
    cfg = ours(r6_final(), "drop", TUNE[0])
    cfg = json.loads(json.dumps(cfg, default=str))
    snaps = []
    rounds = sorted(set(np.linspace(10, W6 + STEP + 300, 10).astype(int)))
    sim = Sim(cfg)
    want = set(rounds)

    def hook(d):
        if d["t"] in want:
            snaps.append((d["t"], d["c"].copy(), sim.env.bg.copy(), float(d["N"]), sim.env.guard.copy(), sim.env.exit.copy()))
    sim.state_hook = hook
    sim.T = max(rounds) + 1
    try:
        sim.run()
    except Exception:                            # noqa: BLE001
        pass
    rows = []
    for cvn in ("central", "isotonic"):
        wr, ws = np.asarray(curves()[cvn]["w_rho"]), np.asarray(curves()[cvn]["w_s"])
        wf = lambda r_: np.interp(np.minimum(r_, 1.0), wr, ws)
        for (t, c, bg, N, gm, em) in snaps:
            _, (xg, xm, xe), _ = joint_optimum(c, bg, N, gm, em)
            ys = bg + xg + xm + xe
            Dwf = float(np.sum(ys * wf(ys / c)))
            n = len(c)
            vg, vm, ve = cp.Variable(n, nonneg=True), cp.Variable(n, nonneg=True), cp.Variable(n, nonneg=True)
            tt = cp.Variable(n)
            y = bg + vg + vm + ve
            cons = [cp.sum(vg) == N, cp.sum(vm) == N, cp.sum(ve) == N, vg[~gm] == 0, ve[~em] == 0]
            lines = hull_lines(wr, ws)
            for a_, b_ in lines:
                cons.append(tt >= c * a_ + b_ * y)
            pr = cp.Problem(cp.Minimize(cp.sum(tt)), cons)
            pr.solve(solver="HIGHS")
            Dlp = float(pr.value)
            rows.append({"curve": cvn, "round": t, "D* water-fill (s·circuits)": f"{Dwf:.6g}", "D* LP (convex-envelope bound)": f"{Dlp:.6g}",
                         "relative difference": f"{Dwf / Dlp - 1:+.2e}"})
    df = pd.DataFrame(rows)
    save("tab_r2_dstar_validation", df)
    cen = [float(r_["relative difference"]) for r_ in rows if r_["curve"] == "central"]
    ok = bool(len(cen) == 10 and max(abs(x) for x in cen) <= 1e-3)
    set_state(r2_valid=ok, r2_maxrel_central=max(abs(x) for x in cen) if cen else None)
    report("R2_REPORT", ["# R2: delay optimum D* validation (10 snapshots of a drop run, tuning seed 1000)\n", f"Rule: {RULES['R2']}\n",
                         "The LP minimises Σ t_u with t_u ≥ c_u·φ̂(y_u/c_u), φ̂ the lower convex envelope of φ(ρ) = ρ·w(ρ) on [0, 1.3] (w extended "
                         "linearly above 1), so D*_LP is a lower bound on the true optimum for any curve; equality means the water-fill is globally "
                         "optimal. A non-convex φ (e.g. the isotonic curve's plateaus) can leave a gap.\n",
                         md_table(df), f"\n**Central curve: max |relative difference| = {max(abs(x) for x in cen):.2e} → {'PASS' if ok else 'FAIL'}.**\n"])


# ---------------------------------------------------------------------------------------------- R3 oracle ladder
def r3_ladder(jobs):
    ov = r6_final()
    arms = [("(a) exact ρ", dict(ov, oracle_reading="rho")), ("(b) exact queueing delay → w⁻¹", dict(ov, oracle_reading="qdelay")),
            ("(c) real reading, k = 8", ov), ("(d) real reading, k = 32", dict(ov, mom_k=32))]
    g = [(("R3", nm), ours(o, "σ=0.67", sd)) for nm, o in arms for sd in TUNE]
    g += [(("R3ff",), base("flashflow", "σ=0.67", sd)) for sd in TUNE]
    res = run(g, jobs)
    ff = bsum(res.get(("R3ff",), []), "σ=0.67")
    ffj = ff["excess_j"][0]
    c8 = osum(res.get(("R3", "(c) real reading, k = 8"), []), "σ=0.67")["excess_j"][0]
    gap = c8 - ffj
    rows, prev = [], ffj
    for nm, _ in arms:
        s = osum(res.get(("R3", nm), []), "σ=0.67")
        rows.append({"arm": nm, **{k: v for k, v in row(nm, s).items() if k != "version"},
                     "gap to FlashFlow (pp)": f"{s['excess_j'][0] - ffj:+.2f}",
                     "share of the k = 8 gap (%)": f"{100 * (s['excess_j'][0] - ffj) / gap:.0f}" if gap > 0 else "–"})
    rows.append({"arm": "FlashFlow (24 h)", **{k: v for k, v in row("", ff).items() if k != "version"}})
    df = pd.DataFrame(rows).fillna("")
    save("tab_r3_oracle_ladder", df)
    a = osum(res.get(("R3", "(a) exact ρ"), []), "σ=0.67")["excess_j"][0]
    b = osum(res.get(("R3", "(b) exact queueing delay → w⁻¹"), []), "σ=0.67")["excess_j"][0]
    d = osum(res.get(("R3", "(d) real reading, k = 32"), []), "σ=0.67")["excess_j"][0]
    expl = [("learner with exact ρ vs FlashFlow (algorithmic floor)", a - ffj), ("w⁻¹ of the exact delay vs exact ρ (curve inversion)", b - a),
            ("real reading k = 8 vs exact delay (measurement noise and bias)", c8 - b), ("k = 32 vs k = 8 (noise that more samples remove)", d - c8)]
    report("R3_REPORT", ["# R3: where the static gap comes from (central curve, static σ = 0.67, tuning seeds)\n", f"Rule: {RULES['R3']}\n",
                         md_table(df), "\nDecomposition of the k = 8 gap to FlashFlow "
                         f"({gap:+.2f} pp):\n", "\n".join(f"- {k}: {v:+.2f} pp ({100 * v / gap:.0f} %)" if gap > 0 else f"- {k}: {v:+.2f} pp"
                                                         for k, v in expl)])


# ---------------------------------------------------------------------------------------------- R4 tuning
def r4_tune(jobs):
    arms = [(r4_name(e, k, l), r4_arm(e, k, l)) for e in ETAS for k in KS for l in LOSSES]
    g = [(("R4", nm, c), ours(o, c, sd)) for nm, o in arms for c in ("σ=0.67", "switch", "drop") for sd in TUNE]
    res = run(g, jobs)
    rows, M = [], {}
    for nm, o in arms:
        s = osum(res.get(("R4", nm, "σ=0.67"), []), "σ=0.67")
        sw = osum(res.get(("R4", nm, "switch"), []), "switch")
        d = res.get(("R4", nm, "drop"), [])
        rec = [C.recovery(np.asarray(x["excess"], float), W6 + STEP) for x in d]
        k = int(o["mom_k"])
        M[nm] = dict(j=s["excess_j"][0], sw=sw["excess_j"][0], rec=len(rec) > 0 and all(np.isfinite(rec)))
        rows.append({"arm": nm, "static joint (%)": cell(s.get("excess_j")), "static delay (%)": cell(s.get("excess_d")),
                     "static old (%)": cell(s.get("excess")), "RTT > 25 s (%)": cell(s.get("overloaded h3-4")),
                     "switching joint (%)": cell(sw.get("excess_j")),
                     "drop 30–60 old (%)": cell(ms([100 * np.nanmean(x["excess"][W6 + STEP + 180:W6 + STEP + 360]) for x in d])),
                     "recovery old (min) [seeds]": C.rec_cell(d, W6 + STEP, "excess"),
                     "probe share of real traffic (%)": f"{r3.overhead(100, 1000, k)['network_share_pct']:.3f}"})
    df = pd.DataFrame(rows)
    save("tab_r4_tuning", df)
    cur = M[r4_name(1.0, 8, "logutil")]
    ok = [nm for nm in M if M[nm]["rec"] and M[nm]["sw"] <= cur["sw"] + 1.0]
    choice = min(ok, key=lambda n: M[n]["j"]) if ok else r4_name(1.0, 8, "logutil")
    spec = dict(arms)[choice]
    set_state(r4_choice=choice, r4_spec=spec, r4_eligible=ok)
    report("R4_REPORT", ["# R4: tuning within the design (central curve, tuning seeds)\n", f"Rule (pre-registered): {RULES['R4']}\n", md_table(df),
                         f"\nEligible (recover in all seeds, switching ≤ current {cur['sw']:.2f} + 1 pp): {ok}\n\n**Choice: {choice}** "
                         f"(static joint {M[choice]['j']:.2f} % vs current {cur['j']:.2f} %).\n"])


# ---------------------------------------------------------------------------------------------- R5 synchronised cap
R5_TESTS = ["σ=0.67", "switch", "drop", "favp0.99", "mirage", "combo", "extreme", "passive"]


def r5_cfg(ov, t, sd):
    if t in ("σ=0.67", "switch", "drop"):
        return ours(ov, t, sd)
    if t == "favp0.99":
        return ours(ov, ("adv", favp(0.99)), sd)
    if t == "mirage":
        return ours(ov, ("adv", MIRAGE), sd)
    if t == "combo":
        return ours(ov, ("adv", COMBO), sd)
    if t == "extreme":
        return ours(ov, ("cap", {"byz_strategy": "extreme"}), sd)
    if t == "passive":
        return ours(ov, ("adv", PASSIVE), sd)
    raise ValueError(t)


def r5_cap(jobs):
    b = r4_ov()
    arms = [("no cap (R4 version)", b)] + [(nm, cap_ov(b, o)) for nm, o in CAPS_R5]
    res = run([(("R5", nm, t), r5_cfg(o, t, sd)) for nm, o in arms for t in R5_TESTS for sd in TUNE], jobs)
    sl = slice(W6, None)
    rows, M = [], {}
    for nm, _ in arms:
        G = lambda t: res.get(("R5", nm, t), [])
        sh = lambda t, k: ms([100 * np.nanmean(o[k][sl]) for o in G(t)])
        pm, pe = sh("passive", "att_mid")[0], sh("passive", "att_exit")[0]
        s = osum(G("σ=0.67"), "σ=0.67")
        sw = osum(G("switch"), "switch")
        d = G("drop")
        rec = [C.recovery(np.asarray(o["excess"], float), W6 + STEP) for o in d]
        f99 = (sh("favp0.99", "att_mid"), sh("favp0.99", "att_exit"))
        cb = (sh("combo", "att_mid"), sh("combo", "att_exit"))
        mf = (sh("mirage", "att_mid"), sh("mirage", "att_exit"))
        M[nm] = dict(j=s["excess_j"][0], sw=sw["excess_j"][0], rec=len(rec) > 0 and all(np.isfinite(rec)),
                     f99=f99[0][0] <= 2.5 * pm and f99[1][0] <= 2.5 * pe, cb=cb[0][0] <= 2.5 * pm and cb[1][0] <= 2.5 * pe,
                     mf=mf[0][0] <= 2 * pm and mf[1][0] <= 2 * pe)
        cv = [x for o in G("σ=0.67") + d for x in o.get("_capchk", [])]
        rows.append({"arm": nm, "static joint (%)": cell(s.get("excess_j")), "static delay (%)": cell(s.get("excess_d")),
                     "switching joint (%)": cell(sw.get("excess_j")), "recovery old (min) [seeds]": C.rec_cell(d, W6 + STEP, "excess"),
                     "favour probes a=0.99 mid / exit (%)": f"{cell(f99[0])} / {cell(f99[1])}",
                     "MirageFlow n=20 mid / exit (%)": f"{cell(mf[0])} / {cell(mf[1])}",
                     "MirageFlow + favour probes a=0.95 mid / exit (%)": f"{cell(cb[0])} / {cell(cb[1])}",
                     "extreme capture β=0.2 share (%)": cell(ms([F.share(o, slice(W6 + R1H, None)) for o in G("extreme")])),
                     "passive mid / exit (%)": f"{pm:.2f} / {pe:.2f}",
                     "cap-bound violations": f"{int(np.sum(np.asarray(cv) > 1 + 1e-9))}/{len(cv)}" if cv else ""})
    df = pd.DataFrame(rows).fillna("")
    save("tab_r5_cap_sync", df)
    nc = M["no cap (R4 version)"]
    conds = {nm: [M[nm]["f99"], M[nm]["cb"], M[nm]["mf"], M[nm]["sw"] <= nc["sw"] + 1.5, M[nm]["rec"]] for nm, _ in CAPS_R5}
    ok = [nm for nm, c in conds.items() if all(c)]
    adopt = min(ok, key=lambda n: M[n]["j"]) if ok else None
    tr = test_traffic()
    save("tab_r5_test_traffic", tr)
    set_state(r5_adopt=adopt, r5_conditions={k: [bool(x) for x in v] for k, v in conds.items()})
    report("R5_REPORT", ["# R5: synchronised capacity test and cap (R4 version, tuning seeds)\n", f"Rule (pre-registered): {RULES['R5']}\n", md_table(df),
                         "\nConditions (favour probes ≤ 2.5×, combined ≤ 2.5×, MirageFlow ≤ 2×, switching ≤ no cap + 1.5 pp, recovery):\n",
                         "\n".join(f"- {k}: {['yes' if x else 'no' for x in v]}" for k, v in conds.items()),
                         f"\n\n**Decision: {('adopt ' + adopt) if adopt else 'none passes; no cap'}.**\n", "\n## Test traffic on the real network (analytic)\n",
                         md_table(tr)])


def test_traffic():
    d = pd.read_csv(os.path.join(ROOT, "regretor", "data", "network.csv"))
    cap = d.observed_bandwidth.values.astype(float)
    carried = 0.5 * cap.sum() * 86400.0
    rows = []
    for nm, T, per_day in (("daily, 30 s per relay", 30.0, 1), (f"every 2.5-min period, {T_PERIOD} s per relay", T_PERIOD, 576)):
        tb = cap.sum() * T * per_day
        rows.append({"schedule": nm, "test bytes per day (TB)": f"{tb / 1e12:.2f}", "share of relay-carried bytes (%)": f"{100 * tb / carried:.3f}",
                     "per-relay bytes per test, median (MB)": f"{np.median(cap) * T / 1e6:.2f}"})
    return pd.DataFrame(rows)


# ---------------------------------------------------------------------------------------------- R6 spare-capacity reading (exploratory)
def r6_spare(jobs):
    b = r4_ov()
    sp = {k: v for k, v in b.items() if k not in ("reading", "pm_E", "pm_cap", "pm_leg_only", "logdelay")}
    sp["reading"] = "spare"
    arms = [("R4 version (path minimum)", b), ("spare-capacity reading (EXPLORATORY)", sp)]
    tests = ["σ=0.67", "switch", "drop", "favp0.99", "mirage", "passive"]
    res = run([(("R6", nm, t), r5_cfg(o, t, sd)) for nm, o in arms for t in tests for sd in TUNE], jobs)
    sl = slice(W6, None)
    rows = []
    for nm, _ in arms:
        G = lambda t: res.get(("R6", nm, t), [])
        sh = lambda t, k: cell(ms([100 * np.nanmean(o[k][sl]) for o in G(t)]))
        s, sw, d = osum(G("σ=0.67"), "σ=0.67"), osum(G("switch"), "switch"), G("drop")
        rows.append({"arm": nm, "static joint (%)": cell(s.get("excess_j")), "static delay (%)": cell(s.get("excess_d")),
                     "switching joint (%)": cell(sw.get("excess_j")), "recovery old (min) [seeds]": C.rec_cell(d, W6 + STEP, "excess"),
                     "favour probes a=0.99 mid / exit (%)": f"{sh('favp0.99', 'att_mid')} / {sh('favp0.99', 'att_exit')}",
                     "MirageFlow n=20 mid / exit (%)": f"{sh('mirage', 'att_mid')} / {sh('mirage', 'att_exit')}",
                     "passive mid / exit (%)": f"{sh('passive', 'att_mid')} / {sh('passive', 'att_exit')}"})
    df = pd.DataFrame(rows)
    save("tab_r6_spare_exploratory", df)
    report("R6_REPORT", ["# R6: spare-capacity reading — EXPLORATORY (not adopted; tuning seeds)\n", f"Rule: {RULES['R6']}\n",
                         "Model: once per 2.5-min period, in a synchronised random round, the members' bursts measure s = max(c − y, 0) at every "
                         "relay (a relay that recognises the bursts (favour-probes attacker, catch rate a) gives s = c); ρ̂ = ŷ/(s + ŷ) with ŷ = N × "
                         "(guard + middle + exit public shares). Members know neither background traffic nor the actual load; the readers set is "
                         "the probe readers of the path-minimum design (same probe cost).\n", md_table(df)])


# ---------------------------------------------------------------------------------------------- R7 campaign
GAMES = R7.GAMES
SIGS = R7.SIGS
CAPS = R7.CAPS


def ablations(ov):
    out = R7.ablations({k: v for k, v in ov.items() if not k.startswith("cap_")})
    out = [(nm, dict(o, **{k: v for k, v in ov.items() if k.startswith("cap_")}) if nm != "− cap" else o) for nm, o in out]
    if ov.get("cap_mode"):
        out.append(("− cap", {k: v for k, v in ov.items() if not k.startswith("cap_")}))
    return out


def r7_groups():
    ov = final_ov()
    capd = bool(ov.get("cap_mode"))
    g = []
    for c in SIGS:
        logs = dict(P.REG, idle_log=True) if c in ("σ=0", "σ=0.67") else dict(R7.CHK, idle_log=True)
        g += [(("F1", "ours", c), ours(ov, c, sd, logs=logs)) for sd in S10]
        for k, _, _ in P.BASES:
            g += [(("F1b", k, c), base(k, c, sd)) for sd in S10]
    for c in ("switch", "drop"):
        g += [(("F2", "ours", c), ours(ov, c, sd, logs=P.REG)) for sd in S10]
        for k, _, _ in P.BASES:
            g += [(("F2b", k, c), base(k, c, sd, fixed_guards=True, rounds=R4H if c == "drop" else None)) for sd in S10]
    for nm, a in CAPS:
        g += [(("F4", nm), ours(ov, ("cap", a), sd, logs=dict(P.REG) if nm == "extreme β=0.2" else dict(R7.CHK))) for sd in S10]
    games = list(GAMES) + ([("MirageFlow + favour probes a=0.95", COMBO)] if capd else [])
    for nm, a in games:
        g += [(("F7", nm), ours(ov, ("adv", a), sd, logs=R7.CHK)) for sd in S5]
    g += [(("F8", "ours"), ours(ov, ("adv", MIRAGE), sd, logs=R7.CHK)) for sd in S5]
    g += [(("F8", "ours+fav"), ours(ov, ("adv", COMBO), sd, logs=R7.CHK)) for sd in S5]
    from . import eval as E
    from . import fix as X
    for b, extra in (("flashflow", [X.OWN]), ("sbws", [{"sbws": {"avg_days": 5.0}}, X.OWN])):
        g += [(("F8", b), F.build(r4.SC, E.base(R4H, latency=False), F.S067, {"adversary": MIRAGE}, *extra, seed=sd, scheme=b)) for sd in S5]
    for nm, a in ablations(ov):
        g += [(("F9", nm, c), ours(a, c, sd)) for c in ("σ=0.67", "drop") for sd in S3]
    for cv in ("isotonic", "low", "high"):
        for c in ("σ=0.67", "switch", "drop"):
            g += [(("SENS", cv, "ours", c), ours(ov, c, sd, curve=cv)) for sd in S5]
            g += [(("SENS", cv, "flashflow", c), base("flashflow", c, sd, curve=cv, fixed_guards=c != "σ=0.67",
                                                     rounds=R4H if c == "drop" else None)) for sd in S5]
    return g


def r7_run(jobs):
    g = r7_groups()
    for tag in ["F1", "F1b", "F2", "F2b", "F4", "F7", "F8", "F9", "SENS"]:
        sub = [x for x in g if x[0][0] == tag]
        print(f"--- {tag}: {len(sub)} configs", flush=True)
        run(sub, jobs)


MD = []


def add(title, df, note=""):
    MD.append(f"\n## {title}\n")
    if note:
        MD.append(note + "\n")
    MD.append(md_table(df))


NAMES = P.NAMES


def eff(S, conds):
    rows = []
    for k in P.ORDER:
        for c in conds:
            s = S.get((k, c))
            if not s:
                continue
            r = {"scheme": NAMES[k], "condition": c, **{kk: v for kk, v in row("", s, c).items() if kk != "version"}}
            if k != "ours" and ("ours", c) in S:
                d, p = r4.paired(S[("ours", c)].get("_seeds_j", {}), s.get("_seeds_j", {}))
                r["Ours − scheme, joint"] = f"{d:+.2f} pp, p = {p:.3f}"
            rows.append(r)
    return pd.DataFrame(rows).fillna("")


def r7_report(jobs):
    ov = final_ov()
    st = state()
    P.chosen_ov = final_ov
    R7.final_ov = final_ov
    capd = bool(ov.get("cap_mode"))
    res = run(r7_groups(), jobs)
    MD.clear()
    MD.append(f"# Round-7 campaign (every item on the smooth central w(ρ) fit)\n\nVersion: `{r4.SCO}` + `{ov}`\n\nR4 choice: "
              f"{st.get('r4_choice')}; R5 cap: {st.get('r5_adopt') or 'not adopted'}. Baselines rerun with the central curve (excess is curve-free, "
              "delay and latency are not). Joint (quadratic) excess first, then delay excess D/D* − 1, then the old metric.\n")
    S = {}
    for c in SIGS:
        S[("ours", c)] = osum(res.get(("F1", "ours", c), []), c)
        for k, _, _ in P.BASES:
            S[(k, c)] = bsum(res.get(("F1b", k, c), []), c)
    f1 = eff(S, SIGS)
    save("tab_f1_efficiency", f1)
    add("F1 Efficiency vs σ (10 seeds)", f1, "Ours: hours 6–8 after the 6-h guard warm-up; baselines: hours 3–4 of 4 h.")
    for c in ("switch", "drop"):
        S[("ours", c)] = osum(res.get(("F2", "ours", c), []), c)
        for k, _, _ in P.BASES:
            S[(k, c)] = bsum(res.get(("F2b", k, c), []), c)
    f2 = eff(S, ["switch", "drop"])
    save("tab_f2_dynamics", f2)
    add("F2 Aligned switching and capacity drop (10 seeds; guards fixed in the measurement phase for every scheme)", f2)
    # sensitivity
    rows = []
    for cv in ["central", "isotonic", "low", "high"]:
        for c in ("σ=0.67", "switch", "drop"):
            if cv == "central":
                so, sf = S[("ours", c)], S[("flashflow", c)]
            else:
                so, sf = osum(res.get(("SENS", cv, "ours", c), []), c), bsum(res.get(("SENS", cv, "flashflow", c), []), c)
            rows.append({"curve": CURVE_LABEL[cv], "seeds": 10 if cv == "central" else 5, "condition": c,
                         "Ours joint / delay (%)": f"{cell(so.get('excess_j'))} / {cell(so.get('excess_d'))}",
                         "FlashFlow joint / delay (%)": f"{cell(sf.get('excess_j'))} / {cell(sf.get('excess_d'))}",
                         "Ours / FlashFlow RTT > 25 s (%)": f"{cell(so.get('overloaded h3-4'))} / {cell(sf.get('overloaded h3-4'))}",
                         "Ours recovery old [seeds]": so.get("rec_o", "") if c == "drop" else ""})
    sens = pd.DataFrame(rows)
    save("tab_sensitivity_curves", sens)
    add("Sensitivity of the headline to the queue curve (Ours and FlashFlow 24 h)", sens)
    # F4, F5, F7, F8, F9 and bounds: reuse round-6 report code with this round's data
    R7.MD = MD
    rows = []
    for nm, _ in CAPS:
        os_ = res.get(("F4", nm), [])
        sl = slice(W6 + R1H, None)
        rows.append({"strategy": nm, "seeds": len(os_), "accomplices' share (%)": cell(ms([F.share(o, sl) for o in os_])),
                     "excess, joint (%)": cell(ms([100 * float(np.nanmean(o["excess_joint"][sl])) for o in os_])),
                     "excess, delay (%)": cell(ms([100 * float(np.nanmean(o["excess_delay"][sl])) for o in os_])) if os_ and "excess_delay" in os_[0] else "",
                     "accomplices' capacity (%)": f"{F.cap_of(os_):.2f}" if os_ else "–"})
    f4 = pd.DataFrame(rows)
    save("tab_f4_capture", f4)
    add("F4 Capture by dishonest choosers (10 seeds)", f4)
    rr = []
    for c in ("σ=0", "σ=0.67"):
        o_, f_ = S[("ours", c)], S[("flashflow", c)]
        r = {"σ": c[2:]}
        for q in ("p50", "p90"):
            d, p = r4.paired(o_.get(f"_{q} h3-4", {}), f_.get(f"_{q} h3-4", {}))
            r[f"{q} Ours / FlashFlow (s)"] = f"{cell(o_.get(f'{q} h3-4'), 3)} / {cell(f_.get(f'{q} h3-4'), 3)}"
            r[f"{q} diff"] = f"{1000 * d:+.1f} ms, p = {p:.3f}"
        r["mean RTT Ours / FlashFlow (s)"] = f"{cell(o_.get('rtt_mean'), 3)} / {cell(f_.get('rtt_mean'), 3)}"
        d, p = r4.paired(o_.get("_over h3-4", {}), f_.get("_over h3-4", {}))
        r["RTT > 25 s Ours / FlashFlow (%)"] = f"{cell(o_.get('overloaded h3-4'))} / {cell(f_.get('overloaded h3-4'))}"
        r["diff"] = f"{d:+.2f} pp, p = {p:.3f}"
        rr.append(r)
    f5 = pd.DataFrame(rr)
    save("tab_f5_rtt", f5)
    add("F5 RTT vs FlashFlow (24 h; paired, 10 seeds)", f5)
    games = list(GAMES) + ([("MirageFlow + favour probes a=0.95", COMBO)] if capd else [])
    rows = []
    for nm, _ in games:
        os_ = res.get(("F7", nm), [])
        sl = slice(2 * R1H, None) if nm.startswith("baseline inflation") else slice(W6, None)
        rows.append({"attack": nm, "middle share (%)": cell(ms([100 * np.nanmean(o["att_mid"][sl]) for o in os_])),
                     "exit share (%)": cell(ms([100 * np.nanmean(o["att_exit"][sl]) for o in os_])),
                     "excess, joint (%)": cell(ms([100 * float(np.nanmean(o["excess_joint"][sl])) for o in os_])),
                     "attacker capacity (%)": f"{F.cap_of(os_):.2f}" if os_ else "–"})
    f7 = pd.DataFrame(rows)
    save("tab_f7_gaming", f7)
    add("F7 Gaming (5 seeds; attacker holds 5 % of capacity; favour probes false-alarm 0.1)", f7)
    sl8 = lambda k: slice(W6 if k.startswith("ours") else 3 * R1H, None)
    f8 = pd.DataFrame([{"scheme": nm, "attacker share (%)": cell(ms([F.share(o, sl8(k)) for o in res.get(("F8", k), [])])),
                        "middle / exit (%)": f"{cell(ms([100 * np.nanmean(o['att_mid'][sl8(k)]) for o in res.get(('F8', k), [])]))} / "
                                             f"{cell(ms([100 * np.nanmean(o['att_exit'][sl8(k)]) for o in res.get(('F8', k), [])]))}"}
                       for k, nm in (("ours", "Ours"), ("ours+fav", "Ours, MirageFlow + favour probes a = 0.95"),
                                     ("flashflow", "FlashFlow (24 h), own guards"), ("sbws", "Tor (sbws, 5-day), own guards"))])
    save("tab_f8_mirageflow", f8)
    add("F8 MirageFlow, cluster n = 20 (5 seeds)", f8)
    rows = []
    for nm, _ in ablations(ov):
        a = osum(res.get(("F9", nm, "σ=0.67"), []), "σ=0.67")
        d = osum(res.get(("F9", nm, "drop"), []), "drop")
        rows.append({"arm": nm, "static joint / delay / old (%)": f"{cell(a.get('excess_j'))} / {cell(a.get('excess_d'))} / {cell(a.get('excess'))}",
                     "RTT > 25 s static (%)": cell(a.get("overloaded h3-4")), "drop joint / old (%)": f"{cell(d.get('excess_j'))} / {cell(d.get('excess'))}",
                     "recovery old (min) [seeds]": d.get("rec_o", "")})
    f9 = pd.DataFrame(rows)
    save("tab_f9_ablation", f9)
    add("F9 Ablation (3 seeds, σ = 0.67)", f9, "'− coverage' also disables the share floor.")
    tc = R7.theory_checks(res, ov)
    save("tab_t_bounds", tc)
    add("Theory: per-update movement bound (and cap bound if a cap is adopted)", tc)
    P.MD = MD
    P.A1(res)
    P.A4()
    P.C7(res)
    open(os.path.join(OUT, "CAMPAIGN_REPORT.md"), "w").write("\n".join(MD) + "\n")
    for nm in ("R1_CURVES", "R1_REPORT", "R2_REPORT", "R3_REPORT", "R4_REPORT", "R5_REPORT", "R6_REPORT"):
        p = os.path.join(OUT, nm + ".md")
        if os.path.exists(p):
            open(os.path.join(OUT, "CAMPAIGN_REPORT.md"), "a").write("\n\n" + open(p).read())
    R7.GAMES = games
    R7.GSHORT = R7.GSHORT[:len(GAMES)] + (["MF+prb"] if capd else [])
    R7.ablations = ablations
    figures(res, S, ov)
    tex()


def figures(res, S, ov):
    os.makedirs(FIGD, exist_ok=True)
    # round-6 figure set, then this round's queue curves
    R7.figures(res, S, ov)
    RR.FIGD = FIGD
    plt = RR.plt_setup()
    fig, ax = plt.subplots(figsize=(3.15, 1.25), constrained_layout=True)
    rows = []
    cv = curves()
    for n, col, ls in (("isotonic", "#999999", "-"), ("central", RR.COL["ours"], "-"), ("low", "#7fa3d6", "--"), ("high", "#7fa3d6", ":")):
        ax.plot(cv[n]["w_rho"], 1000 * np.asarray(cv[n]["w_s"]), color=col, ls=ls, lw=1.0, label=CURVE_LABEL[n].split(" (")[0])
        rows += [{"curve": n, "rho": a, "w_ms": 1000 * b} for a, b in zip(cv[n]["w_rho"], cv[n]["w_s"])]
    ax.set_xlabel("utilisation ρ"); ax.set_ylabel("w(ρ) (ms)")
    ax.legend(frameon=False, loc="upper left", handlelength=1.6, fontsize=5)
    iss = RR.savefig(fig, "fig_queue_model", pd.DataFrame(rows))
    oc = os.path.join(FIGD, "overlap_check.json")
    d = json.load(open(oc)) if os.path.exists(oc) else {}
    d["fig_queue_model"] = iss
    json.dump(d, open(oc, "w"), indent=1, ensure_ascii=False)
    print("overlap check:", {k: len(v) for k, v in d.items()})


def tex():
    from . import paper_tables as PT
    PT.LINES.clear(); PT.MACROS.clear()
    tabs = []
    spec = [("tab_f1_efficiency", "tab:r7-eff", "Efficiency vs consensus error (10 seeds; central queue curve).", "Eff"),
            ("tab_f2_dynamics", "tab:r7-dyn", "Aligned switching and capacity drop, guards fixed (10 seeds).", "Dyn"),
            ("tab_sensitivity_curves", "tab:r7-sens", "Headline under the four queue curves.", "Sens"),
            ("tab_f4_capture", "tab:r7-capture", "Capture by dishonest choosers (10 seeds).", "Cap"),
            ("tab_f5_rtt", "tab:r7-rtt", "RTT vs FlashFlow (10 seeds).", "Rtt"),
            ("tab_f7_gaming", "tab:r7-gaming", "Gaming (5 seeds).", "Game"),
            ("tab_f8_mirageflow", "tab:r7-mirage", "MirageFlow n = 20 (5 seeds).", "Mirage"),
            ("tab_f9_ablation", "tab:r7-ablation", "Ablation (3 seeds).", "Abl"),
            ("tab_t_bounds", "tab:r7-bounds", "Movement and cap bounds.", "Bound"),
            ("tab_a1_regret", "tab:r7-regret", "Interval regret vs the lemma bound.", "Reg"),
            ("tab_a4_costs", "tab:r7-costs", "Real-network costs.", "Cost"),
            ("tab_c7_coldstart", "tab:r7-cold", "Cold start.", "Cold"),
            ("tab_r1_curves", "tab:r7-curves", "Queue curves w(ρ) (ms).", "Curve"),
            ("tab_r1_curve_robustness", "tab:r7-r1", "Curve robustness (tuning seeds).", "Rone"),
            ("tab_r3_oracle_ladder", "tab:r7-r3", "Oracle ladder (tuning seeds).", "Rthree"),
            ("tab_r4_tuning", "tab:r7-r4", "Tuning (tuning seeds).", "Rfour"),
            ("tab_r5_cap_sync", "tab:r7-r5", "Synchronised capacity cap (tuning seeds).", "Rfive"),
            ("tab_r6_spare_exploratory", "tab:r7-r6", "Spare-capacity reading, exploratory (tuning seeds).", "Rsix")]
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
                    nm = "Rseven" + PT.mname(tag) + rk + PT.mname(c)[:30]
                    if nm in PT.MACROS:
                        continue
                    PT.macro(nm, m, f"r7/{name}.csv row {i} col '{c}'", h if not np.isnan(h) else None, d=3 if abs(m) < 1 else 2)
    path = os.path.join(OUT, "paper_tables.tex")
    with open(path, "w") as f:
        f.write("% Generated by python -m regretor.experiments.r8 --item R7report -- do not edit by hand. Round 7.\n"
                "% Needs \\usepackage{booktabs}.\n\n" + "\n".join(PT.LINES) + "\n\n" + "\n".join(tabs))
    print(f"wrote {path}: {len(PT.MACROS)} macros, {len(tabs)} tables")


# ---------------------------------------------------------------------------------------------- reduce, main
_red = F._reduce


def reduce_r8(path):
    import pickle
    r = _red(path)
    if "error" in r:
        return r
    with open(path, "rb") as f:
        o = pickle.load(f)
    if "excess_delay" in o:
        r["excess_delay"] = np.asarray(o["excess_delay"], np.float32)
    if "lat_mean" in o:
        r["lat_mean"] = np.asarray(o["lat_mean"], np.float32)
    return r


F._reduce = reduce_r8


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
    {"fit": fit, "D0": d0, "R1": r1, "R2": r2, "R3": r3_ladder, "R4": r4_tune, "R5": r5_cap, "R6": r6_spare, "R7run": r7_run,
     "R7report": r7_report}[a.item](a.jobs)


if __name__ == "__main__":
    main()
