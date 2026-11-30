"""Final round, part 2 (user decision after Phase B started): A6s ("anchored, simple"), quick check, selection, campaign.
Fresh cache results/cache_final4 (identical configs computed earlier are hard-linked: DELAY-ONLY F1/F2, baselines, A6+a).
Outputs stay in results/data/final3/ and results/figures/final3/ (one paper round).

python -m regretor.experiments.final4 --item rules
python -m regretor.experiments.final4 --item D0
python -m regretor.experiments.final4 --item QC
python -m regretor.experiments.final4 --item select4
python -m regretor.experiments.final4 --item C1 | CK | C2 | C3 | report
"""
import argparse
import json
import os

import numpy as np
import pandas as pd

from . import common
from . import final as F
from . import final3 as T
from . import final3_b as B
from . import r3
from . import r4
from . import r6 as P

common.CACHE = os.path.join(common.RESULTS, "cache_final4")
r4.OLD_CACHES = [os.path.join(common.RESULTS, d) for d in ("cache_final3", "cache_r7", "cache_r6", "cache_r5", "cache_final2", "cache_r3",
                                                           "cache_fix", "cache_overnight", "cache_final")]
OUT = T.OUT
W6, R1H, R2H, R4H, STEP = T.W6, T.R1H, T.R2H, T.R4H, T.STEP
TUNE, S10, S5, S3 = T.TUNE, T.S10, T.S5, T.S3
ms, cell, md_table, save, state, set_state, report = T.ms, T.cell, T.md_table, T.save, T.state, T.set_state, T.report
run = T.run


# ---------------------------------------------------------------------------------------------- versions
def a6s_v1_ov():
    """A6s as first registered (true-total scale, per-period own-traffic check); superseded by the amendment."""
    return dict(T.anch_ov(T.r6_final()), an_simple=True, an_ot_thr=0.9, an_ot_min=300.0, an_rmax=5.0, an_retest_lo=150, an_retest_hi=210)


def a6s_ov():
    """A6s after the amendment: K̂ from members' own bytes; own-traffic check over 4 periods, ≥ 3 contributors, seat-weighted median."""
    return dict(a6s_v1_ov(), an_khat=True, an_ot_win=4, an_ot_minc=3, an_fp_from=W6)


def a6s_own_ov():
    return dict(a6s_ov(), an_ot_check=False)


def a6a_v1_ov():
    return dict(T.anch_ov(T.a4_ov()), an_gate=True)


def a6a_ov():
    return dict(a6a_v1_ov(), an_khat=True)


def a5u_ov():
    return dict(T.a4_ov(), cap_mode="speedtest", cap_theta=0.7, cap_period_h=24.0, cap_err=0.056, cap_underload=True)


def a45_ov():
    return T.cap_ov(T.a4_ov())


def do_ov():
    return T.a4_ov()


VERS = lambda: [("A6s−own", a6s_own_ov()), ("A6s", a6s_ov()), ("A6+a", a6a_ov()), ("A5u", a5u_ov()),
                ("A4+A5 (synchronised; INFEASIBLE)", a45_ov()), ("DELAY-ONLY", do_ov())]
VERS_V1 = lambda: [("A6s", a6s_v1_ov()), ("A6+a", a6a_v1_ov()), ("A5u", a5u_ov()), ("A4+A5 (synchronised; INFEASIBLE)", a45_ov()), ("DELAY-ONLY", do_ov())]
CANDS = ["A6s−own", "A6s", "A6+a", "A5u"]
FULL = ("A6s−own", "A6s", "A6+a", "A5u")

favp = T.favp
MIRAGE = T.MIRAGE
SINGLE = {"kind": "favor_probes", "frac": 0.05, "tpr": 0.95, "fpr": 0.1, "favor_tests": True, "single_relay": True}
PSINGLE = {"kind": "passive", "frac": 0.05, "single_relay": True}
ATT = {"favp0.99": favp(0.99), "favtest": T.FAVT, "favtp_single": SINGLE, "passive_single": PSINGLE,
       "mirage24": MIRAGE, "miragespread": dict(MIRAGE, subnet="spread"),
       "combo24": T.COMBO, "combospread": dict(T.COMBO, subnet="spread"),
       "fm0.5": {"kind": "favor_members", "frac": 0.05, "tpr": 0.5}, "fm0.87": {"kind": "favor_members", "frac": 0.05, "tpr": 0.87},
       "passive": T.PASSIVE}
# user, 2026-11-29 ~20:40 CT (after C2, run after C3): co-resident relays that recognise probes AND tests (kept out of ATT so the
# quick-check set is unchanged)
TRIPLE = dict(T.COMBO, favor_tests=True)
TRIPLE_LABEL = "MirageFlow n=20 + favour probes a=0.95 + favour tests"
CAPT = {"extreme": {"byz_strategy": "extreme"}, "frame": {"byz_strategy": "persistent", "frame_n": 20}, "persistent": {"byz_strategy": "persistent"}}
ATT_LABEL = {"favp0.99": "favour probes a=0.99", "favtest": "favour tests", "favtp_single": "favour tests + favour probes a=0.95 (single relay)",
             "mirage24": "MirageFlow n=20, one /24", "miragespread": "MirageFlow n=20, distinct /24s",
             "combo24": "MirageFlow + favour probes a=0.95, one /24", "combospread": "MirageFlow + favour probes a=0.95, distinct /24s",
             "fm0.5": "favour members a=0.5", "fm0.87": "favour members a=0.87", "extreme": "extreme capture β=0.2",
             "frame": "dishonest members frame 20 honest relays (20 % of seats)"}
BASIC = ["σ=0", "σ=0.67", "switch", "drop", "long12"]
QC_TESTS = BASIC + ["extreme", "persistent", "frame"] + list(ATT)
ATT_TESTS = ["favp0.99", "favtest", "favtp_single", "mirage24", "miragespread", "combo24", "combospread", "fm0.5", "fm0.87", "extreme", "frame"]


def cfg(ov, t, sd, curve="central", logs=None):
    if t in ATT:
        return T.ours(ov, ("adv", ATT[t]), sd, curve, logs=logs)
    if t in CAPT:
        return T.ours(ov, ("cap", CAPT[t]), sd, curve, logs=logs)
    return T.tcfg(ov, t, sd, curve, logs=logs)


