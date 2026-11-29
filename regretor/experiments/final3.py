"""Final simulation round (final3): Phase 0 pilot, Phase A decisions (A1–A6), selection, Phase B campaign (F1–F10, S),
analysis from logs, figures, paper tables and paper_numbers.md. Fresh cache results/cache_final3; outputs
results/data/final3/, results/figures/final3/. Queue curves: Shadow's smooth monotone spline and its bootstrap band
(shadow/results/w_fit_smooth.json); the isotonic shadow/results/w_fit.json is a sensitivity case only.

python -m regretor.experiments.final3 --item rules
python -m regretor.experiments.final3 --item curves
python -m regretor.experiments.final3 --item pilot --jobs 11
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
from . import r5 as C
from . import r6 as P
from . import r7 as R7
from . import r8 as R8

common.CACHE = os.path.join(common.RESULTS, "cache_final3")
r4.OLD_CACHES = [os.path.join(common.RESULTS, d) for d in ("cache_r7", "cache_r6", "cache_r5", "cache_final2", "cache_r3", "cache_fix",
                                                           "cache_overnight", "cache_final")]
OUT = os.path.join(common.DATA_DIR, "final3")
FIGD = os.path.join(common.FIG_DIR, "final3")
STATE = os.path.join(OUT, "choices.json")
ROOT = R8.ROOT
R8.OUT, R8.FIGD, R8.STATE = OUT, FIGD, STATE
R8.CURVES_F = os.path.join(OUT, "w_curves.json")
P.OUT, P.FIGD = OUT, FIGD
R7.OUT, R7.FIGD, R7.STATE = OUT, FIGD, STATE
W6, R1H, R2H, R4H, R6H, R12H, STEP = r4.W6, r4.R1H, r4.R2H, r4.R4H, r4.R6H, r4.R12H, r4.STEP
TUNE, SEEDS = r4.TUNE, r4.SEEDS
S10, S5, S3 = SEEDS, SEEDS[:5], SEEDS[:3]
ms, cell, md_table = r4.ms, r4.cell, r4.md_table
SMOOTH_F = os.path.join(ROOT, "shadow", "results", "w_fit_smooth.json")
ISO_F = os.path.join(ROOT, "shadow", "results", "w_fit.json")
CURVE_NAMES = ["isotonic", "central", "low", "high"]
CURVE_LABEL = {"isotonic": "isotonic (sensitivity)", "central": "smooth central (Shadow spline)",
               "low": "band lower edge (low)", "high": "band upper edge (high)"}
R8.CURVE_LABEL = CURVE_LABEL
CIRC_MBPS = 1.1           # Shadow: one circuit carries ≈ 1.1 MB/s
AN_CIRC = 15              # A6: parallel circuits per spare-capacity test
AN_T = 30.0               # A6: test duration (s)
save, state, set_state = R8.save, R8.state, R8.set_state
_REPMAP = {"R1_REPORT": "A1_REPORT", "R2_REPORT": "A2_REPORT", "R3_REPORT": "A3_REPORT", "R4_REPORT": "A4_REPORT", "R5_REPORT": "A5_REPORT"}


def report(name, lines):
    name = _REPMAP.get(name, name)
    os.makedirs(OUT, exist_ok=True)
    open(os.path.join(OUT, name + ".md"), "w").write("\n".join(lines) + "\n")
    print("\n".join(lines), flush=True)


R8.report = report


def run(groups, jobs):
    if os.environ.get("F3_NORUN"):
        # report-only mode (deadline): use what is cached, never compute
        def have(c):
            k = common._key(c) + ".pkl"
            return os.path.exists(os.path.join(common.CACHE, k)) or any(os.path.exists(os.path.join(d, k)) for d in r4.OLD_CACHES)
        miss = [x for x in groups if not have(x[1])]
        if miss:
            open(os.path.join(OUT, "MISSING.txt"), "a").write(f"report-only: {len(miss)} configs missing: "
                                                              f"{sorted(set(str(x[0][:2]) for x in miss))}\n")
        groups = [x for x in groups if have(x[1])]
    return r4.run(groups, jobs)


# ---------------------------------------------------------------------------------------------- curves
def _strict(q):
    q = [float(x) for x in q]
    for i in range(1, len(q)):
        if q[i] <= q[i - 1]:
            q[i] = q[i - 1] + 1e-6
    return q


def build_curves(jobs=None):
    d = json.load(open(SMOOTH_F))
    m = d[d.get("primary", "monotone_spline")]
    rho = [float(x) for x in m["rho"]]
    out = {}
    for nm, key in (("central", "q_s"), ("low", "q_lo"), ("high", "q_hi")):
        q = [float(x) for x in m[key]]
        if rho[-1] < 1.0:
            sl = (q[-1] - q[-2]) / (rho[-1] - rho[-2])
            q = q + [q[-1] + sl * (1.0 - rho[-1])]
            rr = rho + [1.0]
        else:
            rr = list(rho)
        out[nm] = {"w_rho": rr, "w_s": _strict(q)}
    iso = json.load(open(ISO_F))
    out["isotonic"] = {"w_rho": iso.get("w_rho", iso.get("util")), "w_s": _strict(iso.get("w_s", iso.get("q_s")))}
    out["meta"] = {"source": os.path.relpath(SMOOTH_F, ROOT), "model": m.get("model"), "n_cells": d.get("n_cells"), "n_relays": d.get("n_relays"),
                   "extension": "linear from ρ = 0.98 to 1 with the 0.95–0.98 slope; strictly increasing (+1 µs where flat)",
                   "low/high": "Shadow's pointwise bootstrap band edges q_lo / q_hi"}
    os.makedirs(OUT, exist_ok=True)
    json.dump(out, open(R8.CURVES_F, "w"), indent=1)
    rows = [{"ρ": g, **{CURVE_LABEL[n]: f"{1000 * np.interp(g, out[n]['w_rho'], out[n]['w_s']):.2f}" for n in CURVE_NAMES}}
            for g in (0.0, 0.1, 0.2, 0.3, 0.4, 0.5, 0.6, 0.7, 0.8, 0.85, 0.9, 0.95, 1.0)]
    df = pd.DataFrame(rows)
    save("tab_curves", df)
    report("CURVES", ["# Queue curves w(ρ) used in this round (ms)\n", f"Source: `{out['meta']['source']}` ({out['meta']['model']}); "
                      f"{out['meta']['n_cells']} cells, {out['meta']['n_relays']} relays. {out['meta']['extension']}. Low/high = "
                      f"{out['meta']['low/high']}. Isotonic = `shadow/results/w_fit.json` (sensitivity only).\n", md_table(df),
                      f"\nHot-relay threshold for A6: w(0.85) on the central curve = {1000 * hot_q():.3f} ms.\n"])
    set_state(curves="done", curves_meta=out["meta"], hot_q=hot_q())


def curves():
    return R8.curves()


def hot_q():
    cv = curves()["central"]
    return float(np.interp(0.85, cv["w_rho"], cv["w_s"]))


def Qc(name):
    return R8.Qc(name)


# ---------------------------------------------------------------------------------------------- versions and configs
def r6_final():
    return R8.r6_final()


r4_arm, r4_name = R8.r4_arm, R8.r4_name
CAP07D = dict(R8.CAPS_R5)["cap θ=0.7, daily"]


def cap_ov(base, o=None):
    return R8.cap_ov(base, o or CAP07D)


def anch_ov(base):
    o = {k: v for k, v in base.items() if k not in ("logdelay",) and not k.startswith("cap_")}
    o.update(reading="anchored", an_hot_q=round(hot_q(), 7), loss="logutil")
    return o


PILOT_VERSIONS = lambda: [("round-6 final (delay-only)", r6_final()),
                          ("η=0.5, k=16, logutil", r4_arm(0.5, 16, "logutil")),
                          ("η=1, k=16, logdelay", r4_arm(1.0, 16, "logdelay")),
                          ("η=0.5, k=8, logdelay", r4_arm(0.5, 8, "logdelay")),
                          ("A5 cap θ=0.7 daily (on round-6 final)", cap_ov(r6_final())),
                          ("A6 anchored (on round-6 final)", anch_ov(r6_final()))]

favp, PASSIVE, MIRAGE = R7.favp, R7.PASSIVE, R7.MIRAGE
COMBO = favp(0.95, mirage_n=20)
FAVT = {"kind": "passive", "frac": 0.05, "favor_tests": True}


def ours(ov, cond, sd, curve="central", logs=None, scale=None, extra=()):
    return r4.ours(ov, cond, sd, scale=scale or r4.SC, extra=tuple(extra) + (Qc(curve),), logs=logs)


def base(k, cond, sd, curve="central", fixed_guards=False, rounds=None):
    old = P.Q
    P.Q = Qc(curve)
    try:
        return P.bcfg(k, cond, sd, latency=True, fixed_guards=fixed_guards, rounds=rounds)
    finally:
        P.Q = old


def base_std(k, cond, sd, curve="central"):
    """Baselines as in F1/F2: static (own guards), switching and drop (guards fixed in the measurement phase; drop 4 h)."""
    if cond.startswith("σ"):
        return base(k, cond, sd, curve)
    return base(k, cond, sd, curve, fixed_guards=True, rounds=R4H if cond == "drop" else None)


def base_long(k, sd, curve="central"):
    extra = [dict(e) for e in dict((kk, ex) for kk, _, ex in P.BASES)[k]]
    return F.build(r4.SC, E.base(R12H, latency=False), C.SWITCHA, F.S067, {"metrics": {"joint_opt": True}}, Qc(curve), *extra,
                   seed=sd, scheme=P.BSCHEME.get(k, k))


def tcfg(ov, t, sd, curve="central", logs=None):
    """Ours test conditions."""
    if t in ("σ=0", "σ=0.25", "σ=0.5", "σ=0.67", "switch", "drop", "long12"):
        return ours(ov, t, sd, curve, logs=logs)
    advs = {"favp0.99": favp(0.99), "favp0.95": favp(0.95), "mirage": MIRAGE, "mirage5": dict(MIRAGE, cluster_n=5), "combo": COMBO,
            "favtest": FAVT, "passive": PASSIVE}
    if t in advs:
        return ours(ov, ("adv", advs[t]), sd, curve, logs=logs)
    if t == "extreme":
        return ours(ov, ("cap", {"byz_strategy": "extreme"}), sd, curve, logs=logs)
    raise ValueError(t)


def osum(os_, cond):
    r = R8.osum(os_, cond)
    if cond == "drop" and os_:
        r["rec_c5"] = rec_c5_cell(os_, W6 + STEP)
        r["rec_o"] = rec_both(os_, W6 + STEP, "excess")
        r["rec_j"] = rec_both(os_, W6 + STEP, "excess_joint")
    return r


def bsum(os_, cond):
    r = R8.bsum(os_, cond)
    if cond == "drop" and os_:
        r["rec_c5"] = rec_c5_cell(os_, STEP)
        r["rec_o"] = rec_both(os_, STEP, "excess")
        r["rec_j"] = rec_both(os_, STEP, "excess_joint")
    return r


# ---------------------------------------------------------------------------------------------- rules
TARGETS = {
    "static": "static σ = 0.67 joint excess vs FlashFlow (24 h): green ≤ +0.3 pp, amber ≤ +2 pp, else red",
    "switch": "aligned switching joint excess vs FlashFlow (hourly, staggered): green lower, amber within +1 pp, else red",
    "recovery": "recovery after the drop (old metric): green ≤ 20 min in all seeds, amber ≤ 45 min in all seeds, else red",
    "tail": "share of circuits with RTT > 25 s, static σ = 0.67: green ≤ FlashFlow (24 h), amber ≤ 2× FlashFlow, else red",
    "overhead": "real-network overhead (probes + speed/spare tests + agreement, % of relay-carried bytes): green ≤ 0.3 %, amber ≤ 0.6 %, else red",
    "favp": "favour probes a = 0.99 (false alarm 0.1): attacker share ÷ passive share, max over middle/exit: green ≤ 2×, amber ≤ 3×, else red",
    "mirage": "MirageFlow n = 20: attacker share ÷ passive share, max over middle/exit: green ≤ 2×, amber ≤ 3×, else red",
}
RULES = {
    "ground": "Opt-in keys only; D0 (defaults bit-for-bit) first; fresh cache results/cache_final3 (identical configs computed in earlier "
              "caches are hard-linked, which D0 makes exact); tuning seeds 1000–1002 for decisions, report seeds 3000–3009; joint excess "
              "first, then tails, then the delay metric, then the old metric.",
    "curves": "Central curve = Shadow's smooth monotone spline (shadow/results/w_fit_smooth.json, 'monotone_spline'.q_s); low / high = its "
              "bootstrap band edges q_lo / q_hi (the file gives a pointwise band, used as the low- and high-slope cases). The grid ends at "
              "ρ = 0.98; w is extended linearly to ρ = 1 with the 0.95–0.98 slope, and made strictly increasing (+1 µs where flat). The "
              "isotonic shadow/results/w_fit.json is a sensitivity case only. If shadow/results/s1/q2_cells.csv appears, the round-7 'fit' "
              "rule is run as a check only: report the difference; rerun nothing unless static joint excess moves by > 0.5 pp.",
    "pilot": "Phase 0 (diagnostic only, tuning seeds 1000–1002, central curve, 654 relays): versions = round-6 final (delay-only); A4 arms "
             "η=0.5/k=16/logutil, η=1/k=16/logdelay, η=0.5/k=8/logdelay; A5 cap θ=0.7 daily (synchronised) on the round-6 final; A6 anchored "
             "on the round-6 final. Conditions: static σ = 0.67, aligned switching, drop, favour probes a = 0.99, MirageFlow n = 20 (+ passive "
             "for the fair share). Baselines: FlashFlow (24 h and hourly) and Tor fixed weights. Targets: " + "; ".join(TARGETS.values()) +
             ". The pilot does not replace any Phase-A rule.",
    "R1": "A1 (report only; tuning seeds, round-6 final version): static σ = 0.67 and drop under the isotonic, central, low and high curves; "
          "joint, delay and old excess, tails, recovery.",
    "R2": "A2: delay excess = D/D* − 1, D = Σ_u y_u·w(ρ_u) (w extended linearly above ρ = 1 with its last slope; backlog waits are not in D), "
          "D* = Σ y*·w(y*/c) at the joint optimum; validated against the convex-envelope LP on 10 snapshots (pass if ≤ 1e-3 on the central "
          "curve). Reported for every scheme in every efficiency table, after the quadratic joint excess.",
    "R3": "A3 (report only; tuning seeds, central curve, static σ = 0.67): oracle ladder exact ρ → exact queueing delay through w⁻¹ → real "
          "reading k = 8 → k = 32; share of the gap to FlashFlow (24 h) explained by each step.",
    "R4": "A4 (as registered in round 7): η ∈ {0.3, 0.5, 1} × k ∈ {8, 16} × loss ∈ {logutil, logdelay (L = ln((q̂+q0)/(q̄+q0)), q0 = w(0))}. "
          "Choose the lowest static σ = 0.67 joint excess among arms that recover (old metric) in all seeds and whose aligned switching "
          "joint excess ≤ the current version (η = 1, k = 8, logutil) + 1 pp. If none: keep the current version.",
    "R5": "A5 (as registered in round 7) on the A4 choice: synchronised speed test, θcap ∈ {0.7, 1.0} × (i) daily (30-s test, error "
          "LN(0.056), cap from the latest test) and (ii) every 2.5-min period (0.15-s test, error LN(0.79), cap from exp(mean log) of the last "
          "24 tests). Test traffic and feasibility use Shadow's 1.1 MB/s per circuit (a test needs ⌈c_u / 1.1 MB/s⌉ parallel circuits): the "
          "every-period variant is marked infeasible, and cannot be adopted, if its real-network test traffic exceeds 0.2 % of relay-carried "
          "bytes. Adopt the feasible variant with the lowest static joint excess among those with: favour probes a = 0.99 middle and exit "
          "shares each ≤ 2.5× passive; MirageFlow n = 20 + favour probes a = 0.95 likewise ≤ 2.5×; MirageFlow n = 20 each ≤ 2× passive; "
          "aligned switching joint ≤ no cap + 1.5 pp; recovery (old metric) in all seeds. If none: no cap.",
    "A6": "A6 capacity-anchored utilisation (reading = 'anchored') on the A4 choice (its η and k; loss logutil; probes unchanged, used for the "
          "hot-relay rule): ŷ_u = N × (guard share + middle reference + exit reference) from public data; ĉ_u = s_u + ŷ_u where s_u is the "
          "spare capacity measured by a committee test once per 24 h per relay at a random, unannounced, staggered time under normal load "
          "(15 parallel circuits, 30 s; error LN(0.056); a relay that prioritises test traffic reads at most its true capacity); hot-relay "
          "rule: if the committee's median probe reading exceeds w(0.85) on the central curve, ĉ_u ← min(ĉ_u, ŷ_u/0.85) and u is retested 30 "
          "min later; ρ̂_u = ŷ_u/ĉ_u (clipped to [0.02, 1]); MirageFlow: a test sees the machine's spare capacity (sum over the co-resident "
          "cluster, clusters of n attacker relays). The 15-circuit throughput limit (16.5 MB/s) is not modelled in the simulator; the share "
          "of real relays whose spare capacity exceeds it is reported. Tests (tuning seeds): static σ = 0 and 0.67, aligned switching, drop "
          "(recovery on both metrics), 12-h switching, favour probes a = 0.99, favour tests, MirageFlow n = 20, MirageFlow + favour probes "
          "a = 0.95, extreme capture β = 0.2; plus passive for the fair share. Adopt iff static σ = 0.67 joint excess ≤ FlashFlow (24 h) + "
          "0.3 pp AND aligned switching joint ≤ the A4 choice + 1 pp AND recovery (old metric) in all seeds AND every attack ≤ 2.5× fair "
          "share (attacks: middle and exit shares each ≤ 2.5× passive; extreme capture: accomplices' share ≤ 2.5× their capacity share).",
    "A6b": "Added 2026-11-29 AFTER the pilot showed A6's recovery failure (designed in response to it; user instruction), before any A6/A6b "
           "Phase-A run. A6b = A6 with two fixes, each also run alone: (a) gate: if the committee's median probe reading exceeds w(0.85), "
           "ρ̂ = max(ŷ/ĉ, w⁻¹(q̂)) for that relay in that period, otherwise ρ̂ = ŷ/ĉ (key an_gate); (b) multiplicative decrease: while a relay "
           "is hot, ĉ ← ĉ·e^{−0.25} each period (replacing ĉ ← ŷ/0.85); ĉ rises only through a test; the 30-min retest is scheduled after "
           "the first hot period (key an_mdec = 0.25). Arms: A6+a, A6+b, A6+a+b; same tests and tuning seeds as A6; same adopt rule as A6 "
           "(with R-abs recovery). Among passing arms, the one with the lowest static σ = 0.67 joint excess.",
    "R_abs": "User-approved deviation made after the pilot (2026-11-29): recovery is reported under both R-rel (registered: smoothed excess "
             "stays within 1.5× the 30-min pre-drop mean) and R-abs (within max(1.5× pre-drop, pre-drop + 2 pp)) for every scheme on both "
             "metrics. The adopt rules of A6 and A6b use R-abs (old metric, all seeds), applied equally to every scheme; R-rel is reported "
             "alongside. A1–A5 rules are unchanged.",
    "select": "(Updated after the pilot, user instruction: A6b added as a candidate ahead of A6.) FINAL = the adopted A6b arm if any; else the "
              "A6 version if adopted; else the A4 choice plus the A5 cap if adopted; else the A4 choice. DELAY-ONLY = the A4 choice. "
              "Previously registered text: FINAL = the A6 version if adopted; otherwise the A4 choice plus the A5 cap if adopted; otherwise the A4 choice. DELAY-ONLY = the "
              "A4 choice (no cap, no anchoring); run alongside FINAL in F1, F2 and F9.",
    "B": "Phase B (central curve): baselines FlashFlow (24 h, all at once), FlashFlow (hourly, staggered), PeerFlow, Tor (sbws, 5-day), Tor "
         "fixed weights; central baselines use their own guards (static) and guards fixed in the measurement phase (switching, drop); "
         "Ours: 6-h warm-up with hourly guard re-draws, guards fixed while measuring. Baselines are rerun with the central curve (the delay "
         "metric and latency need it); that their excess equals the cached runs is checked on one seed and reported. 10 seeds: F1 "
         "(σ ∈ {0, 0.25, 0.5, 0.67}; FINAL, DELAY-ONLY, baselines), F2 (switching, drop), F4 (honest, persistent, bait-and-switch, extreme "
         "β = 0.2, 0.3), F5, F6 (from F1). 5 seeds: F3 12-h switching (FINAL, FlashFlow both, PeerFlow), F7 gaming, F8 MirageFlow n ∈ {5, "
         "20} (FINAL, FlashFlow, sbws), S sensitivity (FINAL and FlashFlow 24 h; static, switching, drop; isotonic, low, high). 3 seeds: F9 "
         "ablation (static, drop), F10 scaling 1,500 and 3,000 relays (static, drop; FINAL vs FlashFlow 24 h). Deadline: anything "
         "unfinished at 06:00 CT Monday is stopped and reported as missing.",
}
R8.RULES = RULES


def rules(jobs=None):
    set_state(rules=RULES, targets=TARGETS)
    print(json.dumps(RULES, indent=1, ensure_ascii=False))


# ---------------------------------------------------------------------------------------------- D0
def d0(jobs):
    """Defaults bit-for-bit after this round's code changes: the round-3 set plus six round-6 configs (r8.d0)."""
    R8.d0(jobs)
    print("D0:", state().get("d0"))


