"""Final round, Phase 2 reports: tables F1-F10, analyses A1-A4, figures (O1) and paper_tables.tex (O2).

python -m regretor.experiments.r4_report --jobs 11      (all runs are cached by then; this only reduces and writes)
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
from .r4 import (OUT, FIGD, W6, R1H, R2H, STEP, SEEDS, SEEDS5, SEEDS3, SIGS, GAMES, CAPS, OWN_BASE, CONS_BASE, cell, md_table, paired,
                 ms, osumm, bsumm, ablations, final_ov, state)

LAB_OURS = "Ours"
GUARDS = {"ours": "own (learned)", "flashflow": "own", "peerflow": "own", "sbws": "own", "car": "consensus", "predictor": "consensus",
          "claps_cr": "consensus", "vanilla": "consensus"}
NAMES = {"ours": LAB_OURS, **{k: v[0] for k, v in OWN_BASE.items()}, **CONS_BASE}
ORDER = ["ours", "flashflow", "peerflow", "sbws", "car", "predictor", "claps_cr", "vanilla"]
MD = []


def add(title, df, note=""):
    MD.append(f"\n## {title}\n")
    if note:
        MD.append(note + "\n")
    MD.append(md_table(df))


def eff_rows(S, conds):
    rows = []
    for k in ORDER:
        for c in conds:
            s = S.get((k, c))
            if not s:
                continue
            r = {"scheme": NAMES[k], "guards": GUARDS[k], "condition": c, "excess, joint (%)": cell(s.get("excess_j")),
                 "p90 RTT, late (s)": cell(s.get("p90 h3-4")), "RTT > 25 s, late (%)": cell(s.get("overloaded h3-4")),
                 "overloaded relays / seed": cell(s.get("over_relays"), 1), "excess, old metric (%)": cell(s.get("excess"))}
            if c == "drop":
                r["recovery (min) [seeds]"] = f"{cell(s.get('recovery'))} [{s.get('recovered', '–')}]"
            if k != "ours" and ("ours", c) in S:
                d, p = paired(S[("ours", c)].get("_seeds_j", {}), s.get("_seeds_j", {}))
                r["Ours − scheme, joint"] = f"{d:+.2f} pp, p = {p:.3f}"
            rows.append(r)
    return pd.DataFrame(rows).fillna("")


# ---------------------------------------------------------------------------------------------- F1, F2, F5, F6
def f1(res):
    S = {}
    for c in SIGS:
        S[("ours", c)] = osumm(res.get(("F1", "ours", c), []), c)
        for b in list(OWN_BASE) + list(CONS_BASE):
            S[(b, c)] = bsumm(res.get(("F1b", b, c), []), c)
    df = eff_rows(S, SIGS)
    r4.save("tab_f1_efficiency", df)
    add("F1 Efficiency vs σ (10 seeds)", df, "Ours: measurement hours 6–8 after the 6-h guard warm-up; baselines: hours 3–4 of 4 h. "
        "Guards: 'own' = drawn from the scheme's own weights; 'consensus' = Tor's consensus guard weights (the scheme has no weights of its own). "
        "Late window = the measurement window. Paired t-tests over seeds.")
    return S


def aligned_switch(os_, off):
    """C2: from the first switch (offset 97 from the start of the measurement phase) to the end of the 2-h phase."""
    from . import r5
    w = slice(off + r5.FIRST, off + R2H)
    r = {"excess_j": ms([100 * float(np.nanmean(o["excess_joint"][w])) for o in os_]),
         "excess": ms([100 * float(np.nanmean(o["excess"][w])) for o in os_]),
         "_seeds_j": {o["cfg"]["seed"]: 100 * float(np.nanmean(o["excess_joint"][w])) for o in os_}}
    if os_ and "over_frac_late" in os_[0]:
        r["over_relays"] = ms([float(np.sum(o["over_frac_late"] >= 0.25)) for o in os_])
    if os_ and os_[0].get("lat_hist_late") is not None:
        r.update(r3.rtt_summary(os_))
    return r


def f2(res, S):
    """Switching on aligned windows (C2: every scheme switches at 97 + 360 j from the start of its measurement phase; baselines
    from the C2 reruns); recovery after the drop on both metrics with a 30-min pre-drop window (C4)."""
    from . import r5
    c2 = r4.run(r5.c2_cfgs(), 11)
    S[("ours", "switch")] = aligned_switch(res.get(("F2", "ours", "switch"), []), W6)
    for b in list(OWN_BASE) + list(CONS_BASE):
        S[(b, "switch")] = aligned_switch(c2.get(("C2", b, "switch"), []), 0)
    S[("ours", "drop")] = osumm(res.get(("F2", "ours", "drop"), []), "drop")
    for b in list(OWN_BASE) + list(CONS_BASE):
        S[(b, "drop")] = bsumm(res.get(("F2b", b, "drop"), []), "drop")
    for k in ["ours"] + list(OWN_BASE) + list(CONS_BASE):
        os_ = res.get(("F2", "ours", "drop") if k == "ours" else ("F2b", k, "drop"), [])
        st = W6 + STEP if k == "ours" else STEP
        S[(k, "drop")]["rec_j"] = r5.rec_cell(os_, st, "excess_joint")
        S[(k, "drop")]["rec_o"] = r5.rec_cell(os_, st, "excess")
    df = eff_rows(S, ["switch", "drop"])
    if "recovery (min) [seeds]" in df.columns:
        df = df.drop(columns=["recovery (min) [seeds]"])
    df["recovery joint / old (min) [seeds]"] = [f"{S[(next(k for k in ORDER if NAMES[k] == r.scheme), 'drop')].get('rec_j', '')} / "
                                                f"{S[(next(k for k in ORDER if NAMES[k] == r.scheme), 'drop')].get('rec_o', '')}" if r.condition == "drop" else ""
                                                for _, r in df.iterrows()]
    r4.save("tab_f2_dynamics", df)
    add("F2 Hourly switching and capacity drop (10 seeds)", df, "Switching (aligned, check C2): every scheme's capacities switch at 97 + 360 j "
        "rounds from the start of its measurement phase; excess from the first switch to the end of the 2-h phase (2 switches). Drop: 30–60 min "
        "after the drop (a quarter of the capacity falls to one fifth). Ours: measurement phase after the 6-h warm-up. Recovery (check C4): "
        "minutes until the 1-min excess stays within 1.5× its mean over the 30 min before the drop, on each metric.")


def f5(S):
    rows = []
    for c in ("σ=0", "σ=0.67"):
        o, f = S[("ours", c)], S[("flashflow", c)]
        r = {"σ": c[2:]}
        for q in ("p50", "p90"):
            d, p = paired(o.get(f"_{q} h3-4", {}), f.get(f"_{q} h3-4", {}))
            r[f"{q} Ours / FlashFlow (s)"] = f"{cell(o.get(f'{q} h3-4'), 3)} / {cell(f.get(f'{q} h3-4'), 3)}"
            r[f"{q} diff"] = f"{1000 * d:+.0f} ms, p = {p:.3f}"
        d, p = paired(o.get("_over h3-4", {}), f.get("_over h3-4", {}))
        r["RTT > 25 s Ours / FlashFlow (%)"] = f"{cell(o.get('overloaded h3-4'))} / {cell(f.get('overloaded h3-4'))}"
        r["RTT > 25 s diff"] = f"{d:+.2f} pp, p = {p:.3f}"
        rows.append(r)
    df = pd.DataFrame(rows)
    r4.save("tab_f5_rtt", df)
    add("F5 RTT tail vs FlashFlow (own guards for both; paired t-tests over 10 seeds)", df)


def f6(res):
    os_ = res.get(("F1", "ours", "σ=0.67"), [])
    if not os_ or "guess" not in os_[0]:
        return
    df = pd.DataFrame([{"linked circuits": n, "guard guessed, Ours (%)": cell(ms([100 * o["guess"].loc[n, "top1"] for o in os_])),
                        "Tor (%)": f"{100 * np.mean([o['guess'].loc[n, 'vanilla_top1'] for o in os_]):.2f}"} for n in (200, 1000)])
    r4.save("tab_f6_guard_guessing", df)
    add("F6 Guard guessing (σ = 0.67, from F1)", df)


# ---------------------------------------------------------------------------------------------- F3, F4
def f3(res):
    rows = []
    from . import r5
    c2 = r4.run(r5.c2_cfgs(), 11)
    for k, key in (("ours", ("F3", "ours", "long12")), ("flashflow", ("C2", "flashflow", "long12")), ("peerflow", ("C2", "peerflow", "long12"))):
        os_ = res.get(key, []) if k == "ours" else c2.get(key, [])
        off = W6 if k == "ours" else 0
        for met, fld in (("joint", "excess_joint"), ("old metric", "excess")):
            r = {"scheme": NAMES[k], "guards": GUARDS[k], "metric": met,
                 "first switch to end (%)": cell(ms([100 * np.nanmean(o[fld][off + r5.FIRST:off + 12 * R1H]) for o in os_]))}
            for h in (0, 3, 6, 9):
                r[f"{h}–{h + 3} h (%)"] = cell(ms([100 * np.nanmean(o[fld][off + h * R1H:off + (h + 3) * R1H]) for o in os_]))
            rows.append(r)
    df = pd.DataFrame(rows)
    r4.save("tab_f3_12h", df)
    add("F3 12-h hourly switching (10 seeds; aligned schedule, check C2: switches at 97 + 360 j from the start of each measurement phase; "
        "Ours: hours after the warm-up; Ours' 12-h runs use the pre-check version)", df)


def f4(res):
    from . import fix_report as R
    hon = {o["cfg"]["seed"]: o for o in res.get(("F4", "honest"), [])}
    rows, dr = [], []
    for nm, _ in CAPS:
        os_ = res.get(("F4", nm), [])
        sl = slice(W6 + R1H, None)
        r = {"strategy": nm + (" (unprojected)" if nm.startswith("extreme") else ""), "accomplices' share (%)": cell(ms([F.share(o, sl) for o in os_])),
             "excess, joint (%)": cell(ms([100 * float(np.nanmean(o["excess_joint"][sl])) for o in os_])),
             "excess, old (%)": cell(ms([100 * float(np.nanmean(o["excess"][sl])) for o in os_]))}
        chk = [R.drift_check(o) for o in os_]
        chk = [x for x in chk if x]
        if chk:
            r["honest-majority failures (% of updates)"] = f"{100 * max(x['maj_fail_frac'] for x in chk):.2f}"
            r["drift-lemma step violations (seeds)"] = f"{sum(x['step_viol_any_A'] or x.get('step_viol_any_rand', False) for x in chk)}/{len(chk)}"
            r["max cumulative ratio"] = f"{max(x['cum_ratio_max_A'] for x in chk):.2f}"
            for o in os_:
                x = R.drift_check(o)
                if x:
                    dr.append(dict(run=nm, seed=o["cfg"]["seed"], **x))
        if nm != "honest" and hon:
            dec = [R.decompose_lemma(o, hon[o["cfg"]["seed"]], 0.0) for o in os_ if o["cfg"]["seed"] in hon]
            r["Thm 6.4 violated"] = f"{sum(bool(np.any(x['lhs'] > x['bound'])) for x in dec)}/{len(dec)}"
            if dec and all("bound_lemma" in x for x in dec):
                r["lemma-corrected bound violated"] = f"{sum(bool(np.any(x['lhs'] > x['bound_lemma'])) for x in dec)}/{len(dec)}"
        rows.append(r)
    df = pd.DataFrame(rows).fillna("")
    r4.save("tab_f4_capture", df)
    if dr:
        r4.save("tab_f4_drift", pd.DataFrame(dr))
    add("F4 Capture by dishonest choosers (10 seeds; 6 h after the warm-up; share over hours 1–6; accomplices' capacity ≈ 9.94 %)", df,
        "β = 0.2 unless stated. Honest-majority failure = an update in which honest readers hold at most half of the readers' seats (worst "
        "seed). Drift lemma checked at the accomplices and 20 random relays.")


# ---------------------------------------------------------------------------------------------- F7, F8, F9, F10
def f7(res):
    from . import fix_report as R
    rows = []
    for nm, _ in GAMES:
        os_ = res.get(("F7", nm), [])
        sl = slice(W6, None)
        rows.append({"attack": nm, "middle share (%)": cell(ms([100 * np.nanmean(o["att_mid"][sl]) for o in os_])),
                     "exit share (%)": cell(ms([100 * np.nanmean(o["att_exit"][sl]) for o in os_])),
                     "excess, joint (%)": cell(ms([100 * float(np.nanmean(o["excess_joint"][sl])) for o in os_])),
                     "excess, old (%)": cell(ms([100 * float(np.nanmean(o["excess"][sl])) for o in os_])),
                     "attacker capacity (%)": f"{F.cap_of(os_):.2f}" if os_ else "–"})
    df = pd.DataFrame(rows)
    r4.save("tab_f7_gaming", df)
    add("F7 Gaming (5 seeds; attacker holds 5 % of capacity; measurement hours 6–8)", df)


def f8(res):
    rows = []
    for n in (5, 20):
        o_ = res.get(("F8", "ours", n), [])
        r = {"cluster n": n, "Ours (%)": cell(ms([F.share(o, slice(W6, None)) for o in o_]))}
        for b in ("flashflow", "sbws"):
            r[f"{NAMES[b]}, own guards (%)"] = cell(ms([F.share(o, slice(3 * R1H, None)) for o in res.get(("F8", b, n), [])]))
        r["attacker capacity (%)"] = f"{F.cap_of(o_):.2f}" if o_ else "–"
        rows.append(r)
    df = pd.DataFrame(rows)
    r4.save("tab_f8_mirageflow", df)
    add("F8 MirageFlow (5 seeds): attacker's share of middle and exit choices", df)


def f9(res):
    rows = []
    for nm, _ in ablations(final_ov(checks=False)):
        s67 = osumm(res.get(("F9", nm, "σ=0.67"), []), "σ=0.67")
        sd = osumm(res.get(("F9", nm, "drop"), []), "drop")
        r = {"arm": nm, "static σ=0.67 joint / old (%)": f"{cell(s67.get('excess_j'))} / {cell(s67.get('excess'))}",
             "drop joint / old (%)": f"{cell(sd.get('excess_j'))} / {cell(sd.get('excess'))}",
             "recovery (min) [seeds]": f"{cell(sd.get('recovery'))} [{sd.get('recovered', '–')}]",
             "RTT > 25 s static (%)": cell(s67.get("overloaded h3-4"))}
        cp = res.get(("F9", nm, "cap"), [])
        if cp:
            r["extreme β=0.2 capture (%)"] = cell(ms([F.share(o, slice(W6 + R1H, None)) for o in cp]))
            st = [o.get("step_max") for o in cp if o.get("step_max") is not None]
            if st:
                r["largest single-update change: log ratio / share"] = f"{max(s[0] for s in st):.2f} / {max(s[1] for s in st):.4f}"
        rows.append(r)
    df = pd.DataFrame(rows).fillna("")
    r4.save("tab_f9_ablation", df)
    add("F9 Ablation of the final version (5 seeds, σ = 0.67)", df, "One piece removed at a time. '− band' also removes the validity rule.")


def f10(res):
    rows = []
    for n in (1500, 3000):
        for k in ("ours", "flashflow"):
            for c in ("σ=0.67", "drop"):
                os_ = res.get(("F10", n, k, c), [])
                s = osumm(os_, c) if k == "ours" else bsumm(os_, c)
                if not s:
                    continue
                rows.append({"relays": n, "scheme": NAMES[k], "guards": GUARDS[k], "condition": c, "excess, joint (%)": cell(s.get("excess_j")),
                             "p90 RTT, late (s)": cell(s.get("p90 h3-4")), "RTT > 25 s, late (%)": cell(s.get("overloaded h3-4")),
                             "excess, old (%)": cell(s.get("excess")), "recovered": s.get("recovered", "")})
    df = pd.DataFrame(rows).fillna("")
    r4.save("tab_f10_scaling", df)
    add("F10 Scaling (3 seeds)", df)


# ---------------------------------------------------------------------------------------------- A1 no-regret
def interval_regret(seq, L):
    """seq: list of (ref, loss) per update. Mean per-update regret over consecutive intervals of L updates:
    (Σ_t <π_t, ℓ_t> − min_u Σ_t ℓ_t(u)) / L."""
    out = []
    for i in range(0, len(seq) - L + 1, L):
        P = np.array([s[0] for s in seq[i:i + L]], float)
        Ls = np.array([s[1] for s in seq[i:i + L]], float)
        out.append(float((np.sum(P * Ls) - np.min(Ls.sum(0))) / L))
    return out


def client_regret(seq, L, n=1000, seed=0):
    rng = np.random.default_rng(seed)
    out = []
    for i in range(0, len(seq) - L + 1, L):
        P = np.array([s[0] for s in seq[i:i + L]], float)
        Ls = np.array([s[1] for s in seq[i:i + L]], float)
        best = np.min(Ls.sum(0))
        tot = np.zeros(n)
        for t in range(L):
            cdf = np.cumsum(P[t]); cdf /= cdf[-1]
            ch = np.searchsorted(cdf, rng.random(n))
            tot += Ls[t, ch]
        out.append(float(np.mean((tot - best) / L)))
    return out


def regret_seq(o, pos):
    wl = o.get("_wlog")
    if wl is None:
        return []
    k = f"rg_{pos}"
    return [w[k] for w in wl if k in w]


_CAP = {}


def cap_share(o):
    from ..env import Env
    sd = o["cfg"]["seed"]
    if sd not in _CAP:
        e = Env(o["cfg"])
        _CAP[sd] = e.c0 / e.c0.sum()
    return _CAP[sd]


def regrets(seq, L, keep=None):
    """Per-update regret over consecutive intervals of L updates; keep = mask of relays eligible as the fixed comparator."""
    out = []
    for i in range(0, len(seq) - L + 1, L):
        P = np.array([s[0] for s in seq[i:i + L]], float)
        Ls = np.array([s[1] for s in seq[i:i + L]], float)
        tot = Ls.sum(0)
        best = tot.min() if keep is None else tot[keep].min()
        out.append(float((np.sum(P * Ls) - best) / L))
    return out


def a1(res):
    """Measurement phase only (after the 6-h warm-up). Switching = the 12-h runs of F3."""
    runs = {"static σ=0.67": res.get(("F1", "ours", "σ=0.67"), []), "static σ=0": res.get(("F1", "ours", "σ=0"), []),
            "hourly switching (12 h)": res.get(("F3", "ours", "long12"), []), "drop": res.get(("F2", "ours", "drop"), []),
            "extreme capture β=0.2 (6 h)": res.get(("F4", "extreme β=0.2"), [])}
    per_h = R1H // 15
    w0 = W6 // 15
    rows, curves = [], []
    for nm, os_ in runs.items():
        for pos in ("mid", "exit"):
            for Lh in (1, 3, 12):
                L = Lh * per_h
                ra, rk, cl = [], [], []
                for o in os_:
                    seq = regret_seq(o, pos)[w0:]
                    if len(seq) < L:
                        continue
                    cs = cap_share(o)
                    su = np.arange(len(cs)) if pos == "mid" else np.flatnonzero(r3.xe_mask(o))
                    keep = cs[su] >= 1e-4
                    ra += regrets(seq, L)
                    rk += regrets(seq, L, keep)
                    if Lh == 1:
                        cl += client_regret(seq, L, seed=o["cfg"]["seed"])
                if ra:
                    rows.append({"run": nm, "position": "middle" if pos == "mid" else "exit", "interval": f"{Lh} h", "intervals": len(ra),
                                 "per-update regret vs best relay": f"{np.mean(ra):.3f} (max {np.max(ra):.3f})",
                                 "vs best relay with ≥ 0.01 % of capacity": f"{np.mean(rk):.3f} (max {np.max(rk):.3f})",
                                 "1,000 sampled clients": f"{np.mean(cl):.3f}" if cl else ""})
    df = pd.DataFrame(rows)
    r4.save("tab_a1_regret", df)
    gaps = []
    for nm, os_ in runs.items():
        if not os_ or "psi_real" not in os_[0]:
            continue
        n = min(len(o["psi_real"]) for o in os_)
        G = np.array([(np.asarray(o["psi_real"][:n]) - np.asarray(o["psi_star"][:n])) / np.abs(np.asarray(o["psi_star"][:n])) for o in os_], float)
        gap = 100 * np.nanmean(G, axis=0)
        sp = np.nanmean(np.array([np.asarray(o["util_spread"][:n]) for o in os_], float), axis=0)
        for t, (g, s_) in enumerate(zip(gap, sp)):
            curves.append({"run": nm, "window": t, "hours": (t + 1) * 15 / R1H, "gap_pct": g, "util_spread": s_})
        g_ = {"run": nm, "gap after warm-up (% of |Ψ*|)": f"{np.nanmean(gap[w0:]):.3f}", "utilisation spread (CV)": f"{np.nanmean(sp[w0:]):.3f}"}
        if nm == "drop":
            d0 = (W6 + STEP) // 15
            pre = np.nanmean(gap[d0 - 6:d0])
            fin = np.nanmean(gap[-8:])
            sm = pd.Series(gap).rolling(4, min_periods=1).mean().values
            tgt = pre + 0.05 * abs(pre) + 1e-9
            ti = next((i for i in range(len(sm) - d0) if (sm[d0 + i:] <= max(tgt, fin * 1.05)).all()), None)
            g_["gap before drop / at end (%)"] = f"{pre:.3f} / {fin:.3f}"
            g_["time to within 5 % of the final gap after the drop (min)"] = f"{ti * 2.5:.1f}" if ti is not None else "not reached"
        gaps.append(g_)
    gdf = pd.DataFrame(gaps).fillna("")
    r4.save("tab_a1_equilibrium_gap", gdf)
    r4.save("fig_eqgap", pd.DataFrame(curves))
    add("A1 No-regret evidence (measurement phase after the 6-h warm-up)", df,
        "Interval regret of each position's reference against the best fixed relay in hindsight, with true losses ln(ρ_u/ρ̄) from the true "
        "window-average queueing delay; per update, in loss units (the band limits a change to 0.25 per update). The literal comparator is "
        "usually a relay with ~0.001 % of capacity that stays under-used: its absolute traffic is negligible, so the second column restricts "
        "the comparator to relays with at least 0.01 % of capacity. Sampled clients draw one relay per update from the reference. 10 seeds; "
        "switching from the 12-h runs (F3).")
    add("A1 Equilibrium gap Ψ − Ψ* (Ψ = Σ c(ρ ln ρ − ρ); Ψ* at the water-filling optimum given guard load) and utilisation spread", gdf)
    return df, gdf


# ---------------------------------------------------------------------------------------------- A2, A3, A4
def a2(res):
    runs = [("static σ=0.67", res.get(("F1", "ours", "σ=0.67"), []))] + [(nm, res.get(("F7", nm), [])) for nm, _ in GAMES] + \
           [("extreme capture β=0.2", res.get(("F4", "extreme β=0.2"), []))]
    rows = []
    for nm, os_ in runs:
        for pos in ("mid", "exit"):
            st = r3.implied_stats(os_, pos)
            if np.isnan(st["mean"][0]):
                continue
            rows.append({"run": nm, "position": pos, "mean |Eℓ̃ − ℓ|": cell(st["mean"], 3), "share-weighted": cell(st["wmean"], 3),
                         "max": cell(st["max"], 3), "vs band-clipped ℓ (mean)": cell(st["meanc"], 3),
                         "attacked relays: mean (Eℓ̃ − ℓ)": cell(st["A"], 3)})
    df = pd.DataFrame(rows)
    r4.save("tab_a2_implied_loss", df)
    add("A2 Implied-loss bias (Ours; negative = attacker's relays treated as better than they are)", df)


def a3(res):
    """Probe circuits vs client circuits per (committee member, relay) pair per period, from F1 σ=0.67 load logs."""
    ov = final_ov()
    k = int(ov.get("mom_k", 1))
    rows = []
    for o in res.get(("F1", "ours", "σ=0.67"), []):
        L = o.get("load_log")
        if L is None:
            continue
        env_exit = r3.xe_mask(o)
        refm = L["ref_mid"] / L["ref_mid"].sum()
        gw = L["gw"] if L["gw"] is not None else L["wg"]
        gw = gw / gw.sum()
        q = np.minimum(1.0, np.maximum(1000.0 * refm, 0.002))
        per = 15
        for pos, w, load, share, mask in (("guard → middle", gw, L["gl"], refm, np.ones_like(refm, bool)),
                                          ("middle → exit", refm, L["ml"], L["el"] / max(L["el"].sum(), 1e-300), env_exit)):
            qq = np.minimum(1.0, np.maximum(1000.0 * share, 0.002))
            members = np.flatnonzero(w > 0)
            pw = w[members] / w[members].sum()
            ratios, wts, small = [], [], []
            oo = np.argsort(w[members])
            small_set = set(members[oo][np.cumsum(pw[oo]) <= 0.1].tolist())
            for v, pv in zip(members, pw):
                client = load[v] * per * share[mask]
                probe = k * qq[mask]
                rr = probe / np.maximum(client, 1e-9)
                med = float(np.median(rr))
                ratios.append(med); wts.append(pv)
                if v in small_set:
                    small.append(med)
            ratios, wts = np.array(ratios), np.array(wts)
            o_ = np.argsort(ratios)
            cw = np.cumsum(wts[o_]) / wts.sum()
            rows.append({"seed": o["cfg"]["seed"], "pair": pos, "median ratio, members weighted by seats": float(ratios[o_][np.searchsorted(cw, 0.5)]),
                         "median ratio, smallest-decile members": float(np.median(small)) if small else np.nan})
            
    d = pd.DataFrame(rows)
    if len(d):
        agg = d.groupby("pair").agg(**{"probe/client circuits per pair per period (median over members)": ("median ratio, members weighted by seats", "median"),
                                      "smallest seat-decile members": ("median ratio, smallest-decile members", "median")}).reset_index()
    else:
        agg = d
    r4.save("tab_a3_probe_volume", agg)
    add("A3 Probe-volume detectability (simulator, σ = 0.67): probe circuits / client circuits per (committee member, relay) pair per 2.5-min "
        "period, median over relays", agg.round(3) if len(agg) else agg,
        f"Probe circuits = k·q(u) with k = {k}; client circuits = the member's carried circuits at that position per period × the reference share of "
        "u. The simulator's client population is scaled (20,000 clients for 654 relays), so the absolute ratio is indicative only; A4 gives the "
        "real-network byte ratio.")


def a4():
    import math
    ov = final_ov()
    k = int(ov.get("mom_k", 1))
    ao = r3.overhead(100, 1000, k)
    d = pd.read_csv(os.path.join(os.path.dirname(common.__file__), "..", "data", "network.csv"))
    n_all, n_exit = len(d), int(d.exit.sum())
    S_mid, S_exit = 4 * n_all, 4 * n_exit            # float32 per relay, relays in consensus order
    n = 100
    def ic(S):
        payload = (n - 1) * S
        hashes = 2 * n * (n - 1) * 32
        return payload + hashes
    per_mid, per_exit = ic(S_mid), ic(S_exit)
    lat = 3 * 0.2 + (per_mid / 1e6)            # three message delays of ~200 ms + transfer at 1 MB/s uplink
    rows = [{"quantity": "probe share of carried traffic (%)", "value": ao["network_share_pct"]},
            {"quantity": "probes sent per member (KB/s), middle / exit position", "value": f"{ao['KBps_sent_per_member_mid']} / {ao['KBps_sent_per_member_exit']}"},
            {"quantity": "probe traffic received per probed relay (KB/s), mean / max", "value": f"{ao['KBps_received_per_relay_mean']} / {ao['KBps_received_per_relay_max']}"},
            {"quantity": "proposal size, middle / exit position (KB)", "value": f"{S_mid / 1e3:.1f} / {S_exit / 1e3:.1f}"},
            {"quantity": "agreement bytes per member per period, middle / exit (MB)", "value": f"{per_mid / 1e6:.2f} / {per_exit / 1e6:.2f}"},
            {"quantity": "agreement KB/s per member (both positions)", "value": f"{(per_mid + per_exit) / 150 / 1e3:.1f}"},
            {"quantity": "agreement latency (s) vs 150-s period", "value": f"{lat:.1f}"}] + real_ratio(k)
    df = pd.DataFrame(rows)
    r4.save("tab_a4_costs", df)
    add("A4 Analytic real-network costs (2026-10-02 consensus)", df,
        f"{n_all} relays, {n_exit} exits; k = {k} slots, B_c = 1000, 100 seats per position, 6 KB per relay crossed. Agreement: each member "
        "reliably broadcasts its proposal (Bracha-style: payload to the other n − 1 members, then echo and ready of a 32-byte hash, i.e. "
        "O(n²) messages per instance and n instances per position, O(n³) hash messages in total); 'interactive consistency' = every honest "
        "member ends with the same vector of n proposals and takes the median locally. Latency assumes three message delays of 200 ms and a "
        "1 MB/s member uplink.")


def real_ratio(k):
    """Real network: probe bytes / client bytes per (guard member v, middle u) pair per 2.5-min period. Client bytes = total
    client traffic B (carried/3) × v's guard share × u's middle share × 150 s; probe bytes = k q(u) × 6 KB. Medians over u,
    members weighted by seats (∝ guard weight); also the smallest seat-decile members."""
    from ..torweights import position_weights
    d = pd.read_csv(os.path.join(os.path.dirname(common.__file__), "..", "data", "network.csv"))
    w = json.load(open(os.path.join(os.path.dirname(common.__file__), "..", "data", "consensus_bw_weights.json")))
    cw = d.consweight.values.astype(float)
    g, e = d.guard.values, d.exit.values
    bww = {kk: w[kk] / 1e4 for kk in ["Wgg", "Wgd", "Wee", "Wed", "Wmg", "Wme", "Wmd"]}
    bww["Wmm"] = 1.0
    wg, wm, we, _ = position_weights(cw, g, e, bww)
    pg, pm = wg * g / (wg * g).sum(), wm / wm.sum()
    B = 0.5 * d.observed_bandwidth.values.astype(float).sum() / 3.0
    q = np.minimum(1.0, np.maximum(1000.0 * pm, 0.002))
    members = np.flatnonzero(pg > 0)
    meds = np.array([np.median(k * q * 6e3 / np.maximum(B * pg[v] * pm * 150.0, 1e-9)) for v in members])
    pw = pg[members] / pg[members].sum()
    o = np.argsort(meds)
    overall = float(meds[o][np.searchsorted(np.cumsum(pw[o]), 0.5)])
    oo = np.argsort(pg[members])
    small = meds[oo][np.cumsum(pw[oo]) <= 0.1]
    return [{"quantity": "real network: probe bytes / client bytes per (guard member, middle relay) pair per period, median (members by seats)",
             "value": f"{overall:.3f}"},
            {"quantity": "same, smallest seat-decile members", "value": f"{float(np.median(small)):.3f}" if len(small) else "–"}]


# ---------------------------------------------------------------------------------------------- figures
def plt_setup():
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    plt.rcParams.update({"font.size": 6, "axes.labelsize": 6, "xtick.labelsize": 5.5, "ytick.labelsize": 5.5, "legend.fontsize": 5,
                         "axes.linewidth": 0.5, "lines.linewidth": 1.0, "xtick.major.width": 0.4, "ytick.major.width": 0.4,
                         "xtick.major.size": 2, "ytick.major.size": 2, "font.family": "serif", "pdf.fonttype": 42})
    return plt


SHORT = {"ours": "Ours", "flashflow": "FlashFlow", "peerflow": "PeerFlow", "sbws": "sbws (5-day)", "car": "CAR", "predictor": "PredicTor",
         "claps_cr": "CLAPS", "vanilla": "Tor weights"}
COL = {"ours": "#0047AB", "flashflow": "#009E73", "peerflow": "#CC79A7", "sbws": "#E69F00", "car": "#D55E00", "predictor": "#56B4E9",
       "claps_cr": "#8C6D31", "vanilla": "#999999"}


def overlaps(fig):
    """Visible text that leaves the figure or overlaps other text: tick labels inside the view limits, axis labels,
    legend texts and other texts, each object once."""
    import matplotlib.transforms as mt
    fig.canvas.draw()
    r = fig.canvas.get_renderer()
    W, H = fig.bbox.width, fig.bbox.height
    objs = {}
    for ax in fig.axes:
        for axis, lim in ((ax.xaxis, ax.get_xlim()), (ax.yaxis, ax.get_ylim())):
            lo, hi = min(lim), max(lim)
            for tk in axis.get_major_ticks() + axis.get_minor_ticks():
                loc = tk.get_loc()
                if tk.label1.get_visible() and tk.label1.get_text().strip() and lo - 1e-12 <= loc <= hi + 1e-12:
                    objs[id(tk.label1)] = tk.label1
            objs[id(axis.label)] = axis.label
        lg = ax.get_legend()
        if lg is not None:
            for t in lg.get_texts():
                objs[id(t)] = t
        for t in ax.texts:
            objs[id(t)] = t
    for t in fig.texts:
        objs[id(t)] = t
    boxes = [(t.get_text(), t.get_window_extent(r)) for t in objs.values() if t.get_visible() and t.get_text().strip()]
    bad = [f"outside: {s_!r}" for s_, b in boxes if b.x0 < -1 or b.y0 < -1 or b.x1 > W + 1 or b.y1 > H + 1]
    for a in range(len(boxes)):
        for b_ in range(a + 1, len(boxes)):
            x, y = boxes[a][1], boxes[b_][1]
            if x.x0 < y.x1 - 0.5 and y.x0 < x.x1 - 0.5 and x.y0 < y.y1 - 0.5 and y.y0 < x.y1 - 0.5:
                bad.append(f"overlap: {boxes[a][0]!r} / {boxes[b_][0]!r}")
    return bad


def savefig(fig, name, df):
    from matplotlib.ticker import NullFormatter
    for ax in fig.axes:
        for axis, sc in ((ax.xaxis, ax.get_xscale()), (ax.yaxis, ax.get_yscale())):
            if sc == "log":
                axis.set_minor_formatter(NullFormatter())
    os.makedirs(FIGD, exist_ok=True)
    df.to_csv(os.path.join(FIGD, name + ".csv"), index=False)
    fig.savefig(os.path.join(FIGD, name + ".pdf"))
    fig.savefig(os.path.join(FIGD, name + ".png"), dpi=300)
    bad = overlaps(fig)
    import matplotlib.pyplot as plt
    plt.close(fig)
    return bad


def figures(res, S):
    plt = plt_setup()
    size = (3.15, 1.25)
    issues = {}
    def new():
        fig, ax = plt.subplots(figsize=size, constrained_layout=True)
        return fig, ax
    # 1 efficiency vs σ
    fig, ax = new()
    rows = []
    xs = [float(c[2:]) for c in SIGS]
    for k in ORDER:
        ys = [S.get((k, c), {}).get("excess_j", (np.nan, np.nan)) for c in SIGS]
        if all(np.isnan(y[0]) for y in ys):
            continue
        ax.plot(xs, [y[0] for y in ys], marker="o", ms=2, color=COL[k], label=SHORT[k], lw=1.4 if k == "ours" else 0.8)
        rows += [{"scheme": NAMES[k], "sigma": x, "joint_excess_pct": y[0], "ci": y[1]} for x, y in zip(xs, ys)]
    ax.set_yscale("log"); ax.set_xlabel("consensus weight error σ"); ax.set_ylabel("excess, joint (%)")
    ax.legend(ncol=2, frameon=False, loc="center left", bbox_to_anchor=(1.0, 0.5), handlelength=1.2)
    issues["fig_efficiency"] = savefig(fig, "fig_efficiency", pd.DataFrame(rows))
    # 2 recovery after the drop
    fig, ax = new()
    rows = []
    for k, key, off in (("ours", ("F2", "ours", "drop"), W6), ("flashflow", ("F2b", "flashflow", "drop"), 0), ("peerflow", ("F2b", "peerflow", "drop"), 0),
                        ("sbws", ("F2b", "sbws", "drop"), 0)):
        os_ = res.get(key, [])
        if not os_:
            continue
        A = np.array([np.asarray(o["excess"][off:off + R2H], float) for o in os_])
        m = pd.Series(np.nanmean(A, 0)).rolling(6, min_periods=1).mean().values
        t = (np.arange(len(m)) - STEP) * 10 / 60
        ax.plot(t, 100 * m, color=COL[k], label=SHORT[k], lw=1.4 if k == "ours" else 0.8)
        rows += [{"scheme": NAMES[k], "min_after_drop": a, "excess_pct": 100 * b} for a, b in zip(t[::6], m[::6])]
    ax.axvline(0, color="k", lw=0.4, ls=":"); ax.set_yscale("log"); ax.set_xlabel("minutes after the drop"); ax.set_ylabel("excess (%)")
    ax.legend(frameon=False, loc="center left", bbox_to_anchor=(1.0, 0.5), handlelength=1.2)
    issues["fig_drop"] = savefig(fig, "fig_drop", pd.DataFrame(rows))
    # 3 12-h runs
    fig, ax = new()
    rows = []
    from . import r5
    c2 = r4.run(r5.c2_cfgs(), 11)
    for k, key, off in (("ours", ("F3", "ours", "long12"), W6), ("flashflow", ("C2", "flashflow", "long12"), 0), ("peerflow", ("C2", "peerflow", "long12"), 0)):
        os_ = res.get(key, []) if k == "ours" else c2.get(key, [])
        if not os_:
            continue
        A = np.array([np.asarray(o["excess_joint"][off:off + 12 * R1H], float) for o in os_])
        m = pd.Series(np.nanmean(A, 0)).rolling(36, min_periods=1).mean().values
        t = np.arange(len(m)) * 10 / 3600
        ax.plot(t, 100 * m, color=COL[k], label=SHORT[k], lw=1.4 if k == "ours" else 0.8)
        rows += [{"scheme": NAMES[k], "hours": a, "joint_excess_pct": 100 * b} for a, b in zip(t[::36], m[::36])]
    ax.set_xlabel("hours"); ax.set_ylabel("excess, joint (%)"); ax.set_yscale("log")
    ax.legend(frameon=False, loc="center left", bbox_to_anchor=(1.0, 0.5), handlelength=1.2)
    issues["fig_long"] = savefig(fig, "fig_long", pd.DataFrame(rows))
    # 4 capture
    fig, ax = new()
    rows = []
    for i, (nm, _) in enumerate(CAPS):
        v = ms([F.share(o, slice(W6 + R1H, None)) for o in res.get(("F4", nm), [])])
        ax.bar(i, v[0], yerr=v[1], color=COL["ours"], width=0.6, error_kw={"lw": 0.5, "capsize": 1})
        rows.append({"strategy": nm, "share_pct": v[0], "ci": v[1]})
    ax.axhline(9.94, color="k", lw=0.5, ls="--")
    ax.set_xticks(range(len(CAPS))); ax.set_xticklabels(["honest", "persist.", "bait-sw.", "extr. .2", "extr. .3"])
    ax.set_ylabel("accomplices' share (%)")
    issues["fig_capture"] = savefig(fig, "fig_capture", pd.DataFrame(rows))
    # 5 gaming
    fig, ax = new()
    rows = []
    short = {"drop φ=0.2": "drop .2", "drop φ=0.5": "drop .5", "selective DoS": "sel. DoS", "favour-new f=0.2": "fav .2", "favour-new f=0.5": "fav .5",
             "favour-new f=0.8": "fav .8", "geo spoof +50 ms": "geo +50", "none (fair share)": "none"}
    for i, (nm, _) in enumerate(GAMES):
        os_ = res.get(("F7", nm), [])
        v = ms([100 * np.nanmean(o["att_mid"][W6:]) for o in os_])
        ax.bar(i, v[0], yerr=v[1], color=COL["ours"], width=0.6, error_kw={"lw": 0.5, "capsize": 1})
        rows.append({"attack": nm, "middle_share_pct": v[0], "ci": v[1]})
    ax.axhline(5.0, color="k", lw=0.5, ls="--")
    ax.set_xticks(range(len(GAMES))); ax.set_xticklabels([short[g] for g, _ in GAMES], rotation=0, fontsize=4.6)
    ax.set_ylabel("attacker middle share (%)")
    issues["fig_gaming"] = savefig(fig, "fig_gaming", pd.DataFrame(rows))
    # 6 MirageFlow
    fig, ax = new()
    rows = []
    for j, (k, key) in enumerate((("ours", "ours"), ("flashflow", "flashflow"), ("sbws", "sbws"))):
        vals = []
        for n in (5, 20):
            os_ = res.get(("F8", key, n), [])
            sl = slice(W6, None) if k == "ours" else slice(3 * R1H, None)
            v = ms([F.share(o, sl) for o in os_])
            vals.append(v)
            rows.append({"scheme": NAMES[k], "cluster_n": n, "share_pct": v[0], "ci": v[1]})
        ax.bar(np.arange(2) + (j - 1) * 0.27, [v[0] for v in vals], width=0.25, color=COL[k], label=SHORT[k])
    ax.axhline(5.0, color="k", lw=0.5, ls="--"); ax.set_yscale("log")
    ax.set_xticks([0, 1]); ax.set_xticklabels(["n = 5", "n = 20"]); ax.set_ylabel("attacker share (%)")
    ax.legend(frameon=False, loc="center left", bbox_to_anchor=(1.0, 0.5), handlelength=1.0)
    issues["fig_mirageflow"] = savefig(fig, "fig_mirageflow", pd.DataFrame(rows))
    # 7 ablation
    fig, ax = new()
    rows = []
    abl = ablations(final_ov(checks=False))
    lbl = {"final": "final", "− band (no step limit)": "−band", "− median-of-means (k = 1)": "−MoM", "− geo-correction": "−geo",
           "− coverage fix": "−cover", "− log-utilisation (delay loss, η = 10)": "−logutil", "− committee-only probing (all relays probe)": "−committee"}
    for i, (nm, _) in enumerate(abl):
        a = osumm(res.get(("F9", nm, "σ=0.67"), []), "σ=0.67").get("excess_j", (np.nan, np.nan))
        b = osumm(res.get(("F9", nm, "drop"), []), "drop").get("excess_j", (np.nan, np.nan))
        ax.bar(i - 0.18, a[0], width=0.34, color=COL["ours"], label="static" if i == 0 else None)
        ax.bar(i + 0.18, b[0], width=0.34, color="#7fa3d6", label="after drop" if i == 0 else None)
        rows.append({"arm": nm, "static_joint_pct": a[0], "static_ci": a[1], "drop_joint_pct": b[0], "drop_ci": b[1]})
    ax.set_yscale("log"); ax.set_xticks(range(len(abl))); ax.set_xticklabels([lbl[n] for n, _ in abl], fontsize=4.6)
    ax.set_ylabel("excess, joint (%)"); ax.legend(frameon=False, loc="upper left", ncol=2, handlelength=1.0)
    issues["fig_ablation"] = savefig(fig, "fig_ablation", pd.DataFrame(rows))
    # 8 RTT CDF
    from ..metrics import LAT_EDGES
    fig, ax = new()
    rows = []
    for k, key in (("ours", ("F1", "ours", "σ=0.67")), ("flashflow", ("F1b", "flashflow", "σ=0.67"))):
        os_ = res.get(key, [])
        hs = [o["lat_hist_late"] for o in os_ if o.get("lat_hist_late") is not None]
        if not hs:
            continue
        h = np.sum(hs, 0)
        cdf = np.cumsum(h) / h.sum()
        ax.plot(LAT_EDGES[1:], cdf, color=COL[k], label=SHORT[k], lw=1.4 if k == "ours" else 0.8)
        rows += [{"scheme": NAMES[k], "rtt_s": x, "cdf": y} for x, y in zip(LAT_EDGES[1:][::4], cdf[::4])]
    ax.set_xscale("log"); ax.set_xlim(0.05, 100); ax.set_xlabel("circuit RTT (s), σ = 0.67"); ax.set_ylabel("CDF")
    ax.legend(frameon=False, loc="lower right", handlelength=1.2)
    issues["fig_rtt_cdf"] = savefig(fig, "fig_rtt_cdf", pd.DataFrame(rows))
    # 9 regret vs interval
    fig, ax = new()
    rg = pd.read_csv(os.path.join(OUT, "tab_a1_regret.csv")) if os.path.exists(os.path.join(OUT, "tab_a1_regret.csv")) else pd.DataFrame()
    rows = []
    if len(rg):
        for j, (nm, g) in enumerate(rg[rg.position == "middle"].groupby("run", sort=False)):
            x = [int(s.split()[0]) for s in g.interval]
            y = g["vs best relay with ≥ 0.01 % of capacity"].str.split(" ").str[0].astype(float).values
            ax.plot(x, y, marker="o", ms=2, label=nm, lw=0.9)
            rows += [{"run": nm, "interval_h": a, "regret": b} for a, b in zip(x, y)]
        ax.set_xscale("log"); ax.set_xticks([1, 3, 12]); ax.set_xticklabels(["1 h", "3 h", "12 h"])
    ax.set_xlabel("interval"); ax.set_ylabel("regret per update")
    ax.legend(frameon=False, loc="center left", bbox_to_anchor=(1.0, 0.5), handlelength=1.0, fontsize=4.5)
    issues["fig_regret"] = savefig(fig, "fig_regret", pd.DataFrame(rows))
    # 10 equilibrium gap over time (drop run)
    fig, ax = new()
    eg = pd.read_csv(os.path.join(OUT, "fig_eqgap.csv")) if os.path.exists(os.path.join(OUT, "fig_eqgap.csv")) else pd.DataFrame()
    rows = []
    if len(eg):
        for nm in ("static σ=0.67", "drop", "hourly switching (12 h)"):
            g = eg[eg.run == nm]
            if len(g):
                ax.plot(g.hours - 6, pd.Series(g.gap_pct.values).rolling(4, min_periods=1).mean(), label=nm, lw=0.9)
                rows += g.to_dict("records")
        ax.axvline(STEP * 10 / 3600, color="k", lw=0.4, ls=":")
        ax.set_xlim(-1, 2)
    ax.set_xlabel("hours after the warm-up"); ax.set_ylabel("Ψ − Ψ* (% of |Ψ*|)")
    ax.legend(frameon=False, loc="center left", bbox_to_anchor=(1.0, 0.5), handlelength=1.0)
    issues["fig_eqgap"] = savefig(fig, "fig_eqgap", pd.DataFrame(rows))
    json.dump(issues, open(os.path.join(FIGD, "overlap_check.json"), "w"), indent=1, ensure_ascii=False)
    return issues


# ---------------------------------------------------------------------------------------------- O2 tables
def tex_tables():
    from . import paper_tables as PT
    PT.LINES.clear(); PT.MACROS.clear()
    tabs = []
    spec = [("tab_f1_efficiency", "tab:f-eff", "Efficiency vs consensus error $\\sigma$ (10 seeds). Joint = excess over the joint optimum; late window = Ours hours 6--8 after the guard warm-up, baselines hours 3--4.", "F1"),
            ("tab_f2_dynamics", "tab:f-dyn", "Hourly switching and capacity drop (10 seeds).", "F2"),
            ("tab_f3_12h", "tab:f-long", "12-h hourly switching, excess per 3-h block (10 seeds).", "F3"),
            ("tab_f4_capture", "tab:f-capture", "Capture by dishonest choosers (10 seeds).", "F4"),
            ("tab_f5_rtt", "tab:f-rtt", "RTT tail vs FlashFlow, paired $t$-tests (10 seeds).", "F5"),
            ("tab_f6_guard_guessing", "tab:f-guess", "Guard guessing after linked circuits.", "F6"),
            ("tab_f7_gaming", "tab:f-gaming", "Gaming, attacker with 5\\% of capacity (5 seeds).", "F7"),
            ("tab_f8_mirageflow", "tab:f-mirage", "MirageFlow (5 seeds).", "F8"),
            ("tab_f9_ablation", "tab:f-ablation", "Ablation at $\\sigma=0.67$ (5 seeds).", "F9"),
            ("tab_f10_scaling", "tab:f-scaling", "Scaling (3 seeds).", "F10"),
            ("tab_a1_regret", "tab:a-regret", "Interval regret against the best fixed relay in hindsight.", "A1"),
            ("tab_a1_equilibrium_gap", "tab:a-gap", "Equilibrium gap and utilisation spread.", "A1g"),
            ("tab_a2_implied_loss", "tab:a-implied", "Implied-loss bias.", "A2"),
            ("tab_a3_probe_volume", "tab:a-probevol", "Probe-volume detectability.", "A3"),
            ("tab_a4_costs", "tab:a-costs", "Analytic real-network costs.", "A4")]
    for name, label, cap, tag in spec:
        p = os.path.join(OUT, name + ".csv")
        if not os.path.exists(p):
            continue
        df = pd.read_csv(p).fillna("")
        cols = list(df.columns)
        rows = [[PT.tex(str(v)) for v in r] for r in df.values.tolist()]
        tabs.append(PT.tex_table(label, cap, [PT.tex(c) for c in cols], rows, "l" * min(2, len(cols)) + "r" * max(0, len(cols) - 2)))
        # macros: every numeric "m ± h" cell, named Tag + row key + column key
        key_cols = [c for c in cols[:3] if df[c].dtype == object or c in ("relays", "cluster n", "linked circuits")]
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
                    nm = "Fin" + PT.mname(tag) + rk + PT.mname(c)[:30]
                    if nm in PT.MACROS:
                        continue
                    PT.macro(nm, m, f"final2/{name}.csv row {i} col '{c}'", h if not np.isnan(h) else None, d=3 if abs(m) < 1 else 2)
    path = os.path.join(OUT, "paper_tables.tex")
    with open(path, "w") as f:
        f.write("% Generated by python -m regretor.experiments.r4_report -- do not edit by hand. Final version only.\n% Needs \\usepackage{booktabs}.\n\n")
        f.write("\n".join(PT.LINES) + "\n\n" + "\n".join(tabs))
    print(f"wrote {path}: {len(PT.MACROS)} macros, {len(tabs)} tables")


# ---------------------------------------------------------------------------------------------- reducer + main
_red = F._reduce


def reduce_f2(path):
    """r3 reducer plus the full window log (regret sequences) and step maxima; F*_joint from the recomputed series (check
    C1b, fixed solver) when one exists for the run's environment sequence."""
    import pickle
    r = _red(path)
    if "error" in r:
        return r
    with open(path, "rb") as f:
        o = pickle.load(f)
    if "Fjoint" in o:
        import hashlib
        key = json.dumps({k: o["cfg"].get(k) for k in ("seed", "capacity", "clients", "adversary", "network", "time")}, sort_keys=True, default=str)
        fx = os.path.join(r4.OUT, "checks", "fjoint_fixed", hashlib.sha1(key.encode()).hexdigest()[:20] + ".npy")
        if os.path.exists(fx):
            Fj = np.load(fx)
            if len(Fj) == len(o["F"]):
                r["excess_joint"] = (np.asarray(o["F"], float) / Fj - 1).astype(np.float32)
    wl = (o.get("scheme_stats") or {}).get("wlog") or []
    if wl and any("rg_mid" in w for w in wl):
        r["_wlog"] = [{k: w[k] for k in ("rg_mid", "rg_exit") if k in w} for w in wl]
    st = [w["step_mid"] for w in wl if "step_mid" in w] + [w["step_exit"] for w in wl if "step_exit" in w]
    if st:
        r["step_max"] = (max(s[0] for s in st), max(s[1] for s in st))
    if wl and "psi_star" in wl[0]:
        r["psi_star"] = np.array([w.get("psi_star", np.nan) for w in wl], float)
        r["util_spread"] = np.array([w.get("util_spread", np.nan) for w in wl], float)
    return r