# ---------------------------------------------------------------------------------------------- rules
RULES4 = {
    "deviation_final4": "User-approved deviations (2026-11-29, after Phase B had started): (1) the selected A5 cap relies on a synchronised "
                        "test slot that A5_REPORT shows is infeasible, so its attack results do not hold for a deployable design; (2) the "
                        "anchored family was ~7 pp better statically than every delay-only version and missed its static threshold by 0.12 pp, "
                        "and A6+a's gate fixed recovery; (3) the measurement rule is simplified, and an own-traffic check replaces grouped "
                        "testing. Phase B of A4+A5 was stopped; its finished items (F1, F2, F4, F3, part of F7) are kept as the fallback.",
    "A6s": "A6s ('anchored, simple'; keys reading='anchored', an_simple): ŷ_u = N × (guard share + middle reference + exit reference) from the "
           "public lists; ĉ_u set by committee speed tests once per 24 h per relay at an unannounced staggered time under normal load, run "
           "directly from members (no helper relay), ~15 parallel circuits from several members, s_u = median per-tester rate × testers "
           "(modelled as the relay's spare capacity × LN(0.056); a relay that prioritises tests reads at most its true capacity; a "
           "co-resident cluster's test sees the machine's spare capacity; no grouping by subnet or AS), ĉ_u = s_u + ŷ_u; after any lowering, "
           "retest at U(25, 35) min (150–210 rounds; a pending retest is kept). Members lower ĉ from their own measurements: probe check "
           "(the member's reading of u > w(0.85) on the central curve) and own-traffic check (share of the member's own carried bytes "
           "through u this period ÷ u's list share < 0.9; per-circuit bytes = the bottleneck throughput fraction min over hops of "
           "min(1, 1/ρ); skipped when the member's expected circuits to u in the period < 300, i.e. Poisson noise ≈ 6 %; noise is the "
           "simulator's own circuit sampling, which has fewer circuits than the real network). If at least half of the members that read "
           "u (probe reading or eligible own-traffic ratio) find it hot by either check, ĉ_u ← min(ĉ_u, ŷ_u / r_u), r_u = max(w⁻¹(median "
           "q̂_u), 0.85 / median ratio_u) clipped to [0.85, 5]. ρ̂_u = ŷ_u / ĉ_u (clipped to [0.02, 5] so r_u up to 5 is usable). "
           "Learner: committee, logutil, η = 1, k = 8, readers-only median, step limit, share floor (round-6 final otherwise). No gate, "
           "cap or grouping.",
    "A5u": "A5u = the A4 choice + the θcap = 0.7 cap with unsynchronised staggered daily tests under normal load (key cap_underload): the "
           "test reads the machine's spare capacity plus the relay's own load, × LN(0.056); a co-resident cluster's test sees the whole "
           "cluster's spare capacity. Feasible fallback.",
    "attacks4": "Attack models (opt-in): favour members (kind favor_members): the attacker identifies seated members with rate a per period "
                "and serves their probes and their own client traffic first (their probes read zero queue at its relays, their own-traffic "
                "ratio sees no loss at its relays); dishonest members (frame_n = 20, capture configuration, 20 % of seats, persistent "
                "proposals): dishonest members report probe reading X_max and own-traffic ratio 0.5 for 20 random honest relays and zero / "
                "1.0 for accomplices; single relay (single_relay): one attacker relay without the Guard flag; MirageFlow placement "
                "(subnet = one /24 or spread): recorded, no mechanism uses it (no grouping), so the two should coincide.",
    "QC": "Quick check (tuning seeds 1000–1002; 12-h switching on the same 3 seeds): A6s and A5u on static σ = 0 and 0.67, aligned switching, "
          "drop (recovery R-rel and R-abs, old and joint), 12-h switching, extreme capture β = 0.2, persistent capture, dishonest members "
          "(framing), favour probes a = 0.99, favour tests, favour tests + favour probes a = 0.95 by a single relay, MirageFlow n = 20 and "
          "MirageFlow + favour probes a = 0.95 each with the cluster in one /24 and over distinct /24s, favour members a ∈ {0.5, 0.87}, "
          "passive (fair share; also single-relay passive). A6+a reuses its A6b runs and adds the new attacks; A4+A5 (labelled infeasible) "
          "and DELAY-ONLY reuse their runs and add the attacks. Targets as the pilot's; recovery uses R-abs (R-rel shown); the attack "
          "target uses the worst attack (attacks: max over middle/exit of share ÷ passive share; single relay vs single passive; capture "
          "and framing: accomplices' share ÷ capacity). Also reported: own-traffic check false positives on honest relays (static and "
          "switching runs) and the largest transient gain (max 10-min mean share ÷ fair share after the warm-up) per attack.",
    "select4": "Step 2 (pre-registered before the quick check runs): candidates A6s, A6+a, A5u. Exclude any that fails recovery (old metric, "
               "R-abs) in any seed. Choose the most green targets; ties by static joint excess, then recovery time. If A6s and A6+a are "
               "within 0.2 pp static and 5 min recovery, choose A6s. If none is eligible: FINAL = A5u if it passes recovery, else DELAY-ONLY. "
               "DELAY-ONLY = the A4 choice.",
    "amendment": "Amendment (user, 2026-11-29 ~16:40 CT; registered before any quick-check result was read; the first quick check, "
                 "started earlier, finished as registered and is superseded for the anchored candidates): (1) absolute scale from members: "
                 "K̂ = seat-weighted median over seated members of (own carried bytes min(ρ,1)·c ÷ own list share, guard + middle + exit), "
                 "ŷ_u = K̂ × (guard + middle + exit share), in every anchored candidate (A6s and A6+a rerun; keys an_khat); (2) own-traffic "
                 "check over a 4-period window: a member contributes if it expects ≥ 300 circuits through u over the window; the check "
                 "acts only if ≥ 3 members contribute, on their seat-weighted median ratio (< 0.9); the probe check is decided by the median "
                 "over the probe readers; u is hot if either fires; r_u uses the median probe reading and the seat-weighted median ratio; (3) "
                 "extra candidate A6s−own = A6s without the own-traffic check, on the full quick-check set; own-traffic false-positive rate "
                 "for A6s = honest relay-periods in which the check fires while the relay's true mean utilisation over the window is < 0.9, "
                 "÷ honest relay-periods in which it was evaluated (≥ 3 contributors), measurement phase only (after the 6-h warm-up), "
                 "static σ = 0.67 and aligned switching runs (also reported ÷ all honest relay-periods); (4) common absolute recovery for "
                 "every scheme: minutes until the smoothed (1-min) old-metric excess falls below 5 % and stays below it to the end of the run, "
                 "else 'never'; the headline recovery number and the recovery target (green ≤ 20 min in every seed, amber ≤ 45); R-rel and "
                 "R-abs reported alongside; (6) campaign sensitivity for FINAL only (3 seeds; static σ = 0.67 and drop): reference period 60 s "
                 "(6 rounds, window 6) with k = 3 (8 × 60/150 = 3.2, rounded: probe traffic per unit time 0.94× unchanged); recovery, static "
                 "excess and agreement cost (×2.5 per unit time); not used for selection. The symmetric step limit e^{±0.25} is kept everywhere.",
    "select5": "Selection (amendment 5, replaces Step 2): candidates A6s−own, A6s, A6+a, A5u. Exclude any candidate whose common absolute "
               "recovery exceeds 20 min or never happens in any seed. Exclude A6s if its own-traffic false-positive rate exceeds 1 %. Among "
               "the rest: most green targets (6 targets: static, tail, switching, recovery (common absolute), overhead, worst attack); ties by "
               "static joint excess, then recovery time. If A6s and A6s−own have the same greens and are within 0.2 pp static and 3 min "
               "recovery, choose A6s−own. If none recovers within 20 min in every seed: the one with the shortest worst-seed recovery among "
               "those within 1 pp of FlashFlow (24 h) statically; if none, DELAY-ONLY.",
    "C": "Step 3 campaign for FINAL on the central curve, report seeds: 10 seeds F1 (σ ∈ {0, 0.25, 0.5, 0.67}), F2 (switching; drop with "
         "per-minute series, recovery both metrics and both definitions), F5 (static σ = 0.67, switching, drop; vs FlashFlow and Tor; "
         "paired), F4 (persistent, bait-and-switch, extreme β = 0.2 and 0.3), F6; 5 seeds F7, F8 (n ∈ {5, 20} and MirageFlow + favour "
         "probes a = 0.95; one /24 and distinct /24s; FINAL vs FlashFlow and sbws), F3, S (isotonic, low, high); 3 seeds F9 ablation and F10 "
         "scaling. Cut order if the estimate passes 05:00 CT: F3 and F10 seeds, then S. Everything stops at 06:00 CT.",
}


def rules(jobs=None):
    st = state()
    r = dict(st.get("rules", {}))
    r.update(RULES4)
    set_state(rules=r)
    print(json.dumps(RULES4, indent=1, ensure_ascii=False))


def d0(jobs):
    from . import r8 as R8
    R8.d0(jobs)
    print("D0:", state().get("d0"))


# ---------------------------------------------------------------------------------------------- quick check
def _rt(m, e, fm, fe):
    """max over positions in which the relay has a fair share of (share ÷ fair share)."""
    v = [a / b for a, b in ((m, fm), (e, fe)) if b > 1e-9]
    return max(v) if v else np.nan


def peak_ratio(os_, pm, pe):
    """Largest 10-min mean share after the warm-up ÷ fair share, max over middle/exit, mean over seeds of the per-seed max."""
    v = []
    for o in os_:
        mm = pd.Series(np.asarray(o["att_mid"][W6:], float)).rolling(60, min_periods=60).mean().max()
        ee = pd.Series(np.asarray(o["att_exit"][W6:], float)).rolling(60, min_periods=60).mean().max()
        v.append(_rt(100 * mm, 100 * ee, pm, pe))
    return float(np.nanmax(v)) if v else np.nan


def attack_ratio(R, t):
    """(mean ratio, peak ratio, text)."""
    os_ = R.get(t, [])
    if not os_:
        return np.nan, np.nan, "–"
    if t in ("extreme", "frame"):
        sh = ms([F.share(o, slice(W6 + R1H, None)) for o in os_])
        cap = F.cap_of(os_)
        return sh[0] / cap, np.nan, f"{sh[0]:.2f} % vs capacity {cap:.2f} %"
    ps = R.get("passive_single" if t == "favtp_single" else "passive", [])
    pm, pe = T.att_shares(ps)
    am, ae = T.att_shares(os_)
    rt = _rt(am[0], ae[0], pm[0], pe[0])
    return rt, peak_ratio(os_, pm[0], pe[0]), f"{am[0]:.2f} / {ae[0]:.2f} % (fair {pm[0]:.2f} / {pe[0]:.2f})"


def ot_fp(os_):
    a = [o.get("anch_ots") for o in os_ if o.get("anch_ots")]
    if not a:
        return "–"
    s = {k: sum(x[k] for x in a) for k in a[0]}
    return (f"pairs flagged while u not overloaded {100 * s['pairs_flag_notover'] / max(s['pairs'], 1):.1f} % of {s['pairs']} eligible "
            f"pairs; own-traffic majority on a non-overloaded honest relay {100 * s['relay_ot_fp'] / max(s['relay_evals'], 1):.1f} % of "
            f"{s['relay_evals']} relay-periods; any-check hot on an honest relay with ρ < 0.85: {100 * s['relay_hot_fp'] / max(s['relay_hot_honest'], 1):.2f} %")


