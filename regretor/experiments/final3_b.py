"""Final round, Phase B: campaign groups, run, checkpoint 3, report, figures, paper tables, paper_numbers inputs.

python -m regretor.experiments.final3 --item B1      # F1, F2 (headline)
python -m regretor.experiments.final3 --item CK3
python -m regretor.experiments.final3 --item B2      # F4, F3, F7, F8, S, F9, F10
python -m regretor.experiments.final3 --item Breport
"""
import json
import os

import numpy as np
import pandas as pd

from . import final as F
from . import final3 as T
from . import r3
from . import r4
from . import r4_report as RR
from . import r5 as C
from . import r6 as P
from . import r7 as R7

W6, R1H, R2H, R4H, R6H, R12H, STEP = T.W6, T.R1H, T.R2H, T.R4H, T.R6H, T.R12H, T.STEP
S10, S5, S3 = T.S10, T.S5, T.S3
ms, cell, md_table, save, state, set_state = T.ms, T.cell, T.md_table, T.save, T.state, T.set_state
OUT, FIGD = T.OUT, T.FIGD
SIGS = ["σ=0", "σ=0.25", "σ=0.5", "σ=0.67"]
BK = [k for k, _, _ in P.BASES]
NAMES = dict(P.NAMES, final="Ours (FINAL)", delay="Ours (DELAY-ONLY)")
REG, CHK = dict(r4.REG), {"step_log": True}
favp, INFL = T.favp, P.INFL
GAMES = [("drop φ=0.2", {"kind": "drop_fraction", "frac": 0.05, "phi": 0.2}), ("drop φ=0.5", {"kind": "drop_fraction", "frac": 0.05, "phi": 0.5}),
         ("selective DoS", {"kind": "selective_dos", "frac": 0.05}),
         ("favour-new f=0.5", {"kind": "favor_new", "frac": 0.05, "favor_f": 0.5}), ("favour-new f=0.8", {"kind": "favor_new", "frac": 0.05, "favor_f": 0.8}),
         ("favour probes a=0.8", favp(0.8)), ("favour probes a=0.9", favp(0.9)), ("favour probes a=0.95", favp(0.95)), ("favour probes a=0.99", favp(0.99)),
         ("geo spoof +50 ms", {"kind": "passive", "frac": 0.05, "geo_spoof_ms": 50.0}), ("baseline inflation +150 ms (first 2 h)", INFL),
         ("MirageFlow n=20 + favour probes a=0.95", T.COMBO), ("none (fair share)", T.PASSIVE)]
GSHORT = {"drop φ=0.2": "drop .2", "drop φ=0.5": "drop .5", "selective DoS": "DoS", "favour-new f=0.5": "new .5", "favour-new f=0.8": "new .8",
          "favour probes a=0.8": "prb .8", "favour probes a=0.9": "prb .9", "favour probes a=0.95": "prb .95", "favour probes a=0.99": "prb .99",
          "geo spoof +50 ms": "geo", "baseline inflation +150 ms (first 2 h)": "infl.", "MirageFlow n=20 + favour probes a=0.95": "MF+prb",
          "favour tests": "tests", "none (fair share)": "none"}
CAPS = [("honest", {"beta_ch": 0.0}), ("persistent", {"byz_strategy": "persistent"}), ("bait-and-switch", {"byz_strategy": "bait_switch"}),
        ("extreme β=0.2", {"byz_strategy": "extreme"}), ("extreme β=0.3", {"byz_strategy": "extreme", "beta_ch": 0.3})]


def fo():
    return T.final_ov()


def do():
    return T.delay_only_ov()


def same():
    return fo() == do()


def games():
    g = list(GAMES)
    if fo().get("reading") == "anchored" or fo().get("cap_mode"):
        g.insert(-1, ("favour tests", T.FAVT))
    return g


def ablations(ov):
    """F9: remove one part at a time."""
    base = {k: v for k, v in ov.items()}
    a = [("final", ov),
         ("− leg-only reading (whole probe path)", {k: v for k, v in base.items() if k != "pm_leg_only"}),
         ("− coordinate cap on the baseline", dict(base, pm_cap=False)),
         ("− step limit (band)", dict({k: v for k, v in base.items() if k != "ref_clip"}, ref_theta_guard=20.0, ref_theta_middle=20.0)),
         ("− median-of-means (k = 1)", dict(base, mom_k=1)),
         ("− coverage", {k: v for k, v in base.items() if k != "cover_r"}),
         ("− logarithmic cost (delay loss, η = 10)", dict({k: v for k, v in base.items() if k not in ("loss", "logdelay")}, eta=10.0)),
         ("− committee-only probing (all relays probe)", dict(base, committee_size=20000))]
    if not same():
        a.append(("− cap / anchoring (= DELAY-ONLY)", do()))
    return a