F._reduce = reduce_f2


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--jobs", type=int, default=11)
    a = ap.parse_args()
    items = ["F1", "F2", "F3", "F4", "F7", "F8", "F9", "F10"]
    res = r4.run(r4.f_groups(a.jobs, items), a.jobs)
    MD.append(f"# Final campaign (Phase 2, after checks C1–C7)\n\nFinal version: `{r4.SCO}` + `{final_ov()}`\n\n"
              "F1, F2, F4 and A1 (static, drop, capture) use this version, including the share floor adopted by check C5. F3 (12 h), F7 "
              "(gaming), F8 (MirageFlow), F9 (ablation) and F10 (scaling) use the version before the checks (identical except "
              "share_floor), as the checks specified. Joint excess uses F*_joint recomputed with the fixed solver (check C1b). Checks: "
              "results/data/final2/checks/.\n")
    S = f1(res)
    f2(res, S)
    f3(res)
    f4(res)
    f5(S)
    f6(res)
    f7(res)
    f8(res)
    f9(res)
    f10(res)
    a1(res)
    a2(res)
    a3(res)
    a4()
    open(os.path.join(OUT, "CAMPAIGN_REPORT.md"), "w").write("\n".join(MD) + "\n")
    issues = figures(res, S)
    print("figure overlap check:", {k: len(v) for k, v in issues.items()})
    tex_tables()


if __name__ == "__main__":
    main()