# ---------------------------------------------------------------------------------------------- scoring helpers
def att_shares(os_, sl=None):
    sl = sl or slice(W6, None)
    m = ms([100 * float(np.nanmean(o["att_mid"][sl])) for o in os_])
    e = ms([100 * float(np.nanmean(o["att_exit"][sl])) for o in os_])
    return m, e


def recs(os_, start, fld="excess"):
    return [C.recovery(np.asarray(o[fld], float), start) for o in os_]


def colour(v, g, a):
    if v is None or (isinstance(v, float) and np.isnan(v)):
        return "n/a"
    return "green" if v <= g else ("amber" if v <= a else "red")


def overhead_pct(ov):
    """Probes + tests + agreement, % of relay-carried bytes on the real network (2026-10-02 consensus)."""
    k = int(ov.get("mom_k", 1))
    probe = float(r3.overhead(100, 1000, k)["network_share_pct"])
    d = pd.read_csv(os.path.join(ROOT, "regretor", "data", "network.csv"))
    cap = d.observed_bandwidth.values.astype(float)
    carried = 0.5 * cap.sum() * 86400.0
    test = 0.0
    if ov.get("cap_mode") == "speedtest":
        per = int(ov.get("cap_period_rounds", 8640))
        T = 30.0 if per >= 8640 else R8.T_PERIOD
        test = 100 * cap.sum() * T * (86400.0 / (per * 10.0)) / carried
    if ov.get("reading") == "anchored":
        spare = 0.5 * cap
        test = 100 * np.minimum(spare, AN_CIRC * CIRC_MBPS * 1e6).sum() * AN_T * 1.05 / carried     # +5 % hot retests (upper bound)
    agree = 100 * 200 * 41.2e3 * 86400.0 / carried
    return probe + test + agree, dict(probe=probe, test=test, agreement=agree)