def qc(jobs):
    V = VERS()
    g = []
    for nm, ov in V:
        tests = QC_TESTS if nm in ("A6s", "A5u", "A6+a") else ["σ=0.67", "switch", "drop", "passive"] + ATT_TESTS + ["passive_single"]
        g += [(("QC", nm, t), cfg(ov, t, sd)) for t in tests for sd in TUNE]
    g += [(("P0b", k, c), T.base_std(k, c, sd)) for k in ("flashflow", "ff1h") for c in ("σ=0.67", "switch", "drop") for sd in TUNE]
    res = run(g, jobs)
    ffs = T.bsum(res.get(("P0b", "flashflow", "σ=0.67"), []), "σ=0.67")
    ff1 = T.bsum(res.get(("P0b", "ff1h", "switch"), []), "switch")
    rows, att_rows, M = [], [], {}
    for nm, ov in V:
        R = {t: res.get(("QC", nm, t), []) for t in QC_TESTS + ["passive_single"]}
        s = T.osum(R["σ=0.67"], "σ=0.67")
        sw = T.osum(R["switch"], "switch")
        d = R["drop"]
        r = {"version": nm}
        dj = s["excess_j"][0] - ffs["excess_j"][0]
        r["static joint (%) vs FF24"] = f"{cell(s['excess_j'])} vs {ffs['excess_j'][0]:.2f} ({dj:+.2f} pp): {T.colour(dj, 0.3, 2.0)}"
        t_, tf = s.get("overloaded h3-4", (np.nan,))[0], ffs.get("overloaded h3-4", (np.nan,))[0]
        r["RTT > 25 s static (%)"] = f"{t_:.3f} vs {tf:.3f}: {'green' if t_ <= tf + 1e-9 else ('amber' if t_ <= 2 * tf + 1e-9 else 'red')}"
        dd = sw["excess_j"][0] - ff1["excess_j"][0]
        r["switching joint (%) vs FF hourly"] = f"{cell(sw['excess_j'])} vs {ff1['excess_j'][0]:.2f} ({dd:+.2f} pp): {'green' if dd < 0 else ('amber' if dd <= 1 else 'red')}"
        ra = [T.rec_abs(np.asarray(o["excess"], float), W6 + STEP) for o in d]
        rr = T.recs(d, W6 + STEP)
        mx = max(ra) if ra and all(np.isfinite(ra)) else np.nan
        r["recovery old R-abs (min), max [seeds] (R-rel)"] = (f"{mx:.1f} [{sum(np.isfinite(ra))}/{len(ra)}] (R-rel {sum(np.isfinite(rr))}/{len(rr)}): "
                                                            f"{T.colour(mx, 20, 45) if np.isfinite(mx) else 'red'}")
        oh, parts = T.overhead_pct(ov)
        r["overhead (%)"] = f"{oh:.3f}: {T.colour(oh, 0.3, 0.6)}"
        worst, wl = -1, ""
        for t in ATT_TESTS:
            rt, pk, txt = attack_ratio(R, t)
            att_rows.append({"version": nm, "attack": ATT_LABEL[t], "shares": txt, "ratio to fair share": f"{rt:.2f}",
                             "largest transient gain (10-min max ÷ fair)": f"{pk:.2f}" if np.isfinite(pk) else "–"})
            if np.isfinite(rt) and rt > worst:
                worst, wl = rt, ATT_LABEL[t]
        r["worst attack (× fair share)"] = f"{worst:.2f} ({wl}): {T.colour(worst, 2.0, 3.0)}"
        r["delay excess static (%)"] = cell(s.get("excess_d"))
        r["drop 30–60 joint / old (%)"] = f"{cell(T.osum(d, 'drop').get('excess_j'))} / {cell(T.osum(d, 'drop').get('excess'))}"
        if nm in ("A6s", "A6+a", "A5u"):
            lo = R.get("long12", [])
            if lo:
                r["12-h switching h9–12 joint (%)"] = cell(ms([100 * np.nanmean(o["excess_joint"][W6 + 9 * R1H:W6 + 12 * R1H]) for o in lo]))
        rows.append(r)
        M[nm] = dict(greens=sum(str(v).endswith(": green") for v in r.values()), j=s["excess_j"][0], rec=mx,
                     rec_ok=bool(len(ra) > 0 and all(np.isfinite(ra))))
    df = pd.DataFrame(rows).fillna("")
    df["greens (of 6)"] = [M[r_["version"]]["greens"] for r_ in rows]
    adf = pd.DataFrame(att_rows)
    save("tab_quick_check", df); save("tab_quick_check_attacks", adf)
    fp = pd.DataFrame([{"version": nm, "run": c, "own-traffic check": ot_fp(res.get(("QC", nm, c), []))}
                       for nm in ("A6s",) for c in ("σ=0.67", "σ=0", "switch")])
    save("tab_quick_check_fp", fp)
    # Step 2 selection (pre-registered)
    el = [n for n in CANDS if M[n]["rec_ok"]]
    if el:
        best = sorted(el, key=lambda n: (-M[n]["greens"], M[n]["j"], M[n]["rec"]))[0]
        if best == "A6+a" and "A6s" in el and abs(M["A6s"]["j"] - M["A6+a"]["j"]) <= 0.2 and abs(M["A6s"]["rec"] - M["A6+a"]["rec"]) <= 5:
            best, why = "A6s", "A6s and A6+a within 0.2 pp static and 5 min recovery: the simpler A6s"
        else:
            why = f"eligible {el}; most greens, then static joint, then recovery"
    else:
        best, why = ("A5u", "no candidate eligible; A5u passes recovery") if M["A5u"]["rec_ok"] else ("DELAY-ONLY", "no candidate eligible")
    spec = dict(VERS())[best]
    set_state(final4=best, final4_spec=spec, final4_why=why, qc_greens={k: v["greens"] for k, v in M.items()})
    txt = ["# QUICK CHECK (tuning seeds 1000–1002; central curve)\n", f"Rules: {RULES4['QC']}\n\nSelection: {RULES4['select4']}\n",
           md_table(df), "\n## Attacks (worst one scores the attack target)\n", md_table(adf), "\n## Own-traffic check, false positives (A6s)\n",
           md_table(fp), f"\nSelection: {why}.\n", f"**PROCEED WITH: {best}**\n"]
    report("QUICK_CHECK", txt)


def fp_rate(os_):
    a = [o.get("anch_ots") for o in os_ if o.get("anch_ots")]
    if not a or "win_evals" not in a[0]:
        return np.nan, np.nan, "–"
    ev = sum(x.get("win_evals", 0) for x in a); fp = sum(x.get("win_fp", 0) for x in a)
    fire = sum(x.get("win_fire", 0) for x in a); allp = sum(x.get("win_relay_periods", 0) for x in a)
    r = 100 * fp / ev if ev else 0.0
    return r, 100 * fp / max(allp, 1), (f"{r:.2f} % of {ev} evaluated honest relay-periods ({fp} false, {fire} fired); "
                                        f"{100 * fp / max(allp, 1):.3f} % of all {allp} honest relay-periods")


def qc2(jobs):
    """Quick check after the amendment: all six versions on the full test set (anchored candidates with K̂ and the window)."""
    V = VERS()
    g = []
    for nm, ov in V:
        tests = QC_TESTS if nm in FULL else ["σ=0.67", "switch", "drop", "passive"] + ATT_TESTS + ["passive_single"]
        g += [(("QC", nm, t), cfg(ov, t, sd)) for t in tests for sd in TUNE]
    g += [(("P0b", k, c), T.base_std(k, c, sd)) for k in ("flashflow", "ff1h") for c in ("σ=0.67", "switch", "drop") for sd in TUNE]
    res = run(g, jobs)
    ffs = T.bsum(res.get(("P0b", "flashflow", "σ=0.67"), []), "σ=0.67")
    ff1 = T.bsum(res.get(("P0b", "ff1h", "switch"), []), "switch")
    ffd = res.get(("P0b", "flashflow", "drop"), [])
    rows, att_rows, M = [], [], {}
    for nm, ov in V:
        R = {t: res.get(("QC", nm, t), []) for t in QC_TESTS + ["passive_single"]}
        s = T.osum(R["σ=0.67"], "σ=0.67")
        sw = T.osum(R["switch"], "switch")
        d = R["drop"]
        r = {"version": nm}
        dj = s["excess_j"][0] - ffs["excess_j"][0]
        r["static joint (%) vs FF24"] = f"{cell(s['excess_j'])} vs {ffs['excess_j'][0]:.2f} ({dj:+.2f} pp): {T.colour(dj, 0.3, 2.0)}"
        t_, tf = s.get("overloaded h3-4", (np.nan,))[0], ffs.get("overloaded h3-4", (np.nan,))[0]
        r["RTT > 25 s static (%)"] = f"{t_:.3f} vs {tf:.3f}: {'green' if t_ <= tf + 1e-9 else ('amber' if t_ <= 2 * tf + 1e-9 else 'red')}"
        dd = sw["excess_j"][0] - ff1["excess_j"][0]
        r["switching joint (%) vs FF hourly"] = f"{cell(sw['excess_j'])} vs {ff1['excess_j'][0]:.2f} ({dd:+.2f} pp): {'green' if dd < 0 else ('amber' if dd <= 1 else 'red')}"
        c5 = [T.rec_c5(np.asarray(o["excess"], float), W6 + STEP) for o in d]
        mx = max(c5) if c5 and all(np.isfinite(c5)) else np.nan
        r["recovery, 5 %-absolute (min): worst seed [seeds]"] = (f"{mx:.1f} [{sum(np.isfinite(c5))}/{len(c5)}]: " if np.isfinite(mx) else
                                                               f"never in {sum(~np.isfinite(c5))}/{len(c5)}: ") + (T.colour(mx, 20, 45) if np.isfinite(mx) else "red")
        r["recovery R-rel / R-abs (old)"] = T.rec_both(d, W6 + STEP, "excess").split("; 5 %")[0]
        oh, parts = T.overhead_pct(ov)
        r["overhead (%)"] = f"{oh:.3f}: {T.colour(oh, 0.3, 0.6)}"
        worst, wl = -1, ""
        for t in ATT_TESTS:
            rt, pk, txt = attack_ratio(R, t)
            att_rows.append({"version": nm, "attack": ATT_LABEL[t], "shares": txt, "ratio to fair share": f"{rt:.2f}",
                             "largest transient gain (10-min max ÷ fair)": f"{pk:.2f}" if np.isfinite(pk) else "–"})
            if np.isfinite(rt) and rt > worst:
                worst, wl = rt, ATT_LABEL[t]
        r["worst attack (× fair share)"] = f"{worst:.2f} ({wl}): {T.colour(worst, 2.0, 3.0)}"
        r["delay excess static (%)"] = cell(s.get("excess_d"))
        sd_ = T.osum(d, "drop")
        r["drop 30–60 joint / old (%)"] = f"{cell(sd_.get('excess_j'))} / {cell(sd_.get('excess'))}"
        if nm in FULL:
            lo = R.get("long12", [])
            if lo:
                r["12-h switching h9–12 joint (%)"] = cell(ms([100 * np.nanmean(o["excess_joint"][W6 + 9 * R1H:W6 + 12 * R1H]) for o in lo]))
        if nm == "A6s":
            fr, fra, ftxt = fp_rate(R["σ=0.67"] + R["switch"])
            r["own-traffic FP (static + switching)"] = ftxt
        rows.append(r)
        M[nm] = dict(greens=sum(str(v).endswith(": green") for v in r.values()), j=s["excess_j"][0], rec=mx,
                     rec_ok=bool(len(c5) > 0 and all(np.isfinite(c5)) and mx <= 20.0), dj=dj)
    df = pd.DataFrame(rows).fillna("")
    df["greens (of 6)"] = [M[r_["version"]]["greens"] for r_ in rows]
    adf = pd.DataFrame(att_rows)
    save("tab_quick_check", df); save("tab_quick_check_attacks", adf)
    fp = pd.DataFrame([{"version": "A6s", "run": c, "own-traffic false positives (measurement phase)": fp_rate(res.get(("QC", "A6s", c), []))[2]}
                       for c in ("σ=0.67", "switch", "σ=0")])
    save("tab_quick_check_fp", fp)
    ffc5 = T.rec_c5_cell(ffd, STEP)
    # selection (amendment 5)
    a6s_fp = fp_rate(res.get(("QC", "A6s", "σ=0.67"), []) + res.get(("QC", "A6s", "switch"), []))[0]
    el = [n for n in CANDS if M[n]["rec_ok"] and not (n == "A6s" and (not np.isfinite(a6s_fp) or a6s_fp > 1.0))]
    excl = {n: ("recovery" if not M[n]["rec_ok"] else "own-traffic FP > 1 %") for n in CANDS if n not in el}
    if el:
        best = sorted(el, key=lambda n: (-M[n]["greens"], M[n]["j"], M[n]["rec"]))[0]
        why = f"eligible {el} (excluded: {excl}); most greens, then static joint, then recovery"
        if best == "A6s" and "A6s−own" in el and M["A6s"]["greens"] == M["A6s−own"]["greens"] and \
                abs(M["A6s"]["j"] - M["A6s−own"]["j"]) <= 0.2 and abs(M["A6s"]["rec"] - M["A6s−own"]["rec"]) <= 3:
            best, why = "A6s−own", why + "; A6s and A6s−own tie within 0.2 pp and 3 min: the simpler A6s−own"
    else:
        near = [n for n in CANDS if M[n]["dj"] <= 1.0 and not (n == "A6s" and (not np.isfinite(a6s_fp) or a6s_fp > 1.0))]
        excl = {n: ("recovery > 20 min" + ("; own-traffic FP > 1 %" if n == "A6s" and (not np.isfinite(a6s_fp) or a6s_fp > 1.0) else "")) for n in CANDS}
        wr = {n: max([x for x in [T.rec_c5(np.asarray(o["excess"], float), W6 + STEP) for o in res.get(("QC", n, "drop"), [])]] or [np.inf])
              for n in near}
        wr = {n: (v if np.isfinite(v) else np.inf) for n, v in wr.items()}
        if near and min(wr.values()) < np.inf:
            best = min(near, key=lambda n: wr[n])
            why = f"no candidate recovers within 20 min in every seed (excluded: {excl}); shortest worst-seed recovery within 1 pp of FlashFlow: {best}"
        else:
            best, why = "DELAY-ONLY", f"no candidate eligible (excluded: {excl}) and none within 1 pp of FlashFlow recovers"
    spec = dict(V)[best]
    set_state(final4=best, final4_spec=spec, final4_why=why, qc_greens={k: v["greens"] for k, v in M.items()}, a6s_fp_pct=a6s_fp)
    txt = ["# QUICK CHECK (after the amendment; tuning seeds 1000–1002; central curve)\n", f"Rules: {RULES4['QC']}\n\n{RULES4['amendment']}\n\n"
           f"Selection: {RULES4['select5']}\n", md_table(df), f"\nFlashFlow (24 h) 5 %-absolute recovery on the same seeds: {ffc5}.\n",
           "\n## Attacks (the worst one scores the attack target)\n", md_table(adf), "\n## Own-traffic check, false positives (A6s)\n",
           md_table(fp), f"\nSelection: {why}.\n", f"**PROCEED WITH: {best}**\n",
           "\nThe first quick check (A6s and A6+a with the true total and a 1-period own-traffic check) is in QUICK_CHECK_V1.md; superseded.\n"]
    report("QUICK_CHECK", txt)