ABL_SHORT = ["final", "−leg", "−bcap", "−step", "−MoM", "−cover", "−log", "−cmte", "−anch"]


# ---------------------------------------------------------------------------------------------- groups
def groups(tags):
    f, d = fo(), do()
    g = []
    vers = [("final", f)] + ([] if same() else [("delay", d)])
    if "F1" in tags:
        for c in SIGS:
            for nm, ov in vers:
                if nm == "final":
                    logs = dict(REG, list_log=True, idle_log=True, implied_log_from=W6) if c == "σ=0.67" else \
                        (dict(REG, idle_log=True) if c == "σ=0" else dict(CHK, idle_log=True))
                else:
                    logs = dict(CHK)
                g += [(("F1", nm, c), T.tcfg(ov, c, sd, logs=logs)) for sd in S10]
    if "F1b" in tags:
        for c in SIGS:
            for k in BK:
                g += [(("F1b", k, c), T.base_std(k, c, sd)) for sd in S10]
    if "F2" in tags:
        for c in ("switch", "drop"):
            for nm, ov in vers:
                g += [(("F2", nm, c), T.tcfg(ov, c, sd, logs=REG if nm == "final" else CHK)) for sd in S10]
    if "F2b" in tags:
        for c in ("switch", "drop"):
            for k in BK:
                g += [(("F2b", k, c), T.base_std(k, c, sd)) for sd in S10]
    if "F4" in tags:
        for nm, a in CAPS:
            logs = dict(REG, drift_log=True, implied_log_from=W6) if nm == "extreme β=0.2" else dict(CHK, drift_log=True)
            g += [(("F4", nm), T.ours(f, ("cap", a), sd, logs=logs)) for sd in S10]
    if "F3" in tags:
        g += [(("F3", "final"), T.ours(f, "long12", sd, logs=REG)) for sd in S5]
        for k in ("flashflow", "ff1h", "peerflow"):
            g += [(("F3b", k), T.base_long(k, sd)) for sd in S5]
    if "F7" in tags:
        for nm, a in games():
            g += [(("F7", nm), T.ours(f, ("adv", a), sd, logs=dict(CHK, implied_log_from=W6))) for sd in S5]
    if "F8" in tags:
        from . import eval as E
        from . import fix as X
        for n in (5, 20):
            mf = {"kind": "mirageflow", "frac": 0.05, "cluster_n": n}
            g += [(("F8", "final", n), T.ours(f, ("adv", mf), sd, logs=CHK)) for sd in S5]
            for b, extra in (("flashflow", [X.OWN]), ("sbws", [{"sbws": {"avg_days": 5.0}}, X.OWN])):
                g += [(("F8", b, n), F.build(r4.SC, E.base(R4H, latency=False), F.S067, {"adversary": mf}, *extra, seed=sd, scheme=b)) for sd in S5]
    if "S" in tags:
        for cv in ("isotonic", "low", "high"):
            for c in ("σ=0.67", "switch", "drop"):
                g += [(("S", cv, "final", c), T.tcfg(f, c, sd, curve=cv)) for sd in S5]
                g += [(("S", cv, "flashflow", c), T.base_std("flashflow", c, sd, curve=cv)) for sd in S5]
    if "F9" in tags:
        for nm, a in ablations(f):
            g += [(("F9", nm, c), T.tcfg(a, c, sd)) for c in ("σ=0.67", "drop") for sd in S3]
    if "F10" in tags:
        for n in (1500, 3000):
            scale, sov = r4.O.scale_ov(n)
            for c in ("σ=0.67", "drop"):
                g += [(("F10", n, "final", c), T.ours(f, c, sd, scale=scale, extra=(sov,))) for sd in S3]
            for c_, cf in r4.r3_d3_ff(n):
                g.append((("F10", n, "flashflow", c_), cf))
    return g


ALL = ["F1", "F1b", "F2", "F2b", "F4", "F3", "F7", "F8", "S", "F9", "F10"]


def run_tags(tags, jobs):
    for t in tags:
        sub = groups([t])
        print(f"--- {t}: {len(sub)} configs", flush=True)
        T.run(sub, jobs)


def b1(jobs):
    run_tags(["F1", "F2", "F1b", "F2b"], jobs)


def b2(jobs):
    run_tags(["F4", "F3", "F7", "F8", "S", "F9", "F10"], jobs)