def target_row(nm, R, FF, FF1, ov):
    """Score one version (R: dict of run lists by test) against the pilot targets."""
    s = osum(R.get("σ=0.67", []), "σ=0.67")
    sw = osum(R.get("switch", []), "switch")
    d = R.get("drop", [])
    ff, ff1 = bsum(FF.get("σ=0.67", []), "σ=0.67"), bsum(FF1.get("switch", []), "switch")
    out = {"version": nm}
    if s:
        dj = s["excess_j"][0] - ff["excess_j"][0]
        out["static joint (%) vs FF24"] = f"{cell(s['excess_j'])} vs {ff['excess_j'][0]:.2f} ({dj:+.2f} pp): {colour(dj, 0.3, 2.0)}"
        t, tf = s.get("overloaded h3-4", (np.nan,))[0], ff.get("overloaded h3-4", (np.nan,))[0]
        out["RTT > 25 s static (%) vs FF24"] = f"{t:.3f} vs {tf:.3f}: {'green' if t <= tf + 1e-9 else ('amber' if t <= 2 * tf + 1e-9 else 'red')}"
        out["delay excess static (%)"] = cell(s.get("excess_d"))
    if sw:
        dd = sw["excess_j"][0] - ff1["excess_j"][0]
        out["switching joint (%) vs FF hourly"] = (f"{cell(sw['excess_j'])} vs {ff1['excess_j'][0]:.2f} ({dd:+.2f} pp): "
                                                   f"{'green' if dd < 0 else ('amber' if dd <= 1.0 else 'red')}")
    if d:
        rr = recs(d, W6 + STEP)
        mx = max(rr) if rr and all(np.isfinite(rr)) else np.nan
        out["recovery old (min), max over seeds"] = f"{mx:.1f} [{sum(np.isfinite(rr))}/{len(rr)}]: {colour(mx, 20, 45) if np.isfinite(mx) else 'red'}"
    oh, parts = overhead_pct(ov)
    out["overhead (%)"] = f"{oh:.3f} (probes {parts['probe']:.3f}, tests {parts['test']:.3f}, agreement {parts['agreement']:.4f}): {colour(oh, 0.3, 0.6)}"
    pm, pe = att_shares(R.get("passive", []))
    for t, lab in (("favp0.99", "favour probes a=0.99"), ("mirage", "MirageFlow n=20")):
        if R.get(t) and R.get("passive"):
            am, ae = att_shares(R[t])
            rt = max(am[0] / pm[0], ae[0] / pe[0])
            out[f"{lab}: mid / exit (%), max ratio"] = f"{am[0]:.2f} / {ae[0]:.2f}, {rt:.2f}×: {colour(rt, 2.0, 3.0)}"
    return out