def final_ov():
    st = state()
    return dict(st["final4_spec"]) if st.get("final4_spec") else T.final_ov()


def install():
    """Point the Phase-B machinery at FINAL (this part) and its own attack and ablation lists."""
    T.final_ov = final_ov
    T.final_label = lambda: state().get("final4", "")
    B.fo = final_ov
    B.do = do_ov
    B.same = lambda: final_ov() == do_ov()
    B.CAPS = [("persistent", {"byz_strategy": "persistent"}), ("bait-and-switch", {"byz_strategy": "bait_switch"}),
              ("extreme β=0.2", {"byz_strategy": "extreme"}), ("extreme β=0.3", {"byz_strategy": "extreme", "beta_ch": 0.3})]
    B.games = games
    B.ablations = ablations
    B.ABL_SHORT[:] = ABL4 if final_ov().get("an_simple") else B.ABL_SHORT
    B.groups = groups
    B.f7, B.f8, B.f5 = f7, f8, f5
    B.ALL[:] = ["F1", "F1b", "F2", "F2b", "F4", "F7", "F8", "F3", "S", "F9", "F10"]
    B.GSHORT.update(GS4)


GAMES4 = [("drop φ=0.2", {"kind": "drop_fraction", "frac": 0.05, "phi": 0.2}), ("drop φ=0.5", {"kind": "drop_fraction", "frac": 0.05, "phi": 0.5}),
          ("selective DoS", {"kind": "selective_dos", "frac": 0.05}),
          ("favour-new f=0.5", {"kind": "favor_new", "frac": 0.05, "favor_f": 0.5}), ("favour-new f=0.8", {"kind": "favor_new", "frac": 0.05, "favor_f": 0.8}),
          ("favour probes a=0.8", favp(0.8)), ("favour probes a=0.95", favp(0.95)), ("favour probes a=0.99", favp(0.99)),
          ("favour tests", T.FAVT), ("favour tests + favour probes a=0.95 (single relay)", SINGLE),
          ("favour members a=0.5", ATT["fm0.5"]), ("favour members a=0.87", ATT["fm0.87"]),
          ("dishonest members (framing)", ("cap", CAPT["frame"])),
          ("geo spoof +50 ms", {"kind": "passive", "frac": 0.05, "geo_spoof_ms": 50.0}), ("baseline inflation +150 ms (first 2 h)", P.INFL),
          ("none, single relay (fair share)", PSINGLE), ("none (fair share)", T.PASSIVE)]
GS4 = {"favour tests": "tests", "favour tests + favour probes a=0.95 (single relay)": "tst+prb", "favour members a=0.5": "mem .5",
       "favour members a=0.87": "mem .87", "dishonest members (framing)": "frame", "none, single relay (fair share)": "none 1",
       "favour probes a=0.8": "prb .8", "favour probes a=0.95": "prb .95", "favour probes a=0.99": "prb .99", "none (fair share)": "none"}
ABL4 = ["final", "−tests", "−probe", "−own", "−leg", "−step", "−MoM", "−cover", "−log", "−cmte"]


def games():
    return list(GAMES4)


def ablations(ov):
    if not ov.get("an_simple"):
        return _abl3(ov)
    base = dict(ov)
    return [("final", ov),
            ("− speed tests (= DELAY-ONLY)", do_ov()),
            ("− probe check", dict(base, an_probe_check=False)),
            ("− own-traffic check", dict(base, an_ot_check=False)),
            ("− leg-only reading (whole probe path)", {k: v for k, v in base.items() if k != "pm_leg_only"}),
            ("− step limit (band)", dict({k: v for k, v in base.items() if k != "ref_clip"}, ref_theta_guard=20.0, ref_theta_middle=20.0)),
            ("− median-of-means (k = 1)", dict(base, mom_k=1)),
            ("− coverage", {k: v for k, v in base.items() if k != "cover_r"}),
            ("− logarithmic cost (delay loss, η = 10)", dict({k: v for k, v in base.items() if k not in ("loss", "logdelay")}, eta=10.0)),
            ("− committee-only probing (all relays probe)", dict(base, committee_size=20000))]


_abl3 = B.ablations


def g_adv(f, nm, a, sd):
    if isinstance(a, tuple):
        return T.ours(f, a, sd, logs=dict(B.CHK))
    return T.ours(f, ("adv", a), sd, logs=dict(B.CHK, implied_log_from=W6))


_groups3 = B.groups


def groups(tags):
    f = final_ov()
    g = _groups3([t for t in tags if t not in ("F7", "F8")])
    if "F7" in tags:
        for nm, a in games():
            g += [(("F7", nm), g_adv(f, nm, a, sd)) for sd in S5]
    if "F8" in tags:
        from . import eval as E
        from . import fix as X
        for n in (5, 20):
            mf = {"kind": "mirageflow", "frac": 0.05, "cluster_n": n}
            g += [(("F8", "final", n), T.ours(f, ("adv", mf), sd, logs=B.CHK)) for sd in S5]
            for b, extra in (("flashflow", [X.OWN]), ("sbws", [{"sbws": {"avg_days": 5.0}}, X.OWN])):
                g += [(("F8", b, n), F.build(r4.SC, E.base(R4H, latency=False), F.S067, {"adversary": mf}, *extra, seed=sd, scheme=b)) for sd in S5]
        for key, a in (("spread20", ATT["miragespread"]), ("combo24", ATT["combo24"]), ("combospread", ATT["combospread"]), ("combotests", TRIPLE),
                       ("combotestsspread", dict(TRIPLE, subnet="spread"))):
            g += [(("F8", "final", key), T.ours(f, ("adv", a), sd, logs=B.CHK)) for sd in S5]
        from . import eval as E
        from . import fix as X
        # baselines against combined attacks: scanner inflation fixed (key scanner_infl; the earlier combo24 baseline rows had none),
        # FlashFlow hourly added, and the three-way attack (user, 2026-11-29; runs in final4_d, same configs)
        from . import final4_d as Dm
        for b in ("flashflow", "ff1h", "sbws"):
            g += [(("F8", b, "combo24"), Dm.bl(b, dict(T.COMBO, scanner_infl=True), sd)) for sd in S5]
            g += [(("F8", b, "combotests"), Dm.bl(b, dict(TRIPLE, scanner_infl=True), sd)) for sd in S5]
        g += [(("F8", "ff1h", 20), Dm.bl("ff1h", Dm.MF20, sd)) for sd in S5]
    return g


def f7(res):
    rows = []
    pas, pss = res.get(("F7", "none (fair share)"), []), res.get(("F7", "none, single relay (fair share)"), [])
    pm, pe = T.att_shares(pas)
    sm, se = T.att_shares(pss)
    for nm, a in games():
        os_ = res.get(("F7", nm), [])
        if not os_:
            rows.append({"attack": nm, "middle share (%)": "missing"})
            continue
        if isinstance(a, tuple):
            sh = ms([F.share(o, slice(W6 + R1H, None)) for o in os_])
            cap = F.cap_of(os_)
            rows.append({"attack": nm, "window": "hours 7–12", "middle share (%)": f"accomplices {cell(sh)}", "exit share (%)": "",
                         "max ratio to fair share": f"{sh[0] / cap:.2f}", "largest transient gain": "–",
                         "excess, joint (%)": cell(ms([100 * float(np.nanmean(o["excess_joint"][W6 + R1H:])) for o in os_])),
                         "attacker capacity (%)": f"{cap:.2f}"})
            continue
        single = bool(a.get("single_relay"))
        fm, fe = (sm, se) if single else (pm, pe)
        sl = slice(2 * R1H, None) if nm.startswith("baseline inflation") else slice(W6, None)
        m, e = T.att_shares(os_, sl)
        rows.append({"attack": nm, "window": "hours 2–8" if nm.startswith("baseline inflation") else "hours 6–8",
                     "middle share (%)": cell(m), "exit share (%)": cell(e), "max ratio to fair share": f"{_rt(m[0], e[0], fm[0], fe[0]):.2f}",
                     "largest transient gain": f"{peak_ratio(os_, fm[0], fe[0]):.2f}",
                     "excess, joint (%)": cell(ms([100 * float(np.nanmean(o["excess_joint"][sl])) for o in os_])),
                     "attacker capacity (%)": f"{F.cap_of(os_):.2f}"})
    return pd.DataFrame(rows).fillna("")