def b2a(jobs):
    run_tags(["F4", "F3", "F7", "F8"], jobs)


def b2b(jobs):
    run_tags(["S", "F9", "F10"], jobs)


def results(tags):
    return T.run(groups(tags), 11)


# ---------------------------------------------------------------------------------------------- summaries
def headline(res):
    S = {}
    for c in SIGS:
        for nm in ("final", "delay"):
            os_ = res.get(("F1", nm if not (nm == "delay" and same()) else "final", c), [])
            S[(nm, c)] = T.osum(os_, c) if os_ else {}
        for k in BK:
            S[(k, c)] = T.bsum(res.get(("F1b", k, c), []), c)
    for c in ("switch", "drop"):
        for nm in ("final", "delay"):
            os_ = res.get(("F2", nm if not (nm == "delay" and same()) else "final", c), [])
            S[(nm, c)] = T.osum(os_, c) if os_ else {}
        for k in BK:
            S[(k, c)] = T.bsum(res.get(("F2b", k, c), []), c)
    return S


ORDER = ["final", "delay"] + BK


def eff(S, conds, ref="final"):
    rows = []
    for k in ORDER:
        if k == "delay" and same():
            continue
        for c in conds:
            s = S.get((k, c))
            if not s:
                continue
            r = {"scheme": NAMES[k], "condition": c, "excess, joint (%)": cell(s.get("excess_j")),
                 "RTT > 25 s (%)": cell(s.get("overloaded h3-4"), 3), "p90 RTT (s)": cell(s.get("p90 h3-4"), 3),
                 "mean RTT (s)": cell(s.get("rtt_mean"), 3), "excess, delay (%)": cell(s.get("excess_d")), "excess, old (%)": cell(s.get("excess"))}
            if c == "drop":
                r["recovery, 5 %-absolute old (min) [seeds] (headline)"] = s.get("rec_c5", "")
                r["recovery joint / old (min) [seeds]"] = f"{s.get('rec_j', '')} / {s.get('rec_o', '')}"
            if k != ref and (ref, c) in S and S[(ref, c)]:
                dd, p = r4.paired(S[(ref, c)].get("_seeds_j", {}), s.get("_seeds_j", {}))
                r["FINAL − scheme, joint"] = f"{dd:+.2f} pp, p = {p:.3f}"
            rows.append(r)
    return pd.DataFrame(rows).fillna("")


def score_headline(S, res_attacks=None):
    """Checkpoint 3: FINAL's headline (report seeds) against FlashFlow (both), PeerFlow and Tor, on the pilot targets."""
    f = lambda c: S.get(("final", c), {})
    rows = []
    for k in BK:
        s = S.get((k, "σ=0.67"), {})
        sw = S.get((k, "switch"), {})
        d = S.get((k, "drop"), {})
        rows.append({"reference": NAMES[k], "static joint (%)": cell(s.get("excess_j")), "RTT > 25 s static (%)": cell(s.get("overloaded h3-4"), 3),
                     "switching joint (%)": cell(sw.get("excess_j")), "drop 30–60 joint (%)": cell(d.get("excess_j")),
                     "recovery old [seeds]": d.get("rec_o", "")})
    ref = pd.DataFrame(rows)
    s, sw, d = f("σ=0.67"), f("switch"), f("drop")
    ffs, ff1 = S.get(("flashflow", "σ=0.67"), {}), S.get(("ff1h", "switch"), {})
    sc = {}
    if s and ffs:
        dj = s["excess_j"][0] - ffs["excess_j"][0]
        dd, p = r4.paired(s.get("_seeds_j", {}), ffs.get("_seeds_j", {}))
        sc["static joint vs FlashFlow 24 h"] = f"{cell(s['excess_j'])} vs {cell(ffs['excess_j'])} ({dj:+.2f} pp; paired p = {p:.3f}): {T.colour(dj, 0.3, 2.0)}"
        t, tf = s.get("overloaded h3-4", (np.nan,))[0], ffs.get("overloaded h3-4", (np.nan,))[0]
        sc["RTT > 25 s static vs FlashFlow 24 h"] = f"{t:.3f} vs {tf:.3f} %: {'green' if t <= tf + 1e-9 else ('amber' if t <= 2 * tf + 1e-9 else 'red')}"
    if sw and ff1:
        dd = sw["excess_j"][0] - ff1["excess_j"][0]
        sc["switching joint vs FlashFlow hourly"] = f"{cell(sw['excess_j'])} vs {cell(ff1['excess_j'])} ({dd:+.2f} pp): {'green' if dd < 0 else ('amber' if dd <= 1 else 'red')}"
    if d:
        os_ = res_attacks.get(("F2", "final", "drop"), []) if res_attacks else []
        # registered rule (amendment 4): common 5 %-absolute recovery on the old metric; R-rel / R-abs reported alongside
        rr = [T.rec_c5(np.asarray(o["excess"], float), W6 + STEP) for o in os_]
        mx = max(rr) if rr and all(np.isfinite(rr)) else np.nan
        mn = float(np.mean(rr)) if rr and all(np.isfinite(rr)) else np.nan
        both = T.rec_both(os_, W6 + STEP, "excess").split("; 5 %-abs")[0] if os_ else ""
        sc["recovery, 5 %-absolute old (headline)"] = (
            (f"mean {mn:.1f} min, worst seed {mx:.1f} min [{sum(np.isfinite(rr))}/{len(rr)}]: {T.colour(mx, 20, 45)}" if np.isfinite(mx)
             else f"never in {sum(~np.isfinite(rr))}/{len(rr)} seeds: red") + (f" (alongside: {both})" if both else ""))
    oh, parts = T.overhead_pct(fo())
    sc["overhead"] = f"{oh:.3f} % (probes {parts['probe']:.3f}, tests {parts['test']:.3f}, agreement {parts['agreement']:.4f}): {T.colour(oh, 0.3, 0.6)}"
    return ref, sc