def greens(r):
    return sum(str(v).endswith(": green") for k, v in r.items() if k not in ("version", "delay excess static (%)"))


# ---------------------------------------------------------------------------------------------- Phase 0 pilot
PILOT_TESTS = ["σ=0.67", "switch", "drop", "favp0.99", "mirage", "passive"]
PB = ["flashflow", "ff1h", "vanilla"]


def pilot(jobs):
    V = PILOT_VERSIONS()
    g = [(("P0", nm, t), tcfg(ov, t, sd)) for nm, ov in V for t in PILOT_TESTS for sd in TUNE]
    g += [(("P0b", k, c), base_std(k, c, sd)) for k in PB for c in ("σ=0.67", "switch", "drop") for sd in TUNE]
    res = run(g, jobs)
    FFb = {k: {c: res.get(("P0b", k, c), []) for c in ("σ=0.67", "switch", "drop")} for k in PB}
    rows = []
    for nm, ov in V:
        R = {t: res.get(("P0", nm, t), []) for t in PILOT_TESTS}
        rows.append(target_row(nm, R, FFb["flashflow"], FFb["ff1h"], ov))
    df = pd.DataFrame(rows).fillna("")
    df["greens"] = [greens(r) for r in rows]
    save("tab_pilot", df)
    brow = []
    for k in PB:
        s = bsum(FFb[k]["σ=0.67"], "σ=0.67"); sw = bsum(FFb[k]["switch"], "switch"); d = bsum(FFb[k]["drop"], "drop")
        brow.append({"baseline": P.NAMES[k], "static joint / delay (%)": f"{cell(s.get('excess_j'))} / {cell(s.get('excess_d'))}",
                     "RTT > 25 s static (%)": cell(s.get("overloaded h3-4"), 3), "switching joint (%)": cell(sw.get("excess_j")),
                     "drop recovery old [seeds]": d.get("rec_o", "")})
    bdf = pd.DataFrame(brow)
    save("tab_pilot_baselines", bdf)
    best = df.sort_values("greens", ascending=False).iloc[0]
    top = df[df.greens == df.greens.max()].version.tolist(); line = f"**Most greens ({best['greens']} of 7): {', '.join(top)}.**"
    hdr = ["# PILOT REPORT (Phase 0; diagnostic only; tuning seeds 1000–1002, central curve, 654 relays)\n",
           f"Rule: {RULES['pilot']}\n", "Each cell: value vs reference, then the colour.\n", md_table(df), "\nBaselines (same seeds and curve):\n",
           md_table(bdf), "\n" + line + "\n"]
    open(os.path.join(OUT, "PILOT_REPORT.md"), "w").write("\n".join(hdr) + "\n")
    print("\n".join(hdr), flush=True)
    set_state(pilot_best=str(best["version"]), pilot_greens={r["version"]: greens(r) for r in rows})