def f8(res):
    rows = []
    for key, lab in ((5, "MirageFlow n=5"), (20, "MirageFlow n=20, one /24"), ("spread20", "MirageFlow n=20, distinct /24s"),
                     ("combo24", "MirageFlow n=20 + favour probes a=0.95, one /24"), ("combospread", "MirageFlow n=20 + favour probes a=0.95, distinct /24s"),
                     ("combotests", TRIPLE_LABEL), ("combotestsspread", TRIPLE_LABEL + ", distinct /24s")):
        for k, nm in (("final", "Ours (FINAL)"), ("flashflow", "FlashFlow (24 h), own guards"), ("ff1h", "FlashFlow (hourly), own guards"),
                      ("sbws", "Tor (sbws, 5-day), own guards")):
            os_ = res.get(("F8", k, key), [])
            if not os_:
                continue
            sl = slice(W6 if k == "final" else 3 * R1H, None)
            m, e = T.att_shares(os_, sl)
            rows.append({"attack": lab, "scheme": nm, "attacker share (%)": cell(ms([F.share(o, sl) for o in os_])),
                         "middle / exit (%)": f"{cell(m)} / {cell(e)}", "attacker capacity (%)": f"{F.cap_of(os_):.2f}"})
    return pd.DataFrame(rows)


def f5(res):
    rows = []
    for c, ko, kb in (("σ=0.67", ("F1", "final", "σ=0.67"), "F1b"), ("switch", ("F2", "final", "switch"), "F2b"), ("drop", ("F2", "final", "drop"), "F2b")):
        o_ = res.get(ko, [])
        for k in ("flashflow", "vanilla"):
            b_ = res.get((kb, k, c), [])
            r = {"condition": c, "vs": B.NAMES[k]}
            for q in (0.5, 0.9, 0.99):
                (mo, so), po = B.lat_p(o_, q)
                (mb, sb), pb = B.lat_p(b_, q)
                dd, p = r4.paired(po, pb)
                r[f"p{int(q * 100)} Ours / other (s)"] = f"{mo:.3f} ± {so:.3f} / {mb:.3f} ± {sb:.3f}"
                r[f"p{int(q * 100)} diff"] = f"{1000 * dd:+.1f} ms, p = {p:.3f}"
            so_, sb_ = r3.rtt_summary(o_), r3.rtt_summary(b_)
            dd, p = r4.paired(so_.get("_over h3-4", {}), sb_.get("_over h3-4", {}))
            r["RTT > 25 s Ours / other (%)"] = f"{cell(so_.get('overloaded h3-4'), 3)} / {cell(sb_.get('overloaded h3-4'), 3)}"
            r["> 25 s diff"] = f"{dd:+.3f} pp, p = {p:.3f}"
            rows.append(r)
    return pd.DataFrame(rows)


def select4(jobs=None):
    st = state()
    install()
    fo = final_ov()
    set_state(final=fo, final_label=st.get("final4"), final_why=f"Step 2: {st.get('final4_why')}", delay_only=do_ov(), final_is_delay_only=(fo == do_ov()))
    msg = ["# SELECTION (final round, part 2)\n", f"Rule: {RULES4['select5']}\n", f"Quick-check greens: {st.get('qc_greens')}\n",
           f"**FINAL = {st.get('final4')}** — {st.get('final4_why')}\n", f"`{fo}`\n", f"DELAY-ONLY = `{do_ov()}`\n",
           "\nEarlier selection (A4 + synchronised A5 cap; infeasible) is superseded; its Phase-B runs are kept as the fallback.\n"]
    open(os.path.join(OUT, "SELECTION.md"), "w").write("\n".join(msg) + "\n")
    print("\n".join(msg), flush=True)


def c1(jobs):
    install()
    B.run_tags(["F1", "F2", "F1b", "F2b"], jobs)


def ck(jobs):
    install()
    B.ck3(jobs)


def c2(jobs):
    install()
    B.run_tags(["F4", "F7", "F8"], jobs)


def rp60_ov():
    return dict(final_ov(), ref_period=6, w=6, mom_k=3)


def rp60_groups():
    return [(("RP60", c), T.tcfg(rp60_ov(), c, sd)) for c in ("σ=0.67", "drop") for sd in S3]


def c3(jobs):
    install()
    B.run_tags(["F3", "S", "F9", "F10"], jobs)
    T.run(rp60_groups(), jobs)


def c4(jobs):
    """After C3 (user, 2026-11-29): the F8 three-way cell (MirageFlow n = 20 + favour probes a = 0.95 + favour tests), 5 seeds; every
    other F8 cell is cached."""
    install()
    B.run_tags(["F8"], jobs)


DEVIATIONS = [
    "C1 stopped at 20/40 runs when the disk filled (ENOSPC, 2026-11-29 18:21); snapshots deleted by the user; restarted from the cache "
    "(finished runs reused). The restart chain dropped the QC _V1 copy step (it would have overwritten the V1 files).",
    "The first quick check (QC, V1) crashed in its report on a zero fair share and wrote no tables; QUICK_CHECK.md's pointer to "
    "QUICK_CHECK_V1.md has no file behind it.",
    "CK scored recovery with the pre-amendment R-rel rule (33.0 min, amber); rescored with the registered 5 %-absolute rule (mean 18.8, "
    "worst 20.0 min, green) at the user's instruction; PILOT_REPORT.md corrected with a note, log_CK.txt left as the record.",
    "The first Breport crashed in fig_capture (5 hard-coded labels, 4 strategies); labels now follow CAPS.",
    "F8 'MirageFlow + favour probes' baseline rows (FlashFlow, sbws) had no scanner inflation (measured.py applied it only to the plain "
    "MirageFlow kind): FlashFlow showed 4.86 % instead of ~50 %. Fixed behind the opt-in key scanner_infl and rerun; FlashFlow hourly added.",
    "MirageFlow placement (one /24 vs distinct /24s) is recorded but read by nothing in FINAL: the runs are bit-identical and reported once.",
    "Added after the campaign had started (user): the three-way attack (C4), the Douceur-style options group24 / synctest (D), synctest-r "
    "(DR), synctest-rf (DF), synctest-cc and the CHOICE rule, and the simplification rule (S); each registered in choices.json before its runs.",
    "Retest cap (hot-relay retests cannot raise ĉ above the last synchronised value) added by Claude to the synchronised options so "
    "retests do not reopen the attack; written into D_options before the runs.",
    "Metric correction for the synchronised options (window round left out; literal figures alongside) approved by the user AFTER seeing "
    "the synctest result (DR_metric).",
    "synctest-r missed its pre-registered adopt rule only on recovery (21.0 vs 19.0 min worst seed, limit +1 min). The later CHOICE rule "
    "(set by the user after seeing that result) allows +2 min; under CHOICE no synchronised candidate qualified anyway (synctest-r was not "
    "a CHOICE candidate; synctest-rf failed static by +1.03 pp and recovery by 17 min; synctest-cc failed by +73 pp).",
    "Tester assignment for the feasible window changed before registration: a weight-proportional draw left about half the testers "
    "over-subscribed (honest median ĉ/c = 0.71 in a smoke run); registered with assignment in proportion to remaining capacity.",
    "The DF/S chain was stopped mid-way to insert synctest-cc and the CHOICE rule; its S ablations had already run (23:20–23:28) on FINAL-v1, "
    "which is the configuration the CHOICE rule then selected, so they were reused (identical cache keys; S rule registered at a563739).",
    "synctest-cc's capped credit (ĉ ≤ s/(1 − r)) underestimates every honest relay above utilisation r: static excess 74.8 % (r = 0.5). "
    "This is the specified formula, not a bug; reported as evaluated and rejected.",
    "DESIGN.md Part 4 describes FINAL-v1 (daily staggered committee tests) because no synchronised candidate qualified; the synchronised "
    "window is described as the evaluated defence.",
    "fig_gaming redrawn as each attack's ratio to its own fair share (the old bars compared single-relay and framing attacks with the "
    "5-relay passive line).",
    "Shadow-derived numbers in main.tex (Spearman, AUC, T3, S3) were not rerun tonight.",
    "The partial combination 'probes + tests' is now measured on the attacker's relays (1.91×) beside the earlier single-relay proxy (1.46×).",
]