def ck3(jobs):
    res = results(["F1", "F1b", "F2", "F2b"])
    S = headline(res)
    ref, sc = score_headline(S, res)
    hd = eff(S, ["σ=0.67", "switch", "drop"])
    txt = ["\n## CHECKPOINT 3 — FINAL headline on report seeds 3000–3009 (95 % CIs), scored on the pilot targets\n", f"FINAL = `{fo()}`\n",
           md_table(hd), "\nTargets (attack targets are scored in the campaign report from F7/F8):\n",
           "\n".join(f"- {k}: {v}" for k, v in sc.items()) + "\n"]
    open(os.path.join(OUT, "PILOT_REPORT.md"), "a").write("\n".join(txt) + "\n")
    print("\n".join(txt), flush=True)


# ---------------------------------------------------------------------------------------------- report
MD = []


def add(title, df, note=""):
    MD.append(f"\n## {title}\n")
    if note:
        MD.append(note + "\n")
    MD.append(md_table(df))


def lat_p(os_, q):
    hs = [o["lat_hist_late"] for o in os_ if o.get("lat_hist_late") is not None]
    return ms([r3.lat_q(h, q) for h in hs]) if hs else (np.nan, np.nan), {o["cfg"]["seed"]: r3.lat_q(o["lat_hist_late"], q) for o in os_
                                                                          if o.get("lat_hist_late") is not None}


def f5(res):
    rows = []
    for c, ko, kb in (("σ=0.67", ("F1", "final", "σ=0.67"), "F1b"), ("switch", ("F2", "final", "switch"), "F2b")):
        o_ = res.get(ko, [])
        for k in ("flashflow", "vanilla"):
            b_ = res.get((kb, k, c), [])
            r = {"condition": c, "vs": NAMES[k]}
            for q in (0.5, 0.9, 0.99):
                (mo, so), po = lat_p(o_, q)
                (mb, sb), pb = lat_p(b_, q)
                dd, p = r4.paired(po, pb)
                r[f"p{int(q * 100)} Ours / {k} (s)"] = f"{mo:.3f} ± {so:.3f} / {mb:.3f} ± {sb:.3f}"
                r[f"p{int(q * 100)} diff"] = f"{1000 * dd:+.1f} ms, p = {p:.3f}"
            so_, sb_ = r3.rtt_summary(o_), r3.rtt_summary(b_)
            dd, p = r4.paired(so_.get("_over h3-4", {}), sb_.get("_over h3-4", {}))
            r["RTT > 25 s Ours / other (%)"] = f"{cell(so_.get('overloaded h3-4'), 3)} / {cell(sb_.get('overloaded h3-4'), 3)}"
            r["> 25 s diff"] = f"{dd:+.3f} pp, p = {p:.3f}"
            rows.append(r)
    return pd.DataFrame(rows)