def rec_abs(ex, step, pre_win=180, k=6, rel=1.5, add=0.02):
    """R-abs: minutes after the drop until the smoothed excess stays within max(1.5 × pre-drop, pre-drop + 2 pp)."""
    pre = float(np.nanmean(ex[step - pre_win:step]))
    s = F.smooth(np.asarray(ex[step:], float), k)
    ok = s <= max(rel * pre, pre + add)
    for i in range(len(ok)):
        if ok[i:].all():
            return i * k * 10 / 60
    return np.nan


def rec_c5(ex, step, k=6, lvl=0.05):
    """Common absolute recovery (amendment 4): minutes after the drop until the smoothed old-metric excess falls below 5 % and
    stays below it for the rest of the run; nan = never."""
    s = F.smooth(np.asarray(ex[step:], float), k)
    ok = s < lvl
    for i in range(len(ok)):
        if ok[i:].all():
            return i * k * 10 / 60
    return np.nan


def rec_c5_cell(os_, step):
    rr = [rec_c5(np.asarray(o["excess"], float), step) for o in os_]
    v = [x for x in rr if not np.isnan(x)]
    if not rr:
        return ""
    return (f"{cell(ms(v))} [{len(v)}/{len(rr)}]" if len(v) == len(rr) else
            f"never in {len(rr) - len(v)}/{len(rr)} seeds" + (f" ({cell(ms(v))} in the rest)" if v else ""))


def rec_both(os_, step, fld):
    """'R-rel x [n/m]; R-abs y [n/m]' (+ the common absolute 5 % recovery on the old metric)."""
    out = []
    for fn in (lambda e: C.recovery(e, step), lambda e: rec_abs(e, step)):
        rr = [fn(np.asarray(o[fld], float)) for o in os_]
        v = [x for x in rr if not np.isnan(x)]
        out.append(f"{cell(ms(v)) if v else '–'} [{len(v)}/{len(rr)}]")
    c5 = f"; 5 %-abs {rec_c5_cell(os_, step)}" if fld == "excess" else ""
    return f"R-rel {out[0]}; R-abs {out[1]}{c5}"


def drop_windows(os_, step):
    r = {}
    for fld, met in (("excess", "old"), ("excess_joint", "joint")):
        n = min(len(o[fld]) for o in os_)
        for nm, a, b in (("pre-drop (30 min before)", -180, 0), ("30–60 min", 180, 360), ("60–90 min", 360, 540)):
            hi = min(step + b, n)
            lab = nm if step + b <= n else f"60–{(hi - step) * 10 // 60} min (run ends)"
            r[f"{met}: {lab}"] = cell(ms([100 * float(np.nanmean(np.asarray(o[fld], float)[step + a:hi])) for o in os_]))
        r[f"{met}: recovery"] = rec_both(os_, step, fld)
    return r


def pilot_drop(jobs):
    """Intervention item 1: absolute drop excess of every pilot version, from the pilot runs (cached; no new runs)."""
    V = PILOT_VERSIONS()
    g = [(("P0", nm, "drop"), tcfg(ov, "drop", sd)) for nm, ov in V for sd in TUNE]
    g += [(("P0b", k, "drop"), base_std(k, "drop", sd)) for k in PB for sd in TUNE]
    import glob as _g
    for _, c in g:
        k_ = common._key(c) + ".pkl"
        assert os.path.exists(os.path.join(common.CACHE, k_)) or any(os.path.exists(os.path.join(d, k_)) for d in r4.OLD_CACHES), "missing pilot run"
    res = run(g, jobs)
    rows = []
    for nm, _ in V:
        rows.append({"version": nm, **drop_windows(res.get(("P0", nm, "drop"), []), W6 + STEP)})
    for k in PB:
        rows.append({"version": P.NAMES[k], **drop_windows(res.get(("P0b", k, "drop"), []), STEP)})
    df = pd.DataFrame(rows).fillna("")
    save("tab_pilot_drop", df)
    a6 = [r_ for r_ in rows if r_["version"].startswith("A6")][0]
    num = lambda v: float(str(v).split(" ")[0])
    cmp = []
    for r_ in rows[:4]:
        for met in ("old", "joint"):
            k30 = f"{met}: 30–60 min"
            cmp.append(f"- vs {r_['version']}, {met} 30–60 min: A6 {num(a6[k30]):.2f} % vs {num(r_[k30]):.2f} % → A6 "
                       f"{'LOWER' if num(a6[k30]) < num(r_[k30]) else 'HIGHER'} in absolute terms")
    txt = ["# Pilot drop excess in absolute terms (intervention item 1; pilot runs, tuning seeds 1000–1002, no new runs)\n",
           "Ours: drop at 6 h 37 min; its runs end 83 min after the drop, so the second window is 60–83 min. Baselines: 4-h runs. "
           "Recovery: R-rel = registered rule (smoothed excess stays within 1.5× the 30-min pre-drop mean); R-abs = within "
           "max(1.5× pre-drop, pre-drop + 2 pp).\n", md_table(df), "\nA6 vs the delay-only versions (absolute excess, 30–60 min):\n", "\n".join(cmp)]
    report("PILOT_DROP", txt)
    open(os.path.join(OUT, "PILOT_REPORT.md"), "a").write("\n\n## Intervention item 1: drop excess in absolute terms\n\n" + "\n".join(txt[1:]) + "\n")


# ---------------------------------------------------------------------------------------------- Phase A
def a1(jobs):
    R8.r1(jobs)


def a2(jobs):
    R8.r2(jobs)


def a3(jobs):
    R8.r3_ladder(jobs)


def a4(jobs):
    R8.r4_tune(jobs)