MARKERS = [
    # (main.tex line, marker as it stands, new value, changed sentence or note; source)
    (501, r"\prelim{2} points of the best central system (static)", "0.45 points", "…within 0.5 points of the best central measurement system on a static network (1.88 % vs FlashFlow 1.43 %)…", "tab_headline"),
    (502, r"\prelim{2.5}× better under hourly capacity changes", "1.7×", "…is 1.7× better under hourly capacity changes (11.96 % vs 20.68 % for FlashFlow hourly)…", "tab_headline"),
    (503, r"recovers … in \prelim{15} minutes", "19 minutes (mean 18.8, worst seed 20)", "…recovers from the loss of a quarter of the capacity in about 19 minutes…", "tab_headline (5 %-absolute rule)"),
    (978, r"$\thc=$\prelim{0.25} (capacity limit)", "— (no cap in FINAL)", "Remove the capacity-limit subsection; FINAL uses a daily staggered capacity test (anchored ĉ = s + ŷ) and continuous hot-relay probes instead (DESIGN.md Part 4).", "CHOICE_REPORT.md"),
    (982, r"\todo{keep this subsection only if … adopts the cap}", "resolved: cap not adopted", "Delete the subsection.", "CHOICE_REPORT.md"),
    (1215, r"\prelim{0.8} … twice its fair share from \prelim{0.85}", "no threshold: ≤ 1.15× at every catch rate", "A relay that serves recognised probes first stays within 1.15× of its fair share at catch rates 0.8–0.99 (1.04×, 1.15×, 1.15×).", "tab_f7_gaming"),
    (1237, r"\todo{Keep Prop. cap only if the cap is adopted…}", "resolved: drop the proposition", "State the capacity-test bound instead: a relay serving tests first reads its whole capacity and keeps ŷ (measured: probes + tests on the attacker's relays 1.91×).", "tab_dr_attacks"),
    (1333, r"\todo{All \prelim{blue} numbers are from rounds 5–6…}", "resolved", "All numbers below are from the final round (report seeds 3000–3009); remove the note.", "—"),
    (1390, "Table 1, static σ = 0.67: 3.1 / 1.43 / 1.40 / 4.37 / 33.2 / 58.4 %", "1.88 / 1.43 / 1.40 / 4.37 / 33.2 / 58.4 %", "", "tab_headline"),
    (1391, "Table 1, circuits > 25 s: 0.00 / 0.12 / 0.07 / 0.19 / 64.4 / 81.0 %", "0.002 / 0.12 / 0.07 / 0.19 / 64.4 / 81.0 %", "", "tab_headline"),
    (1392, "Table 1, hourly changes: 8.1 / 23.8 / 20.7 / 67.3 / 82.5 / 88.7 %", "11.96 / 23.8 / 20.7 / 67.3 / 82.5 / 88.7 %", "", "tab_headline"),
    (1393, "Table 1, 30–60 min after a drop: 1.6 / 47.6 / 35.5 / 58.6 / 34.8 / 46.1 %", "2.04 / 47.6 / 35.5 / 58.6 / 34.8 / 46.1 % (old metric; joint 11.95 / 62.1 / 48.9 / 91.3 / 62.5 / 76.7 %)", "", "tab_headline"),
    (1394, "Table 1, recovery: 15 min / none / none / 35 / 23 / 23 min", "19 min (5 %-absolute: <5 % for good; mean 18.8, worst 20) / never / 138 min / never / never / never", "Recovery row now uses the registered 5 %-absolute rule; R-rel / R-abs in the appendix.", "tab_headline"),
    (1395, "Table 1, MirageFlow attacker share: 4.6 / 50.5 / – / – / 46.2 / –", "5.45 / 50.5 / 50.8 / – / 46.2 / –", "", "tab_headline, tab_f8"),
    (1409, r"static excess \prelim{3.1\%}", "1.88 %", "", "tab_headline"),
    (1410, r"\prelim{1.4\%} for FlashFlow", "1.43 %", "", "tab_headline"),
    (1412, r"Tor's weights \prelim{58\%}", "58 %", "", "tab_headline"),
    (1414, r"PeerFlow \prelim{1.10\%} at σ = 0", "1.10 %", "", "tab_f1_efficiency"),
    (1423, r"\prelim{0.00\%} circuits > 25 s", "0.002 %", "", "tab_headline"),
    (1424, r"\prelim{0.12\%} for FlashFlow", "0.12 %", "", "tab_headline"),
    (1425, r"p90 within \prelim{10 ms} of FlashFlow's", "10 ms lower (0.283 vs 0.293 s)", "…and the 90th-percentile round trip is 10 ms lower than FlashFlow's.", "tab_f5_rtt"),
    (1440, r"hourly changes \prelim{8.1\%} vs \prelim{20.7\%}", "11.96 % vs 20.68 %", "", "tab_headline"),
    (1441, r"\prelim{23.8\%} daily", "23.80 %", "", "tab_headline"),
    (1445, r"recovers in \prelim{15} minutes, \prelim{1.6\%} at 30–60 min", "19 minutes (5 %-absolute, every seed; worst 20), 2.04 %", "…our routing recovers in under 20 minutes in every seed, to 2.0 % excess 30–60 minutes after the drop…", "tab_headline"),
    (1457, r"long runs \prelim{7.3\%} to \prelim{11.4\%}", "10.9 % (0–3 h) to 21.0 % (9–12 h)", "Over twelve hours of hourly changes, our excess rises from 10.9 % to 21.0 % given guard load, while FlashFlow's rises to 48 % (daily) and 28 % (hourly).", "tab_f3_12h (old metric, 5 seeds)"),
    (1458, r"FlashFlow \prelim{48\%}", "48.4 % (daily), 28.3 % (hourly)", "", "tab_f3_12h"),
    (1473, r"accomplices \prelim{9.9\%} capacity, \prelim{10.3\%} of choices", "9.94 % capacity, 9.92 % of choices (extreme updates, β = 0.2); 10.01 % (persistent)", "", "tab_f4_capture (10 seeds)"),
    (1477, r"drops a fifth of circuits → \prelim{1.4\%} of choices", "0.33 % of middle choices", "", "tab_f7_gaming"),
    (1478, r"kills circuits without an accomplice → \prelim{0\%} of exit choices", "0.00 %", "", "tab_f7_gaming (selective DoS)"),
    (1480, r"favours young circuits up to \prelim{80\%}", "80 % → 0.62× its fair share (below it)", "A relay that favours young circuits for up to 80 % of exchanges falls below its fair share (0.62×), and one that inflates its baseline early stays at it (0.98×).", "tab_f7_gaming"),
    (1485, r"scanner-based \prelim{46–51\%}", "46–51 %", "", "tab_f8"),
    (1486, r"ours \prelim{4.6\%}", "5.45 % (1.13× its fair share)", "", "tab_f8"),
    (1490, r"probes: \prelim{0.8}, \prelim{0.85}, \prelim{40\%} at \prelim{0.95}", "≤ 1.15× at 0.8–0.99; 5.64 % of middle choices at 0.95", "A relay that serves recognised probes first gains at most 15 % at catch rates 0.8–0.99 (5.6 % of middle choices at 0.95 vs 4.9 % fair).", "tab_f7_gaming"),
    (1491, r"\prelim{40\%} of middle choices at \prelim{0.95} (continues 1490)", "5.64 %", "See line 1490.", "tab_f7_gaming"),
    (1492, r"\todo{round-6 Q3 result} (with the capacity limit)", "resolved: no capacity limit", "Replace with the combined-attack limitation: co-resident relays that recognise probes and tests reach 12.6× (scanner-based systems 9.5–10.3×; a synchronised window would cut it to 2.3× at +1.0 pp static cost).", "paper_numbers (limitation), CHOICE_REPORT.md"),
    (1499, r"\todo{numbers from round 6, F9}", "filled", "Use tab_f9_ablation and tab_s_ablation (3 seeds).", "tab_f9_ablation, tab_s_ablation"),
    (1506, "ablation: nothing 3.1 % / 15 min", "1.87 % / 18 min (5 %-abs, mean)", "", "tab_f9_ablation"),
    (1507, "reading only the probed relay: – / none", "1.98 % / 57 min", "", "tab_f9_ablation"),
    (1508, "coordinate cap: 370 % / –", "5.63 % / never (switching 17.6 %)", "", "tab_s_ablation"),
    (1509, "step limit: todo", "1.88 % / 18 min (no measurable honest effect)", "", "tab_f9_ablation"),
    (1510, "averaging within a member: todo", "1.48 % / 22 min (better static, slower recovery)", "", "tab_f9_ablation, tab_s_ablation"),
    (1511, "coverage: todo", "3.70 % / 32 min", "", "tab_f9_ablation"),
    (1512, "logarithmic cost: todo", "8.34 % / 34 min", "", "tab_f9_ablation"),
    (1513, "capacity limit: todo", "→ replace the row by 'daily capacity test': 9.33 % / 24 min; and 'probe check': 9.06 % / never", "", "tab_f9_ablation"),
    (1522, r"\prelim{370\%} … \todo{Describe the remaining rows.}", "5.6 %; rows described", "…removing the coordinate cap lets overloaded relays build their queue into their own baseline (5.6 % static, no recovery). Without the capacity test, static excess rises to 9.3 %; without the probe check the network never recovers from a drop; reading the whole path triples recovery time; coverage and the logarithmic cost each cost 2–6 points; the step limit has no measurable honest cost.", "tab_rules"),
    (1530, r"regret bound \todo{numbers}", "bias term 0.77–2.18 of bounds 1.07–10.3 per update", "…the measurement-error term dominates the bound (e.g. static middle: KL 0.36, step 0.0002, bias 1.77 of 2.12; regret 1.68); no interval exceeds it.", "tab_a1_regret"),
    (1533, r"Ψ within \todo{x}\% of its minimum", "0.29 %", "", "tab_a1_equilibrium_gap"),
    (1535, r"coefficient of variation \todo{x}", "0.14", "", "tab_a1_equilibrium_gap"),
    (1539, r"warm-up \prelim{2–3} hours", "2.2 h (σ = 0), 3.1 h (σ = 0.67)", "", "tab_c7_coldstart"),
    (1542, r"1,500 / 3,000 relays: \prelim{1.3\%} / \prelim{1.2\%}", "1.88 % / 1.76 % (FlashFlow 1.42 / 1.41 %); recovery 19–20 min", "", "tab_f10_scaling (3 seeds)"),
    (1543, r"\todo{rerun with the calibrated queue model}", "resolved (central Shadow curve)", "Remove the todo.", "tab_f10_scaling"),
    (1582, r"Spearman \prelim{0.43} / \prelim{0.40}", "not rerun (Shadow)", "", "—"),
    (1583, r"\prelim{0.40} (continues 1582)", "not rerun (Shadow)", "", "—"),
    (1584, r"\todo{Confirmation runs (T3).}", "not run tonight", "", "—"),
    (1592, r"AUC \prelim{0.94} / \prelim{0.80}", "not rerun (Shadow)", "", "—"),
    (1593, r"AUC \prelim{0.80} (continues 1592)", "not rerun (Shadow)", "", "—"),
    (1595, r"\todo{T3: catch rate …}", "not run tonight", "", "—"),
    (1599, r"\todo{S3: Ours against Tor's weights on three networks…}", "not run tonight", "", "—"),
    (1605, r"probes \prelim{0.19\%}", "0.188 %", "", "tab_a4_costs"),
    (1611, r"agreement \prelim{41} KB/s, \prelim{5} s", "41.2 KB/s, 4.9 s", "", "tab_a4_costs"),
    (1619, r"\todo{Analytic speed-test traffic, if the cap is adopted.}", "0.033 % of relay-carried bytes", "Speed tests: each relay is tested once a day for 30 s by ~15 circuits under its normal load: 0.033 % of relay-carried bytes (12 % of relays have more than 16.5 MB/s spare at ρ = 0.5).", "tab_a4_costs"),
    (1908, r"$\thc$ capacity limit \prelim{0.25}", "row replaced", "Replace by: daily capacity test & once per 24 h, staggered & ĉ = spare + predicted load.", "DESIGN.md Part 4"),
]