def f4(res):
    hon = res.get(("F4", "honest"), [])
    rows = []
    for nm, _ in CAPS:
        os_ = res.get(("F4", nm), [])
        sl = slice(W6 + R1H, None)
        r = {"strategy": nm, "seeds": len(os_), "accomplices' share (%)": cell(ms([F.share(o, sl) for o in os_])),
             "accomplices' capacity (%)": f"{F.cap_of(os_):.2f}" if os_ else "–",
             "excess, joint (%)": cell(ms([100 * float(np.nanmean(o["excess_joint"][sl])) for o in os_])),
             "excess, delay (%)": cell(ms([100 * float(np.nanmean(o["excess_delay"][sl])) for o in os_])) if os_ and "excess_delay" in os_[0] else "",
             "excess, old (%)": cell(ms([100 * float(np.nanmean(o["excess"][sl])) for o in os_]))}
        dc = [P.drift_both(o) for o in os_]
        dc = [x for x in dc if x]
        if dc:
            r["honest-majority failures (% of updates), max over seeds"] = f"{100 * max(x['maj'] for x in dc):.2f}"
        st = [np.asarray(o.get("_steps", []), float) for o in os_]
        n = sum(len(x) for x in st)
        thp = float(fo().get("ref_theta_middle", 0.25))
        r["movement bound: updates over e^θp / updates"] = f"{int(sum(np.sum(x > thp + 1e-9) for x in st))}/{n}" if n else "–"
        rows.append(r)
    _ = hon
    return pd.DataFrame(rows).fillna("")


def f6(res):
    e67 = res.get(("F1", "final", "σ=0.67"), [])
    if not e67 or "guess" not in e67[0]:
        return pd.DataFrame()
    return pd.DataFrame([{"linked circuits": n, "guard guessed, Ours (%)": cell(ms([100 * o["guess"].loc[n, "top1"] for o in e67])),
                          "Tor fixed weights (%)": f"{100 * np.mean([o['guess'].loc[n, 'vanilla_top1'] for o in e67]):.2f}"} for n in (200, 1000)])


def f3(res):
    rows = []
    for k, key, off in (("final", ("F3", "final"), W6), ("flashflow", ("F3b", "flashflow"), 0), ("ff1h", ("F3b", "ff1h"), 0),
                        ("peerflow", ("F3b", "peerflow"), 0)):
        os_ = res.get(key, [])
        for met, fld in (("joint", "excess_joint"), ("delay", "excess_delay"), ("old", "excess")):
            if not os_ or fld not in os_[0]:
                continue
            r = {"scheme": NAMES[k], "metric": met, "first switch to end (%)": cell(ms([100 * np.nanmean(o[fld][off + C.FIRST:off + R12H]) for o in os_]))}
            for h in (0, 3, 6, 9):
                r[f"{h}–{h + 3} h (%)"] = cell(ms([100 * np.nanmean(o[fld][off + h * R1H:off + (h + 3) * R1H]) for o in os_]))
            rows.append(r)
    return pd.DataFrame(rows)


def f7(res):
    rows = []
    pas = res.get(("F7", "none (fair share)"), [])
    pm, pe = T.att_shares(pas)
    for nm, _ in games():
        os_ = res.get(("F7", nm), [])
        sl = slice(2 * R1H, None) if nm.startswith("baseline inflation") else slice(W6, None)
        m, e = T.att_shares(os_, sl)
        rows.append({"attack": nm, "window": "hours 2–8" if nm.startswith("baseline inflation") else "hours 6–8",
                     "middle share (%)": cell(m), "exit share (%)": cell(e), "max ratio to fair share": f"{max(m[0] / pm[0], e[0] / pe[0]):.2f}",
                     "excess, joint (%)": cell(ms([100 * float(np.nanmean(o["excess_joint"][sl])) for o in os_])),
                     "attacker capacity (%)": f"{F.cap_of(os_):.2f}" if os_ else "–"})
    return pd.DataFrame(rows)


def f8(res):
    rows = []
    for n in (5, 20):
        for k, nm in (("final", "Ours (FINAL)"), ("flashflow", "FlashFlow (24 h), own guards"), ("sbws", "Tor (sbws, 5-day), own guards")):
            os_ = res.get(("F8", k, n), [])
            sl = slice(W6 if k == "final" else 3 * R1H, None)
            m, e = T.att_shares(os_, sl)
            rows.append({"cluster n": n, "scheme": nm, "attacker share (%)": cell(ms([F.share(o, sl) for o in os_])),
                         "middle / exit (%)": f"{cell(m)} / {cell(e)}", "attacker capacity (%)": f"{F.cap_of(os_):.2f}" if os_ else "–"})
    return pd.DataFrame(rows)