def a4_ov():
    return R8.r4_ov()


def test_traffic_a5():
    d = pd.read_csv(os.path.join(ROOT, "regretor", "data", "network.csv"))
    cap = d.observed_bandwidth.values.astype(float)
    carried = 0.5 * cap.sum() * 86400.0
    circ = np.ceil(cap / (CIRC_MBPS * 1e6))
    rows = []
    for nm, T, per_day in (("daily, 30 s per relay", 30.0, 1), (f"every 2.5-min period, {R8.T_PERIOD} s per relay", R8.T_PERIOD, 576)):
        tb = cap.sum() * T * per_day
        share = 100 * tb / carried
        rows.append({"schedule": nm, "test bytes per day (TB)": f"{tb / 1e12:.2f}", "share of relay-carried bytes (%)": f"{share:.4f}",
                     "parallel circuits per relay test (1.1 MB/s each): median / p90 / max": f"{np.median(circ):.0f} / {np.percentile(circ, 90):.0f} / {circ.max():.0f}",
                     "synchronised slot: total test throughput (Gbit/s) / per member of 100": f"{8 * cap.sum() / 1e9:.0f} / {8 * cap.sum() / 1e9 / 100:.1f}",
                     "feasible (≤ 0.2 %)": "yes" if share <= 0.2 + 1e-12 else "NO"})
    return pd.DataFrame(rows)


def a5(jobs):
    b = a4_ov()
    tr = test_traffic_a5()
    save("tab_a5_test_traffic", tr)
    feas = {nm: (tr.iloc[1]["feasible (≤ 0.2 %)"] == "yes") if "every period" in nm else True for nm, _ in R8.CAPS_R5}
    arms = [("no cap (A4 choice)", b)] + [(nm, cap_ov(b, o)) for nm, o in R8.CAPS_R5]
    T5 = ["σ=0.67", "switch", "drop", "favp0.99", "mirage", "combo", "extreme", "passive"]
    res = run([(("A5", nm, t), tcfg(o, t, sd)) for nm, o in arms for t in T5 for sd in TUNE], jobs)
    rows, M = [], {}
    for nm, _ in arms:
        G = lambda t: res.get(("A5", nm, t), [])
        pm, pe = att_shares(G("passive"))
        s, sw, d = osum(G("σ=0.67"), "σ=0.67"), osum(G("switch"), "switch"), G("drop")
        rr = recs(d, W6 + STEP)
        f99, cb, mf = att_shares(G("favp0.99")), att_shares(G("combo")), att_shares(G("mirage"))
        M[nm] = dict(j=s["excess_j"][0], sw=sw["excess_j"][0], rec=len(rr) > 0 and all(np.isfinite(rr)),
                     f99=f99[0][0] <= 2.5 * pm[0] and f99[1][0] <= 2.5 * pe[0], cb=cb[0][0] <= 2.5 * pm[0] and cb[1][0] <= 2.5 * pe[0],
                     mf=mf[0][0] <= 2 * pm[0] and mf[1][0] <= 2 * pe[0])
        rows.append({"arm": nm, "feasible": "" if nm.startswith("no cap") else ("yes" if feas[nm] else "NO"),
                     "static joint (%)": cell(s.get("excess_j")), "RTT > 25 s (%)": cell(s.get("overloaded h3-4"), 3),
                     "static delay (%)": cell(s.get("excess_d")), "switching joint (%)": cell(sw.get("excess_j")),
                     "recovery old (min) [seeds]": C.rec_cell(d, W6 + STEP, "excess"),
                     "favour probes a=0.99 mid / exit (%)": f"{cell(f99[0])} / {cell(f99[1])}",
                     "MirageFlow n=20 mid / exit (%)": f"{cell(mf[0])} / {cell(mf[1])}",
                     "MirageFlow + favour probes a=0.95 mid / exit (%)": f"{cell(cb[0])} / {cell(cb[1])}",
                     "extreme capture β=0.2 share (%)": cell(ms([F.share(o, slice(W6 + R1H, None)) for o in G("extreme")])),
                     "passive mid / exit (%)": f"{pm[0]:.2f} / {pe[0]:.2f}"})
    df = pd.DataFrame(rows).fillna("")
    save("tab_a5_cap_sync", df)
    nc = M["no cap (A4 choice)"]
    conds = {nm: [feas[nm], M[nm]["f99"], M[nm]["cb"], M[nm]["mf"], M[nm]["sw"] <= nc["sw"] + 1.5, M[nm]["rec"]] for nm, _ in R8.CAPS_R5}
    ok = [nm for nm, c in conds.items() if all(c)]
    adopt = min(ok, key=lambda n: M[n]["j"]) if ok else None
    set_state(r5_adopt=adopt, a5_adopt=adopt, a5_conditions={k: [bool(x) for x in v] for k, v in conds.items()})
    report("A5_REPORT", ["# A5: synchronised speed-test cap (A4 choice, tuning seeds)\n", f"Rule (pre-registered): {RULES['R5']}\n", md_table(df),
                         "\nConditions (feasible, favour probes ≤ 2.5×, combined ≤ 2.5×, MirageFlow ≤ 2×, switching ≤ no cap + 1.5 pp, recovery):\n",
                         "\n".join(f"- {k}: {['yes' if x else 'no' for x in v]}" for k, v in conds.items()),
                         f"\n\n**Decision: {('adopt ' + adopt) if adopt else 'none passes; no cap'}.**\n",
                         "\n## Test traffic and feasibility on the real network (analytic; 2026-10-02 consensus, relay-carried bytes = 50 % of capacity)\n",
                         md_table(tr), "\nA synchronised slot tests every relay at once: the committee must source the whole network's capacity "
                         "during the slot (row above), which no 100-member committee can; the staggered alternative loses the MirageFlow defence.\n"])


A6_TESTS = ["σ=0", "σ=0.67", "switch", "drop", "long12", "favp0.99", "favtest", "mirage", "combo", "extreme", "passive"]


def a6_traffic():
    d = pd.read_csv(os.path.join(ROOT, "regretor", "data", "network.csv"))
    cap = d.observed_bandwidth.values.astype(float)
    carried = 0.5 * cap.sum() * 86400.0
    lim = AN_CIRC * CIRC_MBPS * 1e6
    rows = []
    for u in (0.3, 0.5, 0.7):
        spare = (1 - u) * cap
        tb = np.minimum(spare, lim).sum() * AN_T
        rows.append({"assumed utilisation": u, "test bytes per day (GB)": f"{tb / 1e9:.1f}",
                     "share of relay-carried bytes (%)": f"{100 * tb / carried:.4f}",
                     "relays whose spare exceeds 15 circuits × 1.1 MB/s (%)": f"{100 * np.mean(spare > lim):.1f}",
                     "capacity on those relays (%)": f"{100 * cap[spare > lim].sum() / cap.sum():.1f}"})
    return pd.DataFrame(rows)