RULE_ROWS = [
    # (rule in FINAL, threat it stops, source table, row name)
    ("Bounded no-regret step on shared lists (step limit e^±0.25 per period)", "a coalition or a bad period moving the shared lists far in one update", "f9", "− step limit (band)"),
    ("Daily capacity test, staggered and unannounced (anchored reading ĉ)", "relays that look idle to probes (favouring probes) or inflate their measured weight", "f9", "− speed tests (= DELAY-ONLY)"),
    ("Continuous hot-relay probes (probe check)", "relays that become overloaded between capacity tests (drops, switching)", "f9", "− probe check"),
    ("Reading only the probed leg (path minimum)", "delay on other hops attributed to the probed relay", "f9", "− leg-only reading (whole probe path)"),
    ("Coordinate cap on the probe baseline", "a relay overloaded from its first readings building its queue into its own baseline", "s", "− coordinate cap on the probe baseline"),
    ("Median-of-means within a member (k = 8)", "single noisy or outlying probe readings", "s", "− median-of-means (k = 1)"),
    ("Coverage: every relay read by ≥ 15 members; under-read relays keep their share", "shares set by too few (possibly dishonest) readers", "s", "− coverage"),
    ("Separate share floor", "share collapse of relays that were read too rarely", "s", "− separate floor (merged into keep-share)"),
    ("Logarithmic cost (utilisation loss)", "mis-scaled delay losses that over-react to queueing", "f9", "− logarithmic cost (delay loss, η = 10)"),
    ("Committee-only probing (100 seats)", "probe volume and recognisable probers", "f9", "− committee-only probing (all relays probe)"),
]


def rules_table():
    """tab_rules.csv + a LaTeX table appended to paper_tables.tex: rule in FINAL → threat → measured effect of removing it."""
    f9 = pd.read_csv(os.path.join(OUT, "tab_f9_ablation.csv")).fillna("")
    sa = pd.read_csv(os.path.join(OUT, "tab_s_ablation.csv")).fillna("") if os.path.exists(os.path.join(OUT, "tab_s_ablation.csv")) else None
    fin = f9[f9["arm"] == "final"].iloc[0]
    base = _num(fin["static joint (%)"])

    def rec5(x):
        x = str(x)
        return x.split("5 %-abs")[-1].strip() if "5 %-abs" in x else x
    rows = []
    for rule, threat, src, nm in RULE_ROWS:
        if src == "s" and sa is not None and (sa["version"] == nm).any():
            r = sa[sa["version"] == nm].iloc[0]
            eff = (f"static {r['static σ=0.67 joint (%)']}, switching {r['switching joint (%)']}, recovery {str(r['recovery worst seed (min) [per seed]']).split(' [')[0]}, "
                   f"three-way {r['three-way (× fair)']}, favour probes {r['favour probes a=0.99 (× fair)']}")
        elif (f9["arm"] == nm).any():
            r = f9[f9["arm"] == nm].iloc[0]
            eff = f"static {r['static joint (%)']} ({_num(r['static joint (%)']) - base:+.2f} pp), drop recovery (5 %-abs) {rec5(r['recovery old (min) [seeds]'])}"
        else:
            eff = "not ablated"
        rows.append({"rule in FINAL": rule, "threat it stops": threat, "measured effect of removing it (3 seeds)": eff.replace("inf (+inf)", "never")})
    rows.append({"rule in FINAL": "(evaluated, not in FINAL) synchronised daily window (synctest-rf: two half-rounds, k = 7, reservation r = 0.25)",
                 "threat it stops": "co-resident relays that recognise probes and tests (three-way attack)",
                 "measured effect of removing it (3 seeds)": "FINAL without it: three-way 12.6×; with it 2.3×, but static +1.0 pp and recovery +17 min (CHOICE_REPORT.md)"})
    df = pd.DataFrame(rows)
    save("tab_rules", df)
    esc = lambda x: str(x).replace("e^±0.25", r"$e^{\pm0.25}$").replace("%", r"\%").replace("×", r"$\times$").replace("≥", r"$\geq$").replace("±", r"$\pm$").replace("−", "--").replace("ĉ", r"$\hat c$").replace("σ", r"$\sigma$").replace("_", r"\_")
    tex = ["", "% tab_rules (generated by final4.rules_table)", r"\begin{table*}[t]", r"\caption{Each rule in FINAL, the threat it stops, and the measured effect of removing it (F9 and the simplification ablations, 3 report seeds).}",
           r"\label{tab:rules}", r"\footnotesize", r"\begin{tabular}{p{0.28\textwidth}p{0.28\textwidth}p{0.38\textwidth}}", r"\toprule",
           r"Rule & Threat it stops & Effect of removing it\\", r"\midrule"]
    tex += [f"{esc(r['rule in FINAL'])} & {esc(r['threat it stops'])} & {esc(r['measured effect of removing it (3 seeds)'])}\\\\" for r in rows]
    tex += [r"\bottomrule", r"\end{tabular}", r"\end{table*}", ""]
    with open(os.path.join(OUT, "paper_tables.tex"), "a") as fh:
        fh.write("\n".join(tex))
    return df


def a4_window():
    """A4: the evaluated synchronised window's cost (not in FINAL), beside FINAL's probes / tests / agreement / client bytes."""
    pth = os.path.join(OUT, "tab_a4_costs.csv")
    if not os.path.exists(pth):
        return
    df = pd.read_csv(pth)
    df = df[~df["quantity"].astype(str).str.startswith("evaluated window")]
    thr = "–"
    cp = os.path.join(OUT, "tab_choice.csv")
    if os.path.exists(cp):
        tc = pd.read_csv(cp)
        r = tc[tc["candidate"].astype(str).str.startswith("synctest-rf")]
        if len(r):
            thr = str(r.iloc[0]["user throughput in window ÷ outside"])
    add = [("evaluated window (synctest-rf, not in FINAL): users' capacity-time lost (%)", f"{100 * 0.75 * 10 / 86400:.4f} (users keep r = 25 % for 10 s/day)"),
           ("evaluated window (synctest-rf): users' carried traffic in the window round ÷ outside", thr),
           ("evaluated window (synctest-rf): test traffic share of relay-carried bytes (%)", f"{2 * 0.75 * 10 / (0.5 * 86400) * 100:.4f}"),
           ("FINAL: user-visible window cost", "none (FINAL's capacity tests are staggered, under normal load)")]
    df = pd.concat([df, pd.DataFrame(add, columns=["quantity", "value"])], ignore_index=True)
    save("tab_a4_costs", df)


def creport(jobs):
    install()
    B.breport(jobs)
    a4_window()
    paper_numbers()
    rules_table()
    with open(os.path.join(OUT, "CAMPAIGN_REPORT.md"), "a") as fh:
        fh.write("\n\n## Deviations and post-hoc decisions (final round, part 2)\n\n" + "\n".join(f"{i + 1}. {d}" for i, d in enumerate(DEVIATIONS)) + "\n")
        for nm in ("D_REPORT", "DR_REPORT", "DF_REPORT", "CHOICE_REPORT", "S_REPORT"):
            pth = os.path.join(OUT, nm + ".md")
            if os.path.exists(pth):
                fh.write("\n\n" + open(pth).read())


def _num(c):
    try:
        return float(str(c).split("±")[0].strip())
    except ValueError:
        return np.nan


COMBINED_F7 = ["favour tests + favour probes a=0.95 (single relay)"]
COMBINED_F8 = ["MirageFlow n=20 + favour probes a=0.95, one /24", "MirageFlow n=20 + favour probes a=0.95, distinct /24s", TRIPLE_LABEL]
NOT_ATTACKS = ["none (fair share)", "none, single relay (fair share)"]
SH_COL, CAP_COL = "accomplices' share (%)", "accomplices' capacity (%)"
SUBNET_NOTE = "identical in one /24 or across /24s, since nothing groups by subnet"


def _merge_subnet(rows, one, spread, label):
    """One /24 vs distinct /24s: the placement is recorded but no mechanism reads it (checked 2026-11-29: bit-identical in every seed).
    Report one row when both cells match; keep both if they ever differ."""
    a = [r for r in rows if r["attack"] == one]
    b = [r for r in rows if r["attack"] == spread]
    if a and b and {k: v for k, v in a[0].items() if k != "attack"} == {k: v for k, v in b[0].items() if k != "attack"}:
        m = dict(a[0], attack=f"{label} ({SUBNET_NOTE})")
        return [m if r["attack"] == one else r for r in rows if r["attack"] != spread]
    return rows