def sens(res, S):
    rows = []
    for cv in ("central", "isotonic", "low", "high"):
        for c in ("σ=0.67", "switch", "drop"):
            if cv == "central":
                so, sf = S.get(("final", c), {}), S.get(("flashflow", c), {})
            else:
                so, sf = T.osum(res.get(("S", cv, "final", c), []), c), T.bsum(res.get(("S", cv, "flashflow", c), []), c)
            rows.append({"curve": T.CURVE_LABEL[cv], "seeds": 10 if cv == "central" else 5, "condition": c,
                         "FINAL joint (%)": cell(so.get("excess_j")), "FlashFlow 24 h joint (%)": cell(sf.get("excess_j")),
                         "FINAL / FlashFlow RTT > 25 s (%)": f"{cell(so.get('overloaded h3-4'), 3)} / {cell(sf.get('overloaded h3-4'), 3)}",
                         "FINAL / FlashFlow delay (%)": f"{cell(so.get('excess_d'))} / {cell(sf.get('excess_d'))}",
                         "FINAL recovery old [seeds]": so.get("rec_o", "") if c == "drop" else ""})
    return pd.DataFrame(rows)


def f9(res):
    rows = []
    for nm, _ in ablations(fo()):
        a = T.osum(res.get(("F9", nm, "σ=0.67"), []), "σ=0.67")
        d = T.osum(res.get(("F9", nm, "drop"), []), "drop")
        rows.append({"arm": nm, "static joint (%)": cell(a.get("excess_j")), "static RTT > 25 s (%)": cell(a.get("overloaded h3-4"), 3),
                     "static delay / old (%)": f"{cell(a.get('excess_d'))} / {cell(a.get('excess'))}",
                     "drop joint / old (%)": f"{cell(d.get('excess_j'))} / {cell(d.get('excess'))}",
                     "recovery old (min) [seeds]": d.get("rec_o", "")})
    return pd.DataFrame(rows)


def f10(res):
    rows = []
    for n in (1500, 3000):
        for c in ("σ=0.67", "drop"):
            o_ = T.osum(res.get(("F10", n, "final", c), []), c)
            f_ = T.bsum(res.get(("F10", n, "flashflow", c), []), c)
            for nm, s_ in (("Ours (FINAL)", o_), ("FlashFlow (24 h)", f_)):
                rows.append({"relays": n, "condition": c, "scheme": nm, "joint (%)": cell(s_.get("excess_j")), "old (%)": cell(s_.get("excess")),
                             "recovery old [seeds]": s_.get("rec_o", "") if c == "drop" else ""})
    return pd.DataFrame(rows)


def a2(res):
    runs = [("static σ=0.67", res.get(("F1", "final", "σ=0.67"), []))] + [(nm, res.get(("F7", nm), [])) for nm, _ in games()] + \
           [("extreme capture β=0.2", res.get(("F4", "extreme β=0.2"), []))]
    rows = []
    for nm, os_ in runs:
        for pos in ("mid", "exit"):
            try:
                st = r3.implied_stats(os_, pos)
            except Exception:                    # noqa: BLE001
                continue
            if np.isnan(st["mean"][0]):
                continue
            rows.append({"run": nm, "position": pos, "mean |Eℓ̃ − ℓ|": cell(st["mean"], 3), "share-weighted": cell(st["wmean"], 3),
                         "attacked relays: mean (Eℓ̃ − ℓ)": cell(st["A"], 3)})
    return pd.DataFrame(rows)


def a4_costs():
    ov = fo()
    k = int(ov.get("mom_k", 1))
    ao = r3.overhead(100, 1000, k)
    oh, parts = T.overhead_pct(ov)
    nrel = len(pd.read_csv(os.path.join(T.ROOT, "regretor", "data", "network.csv")))
    leaf = 64
    path = 32 * int(np.ceil(np.log2(nrel)))
    hop = leaf + path
    circ = 2 * hop + 3 * hop + 64
    rows = [{"quantity": "probe share of relay-carried traffic (%)", "value": f"{parts['probe']:.3f}"},
            {"quantity": "speed / spare-capacity test share (%)", "value": f"{parts['test']:.4f}"},
            {"quantity": "agreement share (%) (200 members × 41.2 KB/s)", "value": f"{parts['agreement']:.4f}"},
            {"quantity": "total overhead (%)", "value": f"{oh:.3f}"},
            {"quantity": "probes sent per member (KB/s), middle / exit", "value": f"{ao['KBps_sent_per_member_mid']} / {ao['KBps_sent_per_member_exit']}"},
            {"quantity": "probe traffic received per probed relay (KB/s), mean / max", "value": f"{ao['KBps_received_per_relay_mean']} / {ao['KBps_received_per_relay_max']}"},
            {"quantity": "agreement: KB/s per member / latency per 150-s period", "value": "41.2 / 4.9 s (interactive consistency, 100 members per position; final2 A4)"},
            {"quantity": f"client proof per circuit (Merkle leaf {leaf} B + path {path} B per hop; guard, middle, exit ×3 for the exit; 64-B signature)",
             "value": f"{circ / 1e3:.2f} KB ({int(np.ceil(circ / 509))} cells)"}]
    rows += RR.real_ratio(k)
    if ov.get("reading") == "anchored":
        tr = T.a6_traffic()
        rows.append({"quantity": "spare-capacity tests (15 circuits × 1.1 MB/s, 30 s, daily): share at ρ = 0.5 (%)",
                     "value": tr.iloc[1]["share of relay-carried bytes (%)"]})
        rows.append({"quantity": "relays whose spare at ρ = 0.5 exceeds 16.5 MB/s (%) / their capacity (%)",
                     "value": f"{tr.iloc[1]['relays whose spare exceeds 15 circuits × 1.1 MB/s (%)']} / {tr.iloc[1]['capacity on those relays (%)']}"})
    return pd.DataFrame(rows)