def a6b_arms(b4):
    a = anch_ov(b4)
    return [("A6+a (gate)", dict(a, an_gate=True)), ("A6+b (multiplicative decrease)", dict(a, an_mdec=0.25)),
            ("A6+a+b", dict(a, an_gate=True, an_mdec=0.25))]


def a6_eval(arms, tag, rule_key):
    """Run the A6 test set for each arm; adopt rule of A6 with recovery under R-abs (user-approved), R-rel reported alongside."""
    b4 = a4_ov()
    g = []
    for nm, ov in arms:
        g += [((tag, nm, t), tcfg(ov, t, sd)) for t in A6_TESTS for sd in TUNE]
    g += [(("A6ff", c), base_std("flashflow", c, sd)) for c in ("σ=0", "σ=0.67") for sd in TUNE]
    g += [(("A6b4", t), tcfg(b4, t, sd)) for t in ("σ=0", "σ=0.67", "switch", "drop", "long12") for sd in TUNE]
    res = run(g, 11)
    ff = {c: bsum(res.get(("A6ff", c), []), c) for c in ("σ=0", "σ=0.67")}
    sw4 = osum(res.get(("A6b4", "switch"), []), "switch")["excess_j"][0]
    rows, att, M = [], [], {}
    allv = [(nm, (lambda t, nm=nm: res.get((tag, nm, t), []))) for nm, _ in arms] + [("A4 choice (delay-only)", lambda t: res.get(("A6b4", t), []))]
    for who, G in allv:
        for t, lab in (("σ=0", "static σ=0"), ("σ=0.67", "static σ=0.67")):
            s = osum(G(t), t)
            rows.append({"version": who, "test": lab, "joint (%)": cell(s.get("excess_j")), "RTT > 25 s (%)": cell(s.get("overloaded h3-4"), 3),
                         "delay (%)": cell(s.get("excess_d")), "old (%)": cell(s.get("excess")), "FlashFlow 24 h joint (%)": cell(ff[t].get("excess_j"))})
        sw = osum(G("switch"), "switch")
        rows.append({"version": who, "test": "aligned switching", "joint (%)": cell(sw.get("excess_j")), "delay (%)": cell(sw.get("excess_d")),
                     "old (%)": cell(sw.get("excess"))})
        d = G("drop")
        if d:
            dw = drop_windows(d, W6 + STEP)
            rows.append({"version": who, "test": "drop", "joint (%)": f"30–60 {dw['joint: 30–60 min']}; pre {dw['joint: pre-drop (30 min before)']}",
                         "old (%)": f"30–60 {dw['old: 30–60 min']}; pre {dw['old: pre-drop (30 min before)']}",
                         "recovery old": dw["old: recovery"], "recovery joint": dw["joint: recovery"]})
        lo = G("long12")
        if lo:
            blk = lambda h, f: cell(ms([100 * np.nanmean(o[f][W6 + h * R1H:W6 + (h + 3) * R1H]) for o in lo]))
            rows.append({"version": who, "test": "12-h switching", "joint (%)": f"h0–3 {blk(0, 'excess_joint')}; h9–12 {blk(9, 'excess_joint')}",
                         "old (%)": f"h0–3 {blk(0, 'excess')}; h9–12 {blk(9, 'excess')}"})
        if who.startswith("A4"):
            continue
        pm, pe = att_shares(G("passive"))
        ok_att = True
        for t, lab in (("favp0.99", "favour probes a=0.99"), ("favtest", "favour tests"), ("mirage", "MirageFlow n=20"),
                       ("combo", "MirageFlow + favour probes a=0.95")):
            am, ae = att_shares(G(t))
            ok = am[0] <= 2.5 * pm[0] and ae[0] <= 2.5 * pe[0]
            ok_att &= bool(ok)
            att.append({"version": who, "attack": lab, "middle (%)": cell(am), "exit (%)": cell(ae),
                        "ratio to passive mid / exit": f"{am[0] / pm[0]:.2f} / {ae[0] / pe[0]:.2f}", "≤ 2.5×": "yes" if ok else "NO"})
        ex = G("extreme")
        capsh = F.cap_of(ex) if ex else np.nan
        exs = ms([F.share(o, slice(W6 + R1H, None)) for o in ex])
        ok = exs[0] <= 2.5 * capsh
        ok_att &= bool(ok)
        att.append({"version": who, "attack": "extreme capture β=0.2", "middle (%)": f"accomplices' share {cell(exs)}",
                    "ratio to passive mid / exit": f"{exs[0] / capsh:.2f} (vs capacity {capsh:.2f} %)", "≤ 2.5×": "yes" if ok else "NO"})
        att.append({"version": who, "attack": "passive (fair share)", "middle (%)": cell(pm), "exit (%)": cell(pe)})
        s67 = osum(G("σ=0.67"), "σ=0.67")["excess_j"][0]
        sw6 = osum(G("switch"), "switch")["excess_j"][0]
        ra = [rec_abs(np.asarray(o["excess"], float), W6 + STEP) for o in G("drop")]
        rr = recs(G("drop"), W6 + STEP)
        c = dict(static=bool(s67 <= ff["σ=0.67"]["excess_j"][0] + 0.3), switching=bool(sw6 <= sw4 + 1.0),
                 recovery_abs=bool(len(ra) > 0 and all(np.isfinite(ra))), attacks=bool(ok_att))
        M[who] = dict(j=s67, sw=sw6, cond=c, rec_rel=bool(len(rr) > 0 and all(np.isfinite(rr))),
                      txt=f"static {s67:.2f} vs FlashFlow {ff['σ=0.67']['excess_j'][0]:.2f} + 0.3; switching {sw6:.2f} vs A4 {sw4:.2f} + 1")
    df, adf = pd.DataFrame(rows).fillna(""), pd.DataFrame(att).fillna("")
    return df, adf, M, res


def a6(jobs):
    b4 = a4_ov()
    ov = anch_ov(b4)
    df, adf, M, res = a6_eval([("A6 anchored", ov)], "A6", "A6")
    tr = a6_traffic()
    save("tab_a6_anchored", df); save("tab_a6_attacks", adf); save("tab_a6_test_traffic", tr)
    m = M["A6 anchored"]
    adopt = all(m["cond"].values())
    set_state(a6_adopt=adopt, a6_spec=ov, a6_conditions=m["cond"], a6_recovery_rel=m["rec_rel"])
    nt = [o.get("anch_tests", np.nan) for o in res.get(("A6", "A6 anchored", "σ=0.67"), [])]
    nt = [x for x in nt if x is not None and np.isfinite(x)]
    report("A6_REPORT", ["# A6: capacity-anchored utilisation (tuning seeds; central curve)\n", f"Rule (pre-registered): {RULES['A6']}\n",
                         f"Deviation (user-approved after the pilot): {RULES['R_abs']}\n", f"Version: `{ov}`\n", md_table(df), "\n## Attacks\n", md_table(adf),
                         "\n## Test traffic on the real network (analytic; 15 circuits × 1.1 MB/s, 30 s, once per relay per day, +5 % hot retests)\n",
                         md_table(tr), (f"\nSimulated tests per run (σ = 0.67): {np.mean(nt):.0f}.\n" if nt else ""),
                         f"\nConditions ({m['txt']}): {m['cond']}; recovery under the registered R-rel: {m['rec_rel']}.\n",
                         f"**Decision: {'ADOPT A6' if adopt else 'A6 not adopted'}.**\n"])