def paper_numbers():
    """paper_numbers.md (user, 2026-11-29): headline combined attack = co-resident relays (MirageFlow n = 20) that recognise probes
    (a = 0.95) and tests, as a stated limitation with its measured value; the two partial combinations beside it; then every
    single-capability attack. Built from the report's CSVs (tab_f7_gaming, tab_f8_mirageflow, tab_f4_capture)."""
    rd = lambda n: pd.read_csv(os.path.join(OUT, n + ".csv")).fillna("")
    t7, t8, t4 = rd("tab_f7_gaming"), rd("tab_f8_mirageflow"), rd("tab_f4_capture")
    pas = t7[t7["attack"] == "none (fair share)"].iloc[0]
    pm, pe = _num(pas["middle share (%)"]), _num(pas["exit share (%)"])

    def f8_ratio(r):
        m, e = (_num(x) for x in str(r["middle / exit (%)"]).split(" / "))
        return max(m / pm if pm > 0 else np.nan, e / pe if pe > 0 else np.nan)

    f8o = t8[t8["scheme"] == "Ours (FINAL)"]
    caps = {TRIPLE_LABEL: "co-resident relays (MirageFlow n = 20) + probe recognition (a = 0.95) + test recognition"}
    comb = [{"attack": r["attack"], "capabilities": caps.get(r["attack"], "co-resident relays (MirageFlow n = 20) + probe recognition (a = 0.95)"),
             "seeds": 5, "middle / exit share (%)": r["middle / exit (%)"], "ratio to fair share": f"{f8_ratio(r):.2f}"}
            for _, r in f8o[f8o["attack"].isin(COMBINED_F8)].iterrows()]
    comb += [{"attack": r["attack"], "capabilities": "probe (a = 0.95) + test recognition, one relay (vs a single passive relay)", "seeds": 5,
              "middle / exit share (%)": f"{r['middle share (%)']} / {r['exit share (%)']}", "ratio to fair share": r["max ratio to fair share"]}
             for _, r in t7[t7["attack"].isin(COMBINED_F7)].iterrows()]
    rp_ = os.path.join(OUT, "tab_dr_attacks.csv")
    if os.path.exists(rp_):
        tr_ = pd.read_csv(rp_).fillna("")
        row_ = tr_[tr_["attack"].astype(str).str.startswith("probes + tests")]
        if len(row_) and str(row_.iloc[0].get("FINAL", "")):
            comb.insert(len(comb) - len(COMBINED_F7), {"attack": "favour probes a=0.95 + favour tests (the attacker's relays, 5 % of capacity)",
                         "capabilities": "probe (a = 0.95) + test recognition, no co-residence", "seeds": 5, "middle / exit share (%)": "see DR_REPORT.md",
                         "ratio to fair share": str(row_.iloc[0]["FINAL"]).rstrip("×")})
    comb = _merge_subnet(comb, COMBINED_F8[0], COMBINED_F8[1], "MirageFlow n=20 + favour probes a=0.95")
    head = next((r for r in comb if r["attack"] == TRIPLE_LABEL), None)
    partial = [r for r in comb if r is not head]
    rk = "ratio to fair share (accomplices: share ÷ capacity)"
    single = [{"attack": r["attack"], "table": "F7", "middle / exit share (%)": f"{r['middle share (%)']} / {r['exit share (%)']}".strip(" /"),
               rk: r["max ratio to fair share"]} for _, r in t7[~t7["attack"].isin(COMBINED_F7 + NOT_ATTACKS)].iterrows()]
    single += [{"attack": r["attack"], "table": "F8", "middle / exit share (%)": r["middle / exit (%)"], rk: f"{f8_ratio(r):.2f}"}
               for _, r in f8o[~f8o["attack"].isin(COMBINED_F8)].iterrows()]
    single = _merge_subnet(single, "MirageFlow n=20, one /24", "MirageFlow n=20, distinct /24s", "MirageFlow n=20")
    for _, r in t4.iterrows():
        sh, cap = _num(r[SH_COL]), _num(r[CAP_COL])
        single.append({"attack": f"capture: {r['strategy']}", "table": "F4",
                       "middle / exit share (%)": f"accomplices {r[SH_COL]} (capacity {r[CAP_COL]})",
                       rk: f"{sh / cap:.2f}" if cap > 0 else "–"})
    sw = max(single, key=lambda r: _num(r[rk])) if single else None
    if head:
        lim = (f"Our worst measured attack combines three capabilities: **co-resident relays (MirageFlow n = 20) that recognise both "
               f"probes (a = 0.95) and tests** reach **{head['ratio to fair share']}× their fair share** (middle / exit "
               f"{head['middle / exit share (%)']} %; fair share {pm:.2f} / {pe:.2f} %; 5 seeds). We state this as a limitation. "
               "Each partial combination gains less (table below), and the worst single capability reaches "
               f"{sw[rk]}× ({sw['attack']}).\n")
    else:
        lim = ("**The three-way combination (co-resident relays that recognise probes and tests) has not been run yet**; the partial "
               "combinations are below.\n")
    txt = ["# paper_numbers (FINAL = A6s−own; report seeds; generated by final4 report)\n",
           "## Stated limitation: combined attack\n", lim,
           md_table(pd.DataFrame(([dict(head, role="headline")] if head else []) + [dict(r, role="partial combination") for r in partial])),
           "\n## Every single-capability attack (same runs)\n",
           "Ratio: max over middle/exit of the attacker's share ÷ the passive (fair) share over the same window; single relay vs a single "
           "passive relay; F8 MirageFlow ratios use the F7 passive fair share; capture and framing: accomplices' share ÷ their capacity. "
           f"MirageFlow placement: {SUBNET_NOTE} (the placement is recorded in the configuration, no mechanism reads it, and the two "
           "placements gave bit-identical runs in every seed).\n",
           md_table(pd.DataFrame(single))]
    # the baselines beside the limitation (user, 2026-11-29: "the three-way attack is the stated limitation, beside the baselines' numbers")
    bl_ = []
    for an in (TRIPLE_LABEL, "MirageFlow n=20 + favour probes a=0.95, one /24", "MirageFlow n=20, one /24"):
        for _, r in t8[t8["attack"] == an].iterrows():
            bl_.append({"attack": an.replace(", one /24", ""), "scheme": r["scheme"], "attacker share (%)": r["attacker share (%)"],
                        "middle / exit (%)": r["middle / exit (%)"], "ratio to fair share": f"{f8_ratio(r):.2f}"})
    if bl_:
        txt += ["\n## The three-way attack beside the baselines (5 seeds; ratio vs FINAL's passive share)\n",
                "For the scanner-based baselines, a MirageFlow cluster already gives the measured relay the whole link, so probe and "
                "test recognition add nothing: their three-way rows equal MirageFlow alone. The earlier 'MirageFlow + favour probes' "
                "baseline rows had no scanner inflation (fixed 2026-11-29).\n", md_table(pd.DataFrame(bl_))]
    rp = os.path.join(OUT, "tab_df_attacks.csv")
    if not os.path.exists(rp):
        rp = os.path.join(OUT, "tab_dr_attacks.csv")
    if os.path.exists(rp):
        st_ = state()
        tr = pd.read_csv(rp).fillna("–")
        bl3 = {r["scheme"]: f"{f8_ratio(r):.2f}×" for _, r in t8[t8["attack"] == TRIPLE_LABEL].iterrows() if r["scheme"] != "Ours (FINAL)"}
        txt += ["\n## Test options side by side (attack ratio to each scheme's own fair share; 5 seeds)\n",
                "group24: relays sharing a /24 tested in the same slot; synctest: all relays tested in one daily 10-s window by 3 peer "
                "testers (median); synctest-r: synctest with FlashFlow's reservation rule (users limited to r = 0.25 of capacity in the "
                "window, ĉ = test rate ÷ (1 − r), so a relay that drops its users gains at most 1/(1 − r) = 1.33×). Pre-registered adopt "
                f"rules: D_REPORT.md, DR_REPORT.md. synctest-r: **{st_.get('dr_decision', '?')}** — {st_.get('dr_why', '')}.\n",
                md_table(tr),
                "\nBaselines against the three-way attack (scanner-based: equal to MirageFlow alone): "
                + ", ".join(f"{k} {v}" for k, v in bl3.items()) + ".\n"]
        cp = os.path.join(OUT, "tab_choice.csv")
        if os.path.exists(cp):
            st2 = state()
            txt += [f"\nCHOICE of FINAL (pre-registered; CHOICE_REPORT.md): **FINAL = {st2.get('final_choice', '?')}**; synctest-rf is the evaluated "
                    "defence (synctest-rf: two half-rounds, k = 7, reservation r = 0.25; synctest-cc: lowest-priority test, credit capped "
                    "at r/(1 − r)·s).\n", md_table(pd.read_csv(cp).fillna(""))]
        hp = os.path.join(OUT, "tab_df_honest.csv") if os.path.exists(os.path.join(OUT, "tab_df_honest.csv")) else os.path.join(OUT, "tab_dr_honest.csv")
        if os.path.exists(hp):
            txt += ["\nHonest check (3 seeds; the window round left out under the user-approved metric correction, literal figures beside):\n",
                    md_table(pd.read_csv(hp).fillna(""))]
    dp = os.path.join(OUT, "tab_d_attacks.csv")
    if os.path.exists(dp):
        st_ = state()
        txt += ["\n## Douceur-style test options (tested, adopt rule pre-registered; D_REPORT.md)\n",
                f"Decision: **{st_.get('d_decision', '?')}** — {st_.get('d_why', '')}.\n",
                md_table(pd.read_csv(dp).fillna(""))]
        hp = os.path.join(OUT, "tab_d_honest.csv")
        if os.path.exists(hp):
            txt += ["\nHonest check (3 seeds):\n", md_table(pd.read_csv(hp).fillna(""))]
    txt += ["\n## Every \\prelim{} / \\todo{} in main.tex (final round values; FINAL = A6s−own)\n",
            "Line numbers refer to main.tex as of 2026-11-30. Empty 'changed sentence': replace the number only.\n",
            md_table(pd.DataFrame([{"line": a, "as it stands": b, "new value": c, "changed sentence / note": d, "source": e} for a, b, c, d, e in MARKERS]))]
    open(os.path.join(OUT, "paper_numbers.md"), "w").write("\n".join(txt) + "\n")
    print("\n".join(txt), flush=True)


_red = F._reduce


def reduce_f4(path):
    import pickle
    r = _red(path)
    if "error" in r:
        return r
    with open(path, "rb") as f:
        o = pickle.load(f)
    ss = o.get("scheme_stats") or {}
    for k_ in ("anch_ots", "anch_sync", "anch_rel"):
        if k_ in ss:
            r[k_] = ss[k_]
    return r


F._reduce = reduce_f4
ITEMS = {"rules": rules, "D0": d0, "QC": qc, "QC2": qc2, "select4": select4, "C1": c1, "CK": ck, "C2": c2, "C3": c3, "C4": c4, "report": creport}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--item", required=True)
    ap.add_argument("--jobs", type=int, default=11)
    a = ap.parse_args()
    ITEMS[a.item](a.jobs)


if __name__ == "__main__":
    main()