def check_cached(res):
    """Baseline excess under the curve vs the cached curve-free run, one seed (FlashFlow, static σ = 0.67)."""
    import pickle
    try:
        new = [o for o in res.get(("F1b", "flashflow", "σ=0.67"), []) if o["cfg"]["seed"] == 3000][0]
        old_cfg = P.cached_base("flashflow", "σ=0.67", 3000)
        T.run([(("chk",), old_cfg)], 11)
        from . import common
        pk = os.path.join(common.CACHE, common._key(old_cfg) + ".pkl")
        old = pickle.load(open(pk, "rb"))
        same_ = bool(np.allclose(np.asarray(old["excess"][:R4H]), np.asarray(new["excess"][:R4H]), equal_nan=True))
        return f"FlashFlow seed 3000 static σ = 0.67: excess series {'identical' if same_ else 'DIFFERENT'} with and without the curve"
    except Exception as e:                       # noqa: BLE001
        return f"check not run ({e})"


def breport(jobs):
    tags = ALL
    res = T.run(groups(tags), jobs)
    P.chosen_ov = fo
    st = state()
    S = headline(res)
    MD.clear()
    MD.append(f"# Final campaign (central curve: Shadow's smooth spline)\n\nFINAL = `{r4.SCO}` + `{fo()}`\n\nSelection: {st.get('final_why')}\n\n"
              f"DELAY-ONLY = `{do()}`{' (identical to FINAL)' if same() else ''}\n\nBaselines rerun with the central curve. "
              f"{check_cached(res)}. Joint (quadratic) excess first, then tails, then delay excess D/D* − 1, then the old metric.\n")
    f1 = eff(S, SIGS); save("tab_f1_efficiency", f1); add("F1 Efficiency vs σ (10 seeds)", f1, "Ours: hours 6–8 after the 6-h warm-up; baselines: hours 3–4 of 4 h.")
    f2 = eff(S, ["switch", "drop"]); save("tab_f2_dynamics", f2)
    add("F2 Aligned hourly switching and capacity drop (10 seeds; guards fixed in the measurement phase)", f2,
        "Recovery (headline, registered amendment 4): minutes until the smoothed (1-min) old-metric excess falls below 5 % and stays "
        "below it to the end of the run, else 'never'. Reported alongside: R-rel (stays within 1.5× its mean over the 30 min before the "
        "drop) and R-abs (within max(1.5× pre-drop, pre-drop + 2 pp)).")
    hd = headline_table(S, res); save("tab_headline", hd); add("Headline (main.tex Table 1 layout)", hd)
    t4 = f4(res); save("tab_f4_capture", t4); add("F4 Capture (10 seeds; 6 h after the warm-up)", t4)
    t5 = f5(res); save("tab_f5_rtt", t5); add("F5 RTT distribution vs FlashFlow (24 h) and Tor fixed weights (paired, 10 seeds)", t5)
    t6 = f6(res); save("tab_f6_guard_guessing", t6); add("F6 Guard guessing (σ = 0.67)", t6)
    t3 = f3(res); save("tab_f3_12h", t3); add("F3 12-h aligned hourly switching (5 seeds)", t3)
    t7 = f7(res); save("tab_f7_gaming", t7); add("F7 Gaming (5 seeds; attacker 5 % of relays; favour probes false-alarm 0.1)", t7)
    t8 = f8(res); save("tab_f8_mirageflow", t8); add("F8 MirageFlow (5 seeds)", t8)
    ts = sens(res, S); save("tab_sensitivity_curves", ts); add("S Sensitivity to the queue curve (FINAL and FlashFlow 24 h)", ts)
    t9 = f9(res); save("tab_f9_ablation", t9); add("F9 Ablation of FINAL (3 seeds)", t9, "'− coverage' also disables the share floor.")
    t10 = f10(res); save("tab_f10_scaling", t10); add("F10 Scaling (3 seeds)", t10)
    tc = R7.theory_checks({((k_[0], "ours") + tuple(k_[2:]) if k_[0] in ("F1", "F2", "F8") and k_[1] == "final" else k_): v for k_, v in res.items()
                           if k_[0] in ("F4", "F7", "F8") or (k_[0] in ("F1", "F2") and k_[1] == "final")}, fo())
    save("tab_t_bounds", tc); add("Per-update movement bound (every FINAL run with step logs)", tc)
    P.MD = MD
    P.SIGS = SIGS
    _a1(res)
    ta2 = a2(res); save("tab_a2_implied_loss", ta2); add("A2 (analysis) Implied-loss bias", ta2)
    ta4 = a4_costs(); save("tab_a4_costs", ta4); add("A4 (analysis) Real-network costs", ta4)
    _c7(res)
    open(os.path.join(OUT, "CAMPAIGN_REPORT.md"), "w").write("\n".join(MD) + "\n")
    for nm in ("CURVES", "PILOT_REPORT", "A1_REPORT", "A2_REPORT", "A3_REPORT", "A4_REPORT", "A5_REPORT", "A6_REPORT", "SELECTION"):
        p = os.path.join(OUT, nm + ".md")
        if os.path.exists(p):
            open(os.path.join(OUT, "CAMPAIGN_REPORT.md"), "a").write("\n\n" + open(p).read())
    from . import final3_fig as FG
    FG.figures(res, S)
    FG.tex()
    print("Breport done", flush=True)