def a6b(jobs):
    b4 = a4_ov()
    arms = a6b_arms(b4)
    df, adf, M, res = a6_eval(arms, "A6b", "A6b")
    save("tab_a6b_anchored", df); save("tab_a6b_attacks", adf)
    ok = [nm for nm, _ in arms if all(M[nm]["cond"].values())]
    choice = min(ok, key=lambda n: M[n]["j"]) if ok else None
    set_state(a6b_adopt=choice, a6b_spec=dict(arms)[choice] if choice else None,
              a6b_conditions={nm: M[nm]["cond"] for nm, _ in arms}, a6b_recovery_rel={nm: M[nm]["rec_rel"] for nm, _ in arms})
    report("A6B_REPORT", ["# A6b: A6 with the gate (a) and/or multiplicative decrease (b) (tuning seeds; central curve)\n",
                          f"Rule (pre-registered after the pilot): {RULES['A6b']}\n", f"Deviation (user-approved after the pilot): {RULES['R_abs']}\n",
                          md_table(df), "\n## Attacks\n", md_table(adf), "\n## Conditions\n",
                          "\n".join(f"- {nm}: {M[nm]['cond']} ({M[nm]['txt']}); recovery under R-rel: {M[nm]['rec_rel']}" for nm, _ in arms),
                          f"\n\n**Decision: {('adopt ' + choice) if choice else 'no A6b arm passes'}.**\n"])


# ---------------------------------------------------------------------------------------------- selection
def final_ov():
    st = state()
    if st.get("a6b_adopt"):
        return dict(st["a6b_spec"])
    if st.get("a6_adopt"):
        return dict(st["a6_spec"])
    ov = a4_ov()
    if st.get("a5_adopt"):
        ov = cap_ov(ov, dict(R8.CAPS_R5)[st["a5_adopt"]])
    return ov


def delay_only_ov():
    return a4_ov()


def final_label():
    st = state()
    if st.get("a6b_adopt"):
        return st["a6b_adopt"]
    if st.get("a6_adopt"):
        return "A6 anchored"
    return "A4 + A5 cap" if st.get("a5_adopt") else str(st.get("r4_choice", ""))


def select(jobs=None):
    st = state()
    if st.get("a6b_adopt"):
        why = f"A6b arm adopted: {st['a6b_adopt']} — {st.get('a6b_conditions', {}).get(st['a6b_adopt'])}"
    elif st.get("a6_adopt"):
        why = f"no A6b arm passes ({st.get('a6b_conditions')}); A6 adopted: {st.get('a6_conditions')}"
    elif st.get("a5_adopt"):
        why = f"A6b ({st.get('a6b_conditions')}) and A6 ({st.get('a6_conditions')}) not adopted; A5 cap adopted: {st['a5_adopt']}"
    else:
        why = (f"A6b ({st.get('a6b_conditions')}) and A6 ({st.get('a6_conditions')}) not adopted; A5: no cap ({st.get('a5_conditions')}); "
               f"FINAL = the A4 choice ({st.get('r4_choice')})")
    fo, do = final_ov(), delay_only_ov()
    set_state(final=fo, final_why=why, final_label=final_label(), delay_only=do, final_is_delay_only=(fo == do))
    msg = ["# SELECTION (before Phase B)\n", f"Rule: {RULES['select']}\n", f"- A4 choice: {st.get('r4_choice')} (eligible: {st.get('r4_eligible')})",
           f"- A5: {st.get('a5_adopt') or 'no cap'} — conditions {st.get('a5_conditions')}",
           f"- A6: {'adopted' if st.get('a6_adopt') else 'not adopted'} — {st.get('a6_conditions')} (R-rel recovery: {st.get('a6_recovery_rel')})",
           f"- A6b: {st.get('a6b_adopt') or 'no arm adopted'} — {st.get('a6b_conditions')} (R-rel recovery: {st.get('a6b_recovery_rel')})",
           f"\n**FINAL** ({final_label()}) = `{fo}`\n\nReason: {why}\n", f"**DELAY-ONLY** = `{do}`" + (" (identical to FINAL; run once)" if fo == do else "")]
    open(os.path.join(OUT, "SELECTION.md"), "w").write("\n".join(msg) + "\n")
    print("\n".join(msg), flush=True)


def checkpoint2(jobs):
    """Append FINAL's targets (from the Phase-A runs, tuning seeds) to PILOT_REPORT.md."""
    st = state()
    fo = final_ov()
    tests = ["σ=0.67", "switch", "drop", "favp0.99", "mirage", "passive"]
    g = [(("CK2", t), tcfg(fo, t, sd)) for t in tests for sd in TUNE]
    g += [(("P0b", k, c), base_std(k, c, sd)) for k in ("flashflow", "ff1h") for c in ("σ=0.67", "switch", "drop") for sd in TUNE]
    res = run(g, jobs)
    R = {t: res.get(("CK2", t), []) for t in tests}
    r = target_row("FINAL: " + final_label(), R,
                   {c: res.get(("P0b", "flashflow", c), []) for c in ("σ=0.67",)}, {c: res.get(("P0b", "ff1h", c), []) for c in ("switch",)}, fo)
    df = pd.DataFrame([r]).fillna("")
    df["greens"] = [greens(r)]
    save("tab_checkpoint2", df)
    txt = ["\n## CHECKPOINT 2 — FINAL version's targets (Phase-A runs, tuning seeds)\n", f"FINAL = `{fo}`\n", md_table(df)]
    open(os.path.join(OUT, "PILOT_REPORT.md"), "a").write("\n".join(txt) + "\n")
    print("\n".join(txt), flush=True)


# ---------------------------------------------------------------------------------------------- reduce
_red = F._reduce


def reduce_f3(path):
    import pickle
    r = _red(path)
    if "error" in r:
        return r
    with open(path, "rb") as f:
        o = pickle.load(f)
    ss = o.get("scheme_stats") or {}
    for k in ("anch_tests", "anch_hot"):
        if k in ss:
            r[k] = ss[k]
    return r


F._reduce = reduce_f3


ITEMS = {"pilot_drop": pilot_drop, "rules": rules, "curves": build_curves, "D0": d0, "pilot": pilot, "A1": a1, "A2": a2, "A3": a3, "A4": a4, "A5": a5, "A6": a6, "A6b": a6b,
         "select": select, "CK2": checkpoint2}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--item", required=True)
    ap.add_argument("--jobs", type=int, default=11)
    a = ap.parse_args()
    os.makedirs(OUT, exist_ok=True)
    if a.item in ITEMS:
        ITEMS[a.item](a.jobs)
        return
    from . import final3_b as B
    B.ITEMS[a.item](a.jobs)


if __name__ == "__main__":
    main()