def _a1(res):
    old = {k_: v for k_, v in res.items()}
    alias = dict(old)
    alias[("F1", "ours", "σ=0.67")] = res.get(("F1", "final", "σ=0.67"), [])
    alias[("F1", "ours", "σ=0")] = res.get(("F1", "final", "σ=0"), [])
    alias[("F3", "ours")] = res.get(("F3", "final"), [])
    alias[("F2", "ours", "drop")] = res.get(("F2", "final", "drop"), [])
    P.A1(alias)


def _c7(res):
    alias = {("F1", "ours", c): res.get(("F1", "final", c), []) for c in ("σ=0", "σ=0.67")}
    P.C7(alias)


def headline_table(S, res):
    cols = [("final", "Ours (FINAL)")] + ([] if same() else [("delay", "Ours (DELAY-ONLY)")]) + [(k, P.NAMES[k]) for k in BK]
    f8 = {k: ms([F.share(o, slice(W6 if k == "final" else 3 * R1H, None)) for o in res.get(("F8", k, 20), [])]) for k in ("final", "flashflow", "sbws")}

    def rec(s):
        v = s.get("rec_o", "")
        return v
    rows = [("Static, σ=0.67 (joint)", lambda k: cell(S.get((k, "σ=0.67"), {}).get("excess_j"))),
            ("Circuits slower than 25 s (static)", lambda k: cell(S.get((k, "σ=0.67"), {}).get("overloaded h3-4"), 3)),
            ("Delay excess, static", lambda k: cell(S.get((k, "σ=0.67"), {}).get("excess_d"))),
            ("Hourly capacity changes (joint)", lambda k: cell(S.get((k, "switch"), {}).get("excess_j"))),
            ("30–60 min after a drop, guards fixed (joint)", lambda k: cell(S.get((k, "drop"), {}).get("excess_j"))),
            ("30–60 min after a drop (old metric)", lambda k: cell(S.get((k, "drop"), {}).get("excess"))),
            ("Recovery after the drop: old-metric excess < 5 % for good (min) [seeds] (headline)", lambda k: S.get((k, "drop"), {}).get("rec_c5", "")),
            ("Recovery after the drop, old metric, R-rel / R-abs (min) [seeds]", lambda k: rec(S.get((k, "drop"), {}))),
            ("Recovery after the drop, joint (min) [seeds]", lambda k: S.get((k, "drop"), {}).get("rec_j", "")),
            ("Attacker share, MirageFlow n=20", lambda k: cell(f8[k]) if k in f8 else "–")]
    return pd.DataFrame([{"": nm, **{lab: fn(k) for k, lab in cols}} for nm, fn in rows])


ITEMS = {"B1": b1, "CK3": ck3, "B2": b2, "B2a": b2a, "B2b": b2b, "Breport": breport}
