"""Final round, part 2, Douceur-style test options (user, 2026-11-29 ~21:30 CT; pre-registered before any run):
(1) baselines (FlashFlow 24 h, FlashFlow hourly, sbws) against the three-way attack, with the scanner-inflation fix;
(2) group24 and synctest as alternatives to FINAL's daily staggered tests, their attack and honest checks, and the adopt rule.
Cache results/cache_final4; outputs in results/data/final3/ (D_REPORT.md, tab_d_*.csv).

python -m regretor.experiments.final4_d --item rules | run | report
"""
import argparse
import json
import os

import numpy as np
import pandas as pd

from . import final as F
from . import final3 as T
from . import final3_b as B
from . import final4 as F4
from . import r4
from . import r6 as P

OUT = T.OUT
W6, R1H, STEP = T.W6, T.R1H, T.STEP
S5, S3 = T.S5, T.S3
ms, cell, md_table, save, state, set_state = T.ms, T.cell, T.md_table, T.save, T.state, T.set_state

MF20 = {"kind": "mirageflow", "frac": 0.05, "cluster_n": 20}
ATTS = [("MirageFlow n=20", MF20), ("MirageFlow n=20 + favour probes a=0.95", T.COMBO),
        ("MirageFlow n=20 + favour probes a=0.95 + favour tests", F4.TRIPLE)]
PLACE = [("(i) one /24", {}), ("(ii) distinct /24s", {"subnet": "spread"})]
DT = {"kind": "passive", "frac": 0.2, "dishonest_testers": True}
P20 = {"kind": "passive", "frac": 0.2}
HONEST = ["σ=0.67", "switch", "drop"]
OPTS = ["group24", "synctest"]

RULES_D = {
    "D_options": "Douceur-style options (user, 2026-11-29 ~21:30 CT; Douceur 2002: resource tests must be simultaneous to resist Sybil "
                 "identities), alternatives to FINAL's daily staggered tests; co-resident relays tested in the same slot share their "
                 "machine (each reads its capacity-proportional share, also when prioritising tests). (a) group24 (key an_group24): "
                 "relays sharing a /24 (IPv6 /48) are tested in the same slot (scheduled tests and retests take the whole /24); "
                 "otherwise unchanged. Only the MirageFlow clusters share a /24 in the model (placement (i)); honest relays' /24s are "
                 "not in the data and, as separate machines, would read the same. (b) synctest (key an_sync): once per 24 h at a random "
                 "round revealed as it starts, all relays are tested in the same 10-s round by k = 3 peer testers drawn ∝ consensus "
                 "weight from the public seed (idealised to saturate the relay); each reads the relay's spare capacity under its user "
                 "load (its whole share if it prioritises tests) with error LN(0.056); ĉ = median of the 3 reports + ŷ; the window "
                 "adds every relay's capacity as test load for that round (the users' 10-s capacity loss); hot-relay retests unchanged "
                 "but cannot raise ĉ above the last synchronised value (added so retests do not reopen the attack); the round-0 test is "
                 "synchronised without window load. Dishonest testers (synctest test): the attacker relays, 20 % of relays by weight "
                 "(adversary frac 0.2), report 3× for accomplices and 0.3× for honest relays. Probes, committee, learner, own-traffic "
                 "setting and step limit unchanged (= FINAL, A6s−own).",
    "D_tests": "Tests per option (report seeds 3000–3004): MirageFlow n = 20 alone, + favour probes a = 0.95, + favour probes a = 0.95 + "
               "favour tests, each with the clusters (i) in one /24 and (ii) across /24s, and passive (frac 0.05) for the option's own fair "
               "share; synctest also: dishonest testers and its passive frac-0.2 reference (paired seeds). Honest check (3000–3002): "
               "static σ = 0.67, switching and drop for each option and FINAL (same configs). Window cost (synctest, 3000–3002, static "
               "σ = 0.67, first window forced at 7 h): joint and old excess in the window round and the 10 min after it, minus the 10 "
               "min before. Test traffic: analytic, as for FINAL's overhead. Attack ratio: max over middle/exit of the attacker's share "
               "(hours 6–8) ÷ the option's passive share. Dishonest testers: accomplices = their share ÷ their passive-reference share "
               "(max over middle/exit); honest loss = capacity-weighted mean over honest relays of max(0, 1 − s_u / s_u^passive), s_u "
               "= the relay's mean middle + exit list share after the warm-up, per seed, then the mean over seeds; also the fraction of "
               "honest relays losing > 10 %.",
    "D_adopt": "Adopt rule (one, or neither): synctest if the three-way attack ≤ 2× fair share under BOTH (i) and (ii); dishonest testers "
               "≤ 1.5× for accomplices and honest loss ≤ 10 %; static and switching joint excess ≤ FINAL + 0.1 pp and worst-seed recovery "
               "(5 %-absolute) ≤ FINAL + 1 min on the same 3 seeds. Otherwise group24 if the three-way attack ≤ 2× under (i) and the same "
               "honest conditions ((ii) reported as the stated limitation). Otherwise neither (FINAL unchanged; the three-way attack is "
               "the stated limitation, beside the baselines' numbers). If an option is adopted: FINAL's F1/F2/F4/F7 numbers kept if the "
               "3-seed honest check confirms them (the conditions above), the F8 rows for Ours replaced by the option's, DESIGN.md "
               "updated.",
    "D_baselines": "Baselines against the three-way attack (report seeds 3000–3004): FlashFlow (24 h), FlashFlow (hourly, staggered) and "
                   "sbws (5-day), own guards, against MirageFlow n = 20 that also recognises probes (a = 0.95) and prioritises "
                   "measurement traffic (their natural analogue of favour tests; in the model a MirageFlow cluster already gives the "
                   "measured relay the whole link, so it is the same inflation ×20). Fix found while setting this up: the existing F8 "
                   "'MirageFlow + favour probes' baseline rows had no scanner inflation (measured.py applied it only to the plain "
                   "MirageFlow kind); rerun with the fix (key scanner_infl) for all three baselines, and MirageFlow n = 20 alone added "
                   "for FlashFlow hourly.",
}


RULES_DR = {
    "DR_option": "synctest-r (user, 2026-11-29 ~22:20 CT, after the D result; FINAL unchanged unless it passes) = synctest plus FlashFlow's "
                 "reservation rule (key an_sync_r = 0.25): in the daily synchronised 10-s window every relay limits user traffic to r = 0.25 of "
                 "its capacity (honest relays comply: the test gets c − min(y, r·c); a relay that prioritises tests drops its users: the test "
                 "gets its whole share, co-resident relays sharing their machine); ĉ_u = median over the k = 3 testers of (test rate ÷ (1 − r)), "
                 "no ŷ term; window load (1 − r)·c per honest relay, c per test-favouring relay; hot-relay retests cannot raise ĉ above the last "
                 "synchronised value; probes, committee, learner and step limit unchanged. An idle relay (y < r·c) reads up to c/(1 − r) by the "
                 "same rule.",
    "DR_metric": "Metric correction (user-approved 2026-11-29 ~22:20 CT, made after seeing the synctest result), for synctest and synctest-r: "
                 "the window round is left out of the efficiency metrics (each per-round series takes the preceding round's value there, "
                 "equivalent to leaving the round out) so test traffic does not count as user load; the rounds after it stay in. The "
                 "literal-rule figures are reported alongside; the window's user-visible cost is reported separately.",
    "DR_tests": "Tests (report seeds 3000–3004): three-way attack (MirageFlow n = 20 + favour probes a = 0.95 + favour tests) under (i) one /24 "
                "and (ii) distinct /24s; favour probes a = 0.95 + favour tests by the attacker's relays (frac 0.05) without co-residence, also "
                "run for FINAL to replace the single-relay proxy; dishonest testers (paired with passive frac 0.2); MirageFlow n = 20 alone; "
                "passive (fair share). Honest check (3000–3002): static σ = 0.67, switching, drop, window excluded. Window cost: static "
                "σ = 0.67, first window forced at 7 h, 3 seeds.",
    "DR_adopt": "Adopt synctest-r into FINAL if the three-way attack ≤ 2× fair share under both (i) and (ii); dishonest testers ≤ 1.5× for "
                "accomplices and honest loss ≤ 10 %; static and switching joint excess ≤ FINAL + 0.1 pp and worst-seed 5 %-absolute "
                "recovery ≤ FINAL + 1 min (window excluded). If adopted: FINAL's F1/F2/F4/F7 kept if the honest check confirms them, F8 rows "
                "replaced, DESIGN.md and paper_numbers.md updated with the bound (inflation ≤ 1/(1 − r) = 1.33×, following FlashFlow; "
                "simultaneity following Douceur 2002). If not: the three options side by side in paper_numbers.md with the baselines, FINAL "
                "unchanged.",
}
PT = dict(T.favp(0.95), favor_tests=True)


def syncr_ov():
    return dict(sync_ov(), an_sync_r=0.25)


def g24_ov():
    return dict(F4.final_ov(), an_group24=True)


def sync_ov():
    return dict(F4.final_ov(), an_sync=True, an_sync_k=3, an_relshare=True)


OVS = {"FINAL": F4.final_ov, "group24": g24_ov, "synctest": sync_ov, "synctest-r": syncr_ov}


def bl(b, adv, sd):
    from . import eval as E
    from . import fix as X
    extra = {"flashflow": [X.OWN], "ff1h": [P.FF1H, X.OWN], "sbws": [{"sbws": {"avg_days": 5.0}}, X.OWN]}[b]
    return F.build(r4.SC, E.base(T.R4H, latency=False), F.S067, {"adversary": adv}, *extra, seed=sd, scheme="flashflow" if b == "ff1h" else b)


def groups():
    g = []
    for o in OPTS:
        ov = OVS[o]()
        for an, a in ATTS:
            for pn, pl in PLACE:
                g += [(("D", o, an, pn), T.ours(ov, ("adv", dict(a, **pl)), sd, logs=B.CHK)) for sd in S5]
        g += [(("D", o, "passive"), T.ours(ov, ("adv", T.PASSIVE), sd, logs=B.CHK)) for sd in S5]
    so = sync_ov()
    g += [(("D", "synctest", "dishonest testers"), T.ours(so, ("adv", DT), sd, logs=B.CHK)) for sd in S5]
    g += [(("D", "synctest", "passive 0.2"), T.ours(so, ("adv", P20), sd, logs=B.CHK)) for sd in S5]
    for o in ["FINAL"] + OPTS:
        ov = OVS[o]()
        for c in HONEST:
            g += [(("DH", o, c), T.tcfg(ov, c, sd)) for sd in S3]
    g += [(("DW", "synctest"), T.tcfg(dict(so, an_sync_first=W6 + R1H), "σ=0.67", sd)) for sd in S3]
    for b in ("flashflow", "ff1h", "sbws"):
        g += [(("DB", b, "three-way"), bl(b, dict(F4.TRIPLE, scanner_infl=True), sd)) for sd in S5]
        g += [(("DB", b, "MirageFlow + favour probes"), bl(b, dict(T.COMBO, scanner_infl=True), sd)) for sd in S5]
    g += [(("DB", "ff1h", "MirageFlow n=20"), bl("ff1h", MF20, sd)) for sd in S5]
    # synctest-r (DR)
    ro = syncr_ov()
    for pn, pl in PLACE:
        g += [(("D", "synctest-r", ATTS[2][0], pn), T.ours(ro, ("adv", dict(F4.TRIPLE, **pl)), sd, logs=B.CHK)) for sd in S5]
    g += [(("D", "synctest-r", ATTS[0][0], PLACE[0][0]), T.ours(ro, ("adv", MF20), sd, logs=B.CHK)) for sd in S5]
    for o in ("synctest-r", "FINAL"):
        g += [(("D", o, "probes + tests"), T.ours(OVS[o](), ("adv", PT), sd, logs=B.CHK)) for sd in S5]
    g += [(("D", "synctest-r", "passive"), T.ours(ro, ("adv", T.PASSIVE), sd, logs=B.CHK)) for sd in S5]
    g += [(("D", "synctest-r", "dishonest testers"), T.ours(ro, ("adv", DT), sd, logs=B.CHK)) for sd in S5]
    g += [(("D", "synctest-r", "passive 0.2"), T.ours(ro, ("adv", P20), sd, logs=B.CHK)) for sd in S5]
    g += [(("DH", "synctest-r", c), T.tcfg(ro, c, sd)) for c in HONEST for sd in S3]
    g += [(("DW", "synctest-r"), T.tcfg(dict(ro, an_sync_first=W6 + R1H), "σ=0.67", sd)) for sd in S3]
    return g


def results():
    F4.install()
    return T.run(groups(), 11)


# ---------------------------------------------------------------------------------------------- analysis
def ratio(os_, pas):
    m, e = T.att_shares(os_)
    pm, pe = T.att_shares(pas)
    return F4._rt(m[0], e[0], pm[0], pe[0]), m, e


def honest_loss(att, pas):
    """Capacity-weighted mean over honest relays of max(0, 1 − s/s_passive), per seed (paired), then mean; fraction losing > 10 %."""
    L, fr = [], []
    for a, p in zip(att, pas):
        ra, rp = a.get("anch_rel"), p.get("anch_rel")
        if ra is None or rp is None:
            continue
        sa = sum(v for k, v in ra.items() if k not in ("A", "c0"))      # middle + exit list share
        sp = sum(v for k, v in rp.items() if k not in ("A", "c0"))
        hon = ~ra["A"] & (sp > 0)
        loss = np.maximum(0.0, 1.0 - sa[hon] / sp[hon])
        w = ra["c0"][hon]
        L.append(float(np.sum(w * loss) / np.sum(w)))
        fr.append(float(np.mean(loss > 0.10)))
    return (100 * float(np.mean(L)) if L else np.nan), (100 * float(np.mean(fr)) if fr else np.nan)


def worst_rec(os_):
    rr = [T.rec_c5(np.asarray(o["excess"], float), W6 + STEP) for o in os_]
    return (max(rr) if rr and all(np.isfinite(rr)) else np.nan), (float(np.mean(rr)) if rr and all(np.isfinite(rr)) else np.nan)


def report(jobs=None):
    res = results()
    out = ["# D: Douceur-style test options and baselines against the three-way attack\n"] + [f"Rule: {RULES_D[k]}\n" for k in RULES_D]
    # attacks
    rows, tw = [], {}
    f8 = B.results(["F7", "F8"])
    pasF = f8.get(("F7", "none (fair share)"), [])
    fin = {"MirageFlow n=20": f8.get(("F8", "final", 20)), "MirageFlow n=20 + favour probes a=0.95": f8.get(("F8", "final", "combo24")),
           "MirageFlow n=20 + favour probes a=0.95 + favour tests": f8.get(("F8", "final", "combotests"))}
    for an, _ in ATTS:
        for pn, _ in PLACE:
            r = {"attack": an, "placement": pn}
            if fin.get(an) and pasF:
                rt, m, e = ratio(fin[an], pasF)
                r["FINAL (A6s−own)"] = f"{rt:.2f}× ({cell(m)} / {cell(e)})" + (" [= (i): nothing groups by subnet]" if pn.startswith("(ii)") else "")
            for o in OPTS:
                os_, pas = res.get(("D", o, an, pn), []), res.get(("D", o, "passive"), [])
                if os_ and pas:
                    rt, m, e = ratio(os_, pas)
                    r[o] = f"{rt:.2f}× ({cell(m)} / {cell(e)})"
                    tw[(o, an, pn)] = rt
            rows.append(r)
    ta = pd.DataFrame(rows)
    save("tab_d_attacks", ta)
    out += ["\n## Attacks (5 seeds; ratio = max over middle/exit of share ÷ the scheme's passive share; middle / exit share %)\n", md_table(ta)]
    # dishonest testers
    dt, p20 = res.get(("D", "synctest", "dishonest testers"), []), res.get(("D", "synctest", "passive 0.2"), [])
    acc = hl = hf = np.nan
    if dt and p20:
        acc, m, e = ratio(dt, p20)
        hl, hf = honest_loss(dt, p20)
        ss = [o.get("anch_sync", {}) for o in dt]
        fr = sum(s.get("framed", 0) for s in ss) / max(sum(s.get("honest_tested", 0) for s in ss), 1)
        bo = sum(s.get("boosted", 0) for s in ss) / max(sum(s.get("acc_tested", 0) for s in ss), 1)
        tdt = pd.DataFrame([{"accomplices (20 % by weight): share ÷ passive share": f"{acc:.2f}× ({cell(m)} / {cell(e)})",
                             "honest loss, capacity-weighted (%)": f"{hl:.2f}", "honest relays losing > 10 % (%)": f"{hf:.1f}",
                             "honest relays with a dishonest median per test (%)": f"{100 * fr:.1f}",
                             "accomplices with a dishonest median per test (%)": f"{100 * bo:.1f}"}])
        save("tab_d_dishonest_testers", tdt)
        out += ["\n## synctest: dishonest testers (5 seeds, paired with the passive frac-0.2 reference)\n", md_table(tdt)]
    # honest check
    rows, hon_ok = [], {}
    fs = {c: T.osum(res.get(("DH", "FINAL", c), []), c) for c in HONEST}
    frec = worst_rec(res.get(("DH", "FINAL", "drop"), []))
    for o in ["FINAL"] + OPTS:
        s = {c: T.osum(res.get(("DH", o, c), []), c) for c in HONEST}
        wr, mr = worst_rec(res.get(("DH", o, "drop"), []))
        ds = s["σ=0.67"]["excess_j"][0] - fs["σ=0.67"]["excess_j"][0]
        dw = s["switch"]["excess_j"][0] - fs["switch"]["excess_j"][0]
        ok = ds <= 0.1 + 1e-9 and dw <= 0.1 + 1e-9 and np.isfinite(wr) and wr <= frec[0] + 1 + 1e-9
        hon_ok[o] = ok
        rows.append({"version": o, "static σ=0.67 joint (%)": f"{cell(s['σ=0.67']['excess_j'])} ({ds:+.2f} pp)",
                     "switching joint (%)": f"{cell(s['switch']['excess_j'])} ({dw:+.2f} pp)",
                     "drop: 5 %-abs recovery, worst / mean (min)": f"{wr:.1f} / {mr:.1f} (FINAL {frec[0]:.1f})",
                     "RTT > 25 s static (%)": cell(s["σ=0.67"].get("overloaded h3-4"), 3), "within 0.1 pp / 1 min of FINAL": "yes" if ok else "no",
                     "windows in hours 6–8 [seeds]": sum(any(t >= W6 for t in (o_.get("anch_sync") or {}).get("win_t", []))
                                                         for o_ in res.get(("DH", o, "σ=0.67"), [])),
                     "static joint, window rounds left out (%) (not the rule; the window's test load counts as load in that round)":
                         f"{100 * np.mean([np.nanmean(np.delete(np.asarray(o_['excess_joint'], float)[W6:], [t - W6 for t in (o_.get('anch_sync') or {}).get('win_t', []) if t >= W6])) for o_ in res.get(('DH', o, 'σ=0.67'), [])]):.2f}"})
    th = pd.DataFrame(rows)
    save("tab_d_honest", th)
    out += ["\n## Honest check (report seeds 3000–3002, same configs for FINAL)\n", md_table(th)]
    # window cost and test traffic
    rows = []
    for o in res.get(("DW", "synctest"), []):
        wt = (o.get("anch_sync") or {}).get("win_t", [])
        if not wt:
            continue
        t = wt[0]
        ej, eo = np.asarray(o["excess_joint"], float), np.asarray(o["excess"], float)
        rows.append({"seed": o["cfg"]["seed"], "window round (h)": f"{t * 10 / 3600:.2f}",
                     "joint excess in the window round (%)": f"{100 * ej[t]:.1f}",
                     "joint excess, 10 min after − 10 min before (pp)": f"{100 * (np.nanmean(ej[t + 1:t + 61]) - np.nanmean(ej[t - 60:t])):+.3f}",
                     "old excess, 10 min after − 10 min before (pp)": f"{100 * (np.nanmean(eo[t + 1:t + 61]) - np.nanmean(eo[t - 60:t])):+.3f}"})
    twc = pd.DataFrame(rows)
    save("tab_d_window_cost", twc)
    tt = 2 * 10.0 / (0.5 * 86400.0) * 100
    out += ["\n## synctest: the daily window's cost to users (static σ = 0.67, 3 seeds, window forced at 7 h)\n", md_table(twc),
            f"\nCapacity users lose: 10 s per 24 h = {100 * 10 / 86400:.4f} % of capacity-time. Test traffic: every relay saturated for 10 s/day, "
            f"carried by the tested relay and its testers: 2 × Σc × 10 s ÷ relay-carried bytes (0.5 × Σc × 86400 s) = {tt:.4f} % of "
            "relay-carried bytes, replacing FINAL's committee tests (0.033 %); group24's test traffic equals FINAL's (same tests, "
            "rescheduled). Hot-relay retests add the same as in FINAL.\n"]
    # baselines
    rows = []
    for b, nm in (("flashflow", "FlashFlow (24 h)"), ("ff1h", "FlashFlow (hourly)"), ("sbws", "Tor (sbws, 5-day)")):
        for an in ("three-way", "MirageFlow + favour probes", "MirageFlow n=20"):
            os_ = res.get(("DB", b, an), [])
            if not os_ and an == "MirageFlow n=20":
                os_ = f8.get(("F8", b, 20), [])
            if not os_:
                continue
            sl = slice(3 * R1H, None)
            m, e = T.att_shares(os_, sl)
            pm, pe = T.att_shares(pasF)
            rows.append({"scheme": nm, "attack": an, "attacker share (%)": cell(ms([F.share(o, sl) for o in os_])),
                         "middle / exit (%)": f"{cell(m)} / {cell(e)}", "ratio to fair share (FINAL's passive)": f"{F4._rt(m[0], e[0], pm[0], pe[0]):.2f}"})
    tb = pd.DataFrame(rows)
    save("tab_d_baselines", tb)
    out += ["\n## Baselines against the three-way attack (5 seeds; scanner inflation fixed for combined attacks)\n", md_table(tb)]
    # decision
    t3 = "MirageFlow n=20 + favour probes a=0.95 + favour tests"
    s_ok = (tw.get(("synctest", t3, PLACE[0][0]), np.inf) <= 2 and tw.get(("synctest", t3, PLACE[1][0]), np.inf) <= 2
            and acc <= 1.5 and hl <= 10 and hon_ok.get("synctest", False))
    g_ok = tw.get(("group24", t3, PLACE[0][0]), np.inf) <= 2 and hon_ok.get("group24", False)
    dec = "synctest" if s_ok else ("group24" if g_ok else "neither")
    why = (f"synctest: three-way {tw.get(('synctest', t3, PLACE[0][0]), np.nan):.2f}× (i) / {tw.get(('synctest', t3, PLACE[1][0]), np.nan):.2f}× (ii), "
           f"dishonest testers {acc:.2f}× / honest loss {hl:.2f} %, honest check {'ok' if hon_ok.get('synctest') else 'fails'}; "
           f"group24: three-way {tw.get(('group24', t3, PLACE[0][0]), np.nan):.2f}× (i) / {tw.get(('group24', t3, PLACE[1][0]), np.nan):.2f}× (ii), "
           f"honest check {'ok' if hon_ok.get('group24') else 'fails'}")
    set_state(d_decision=dec, d_why=why)
    out += [f"\n## Decision\n\n{why}.\n\n**ADOPT: {dec}**\n"]
    open(os.path.join(OUT, "D_REPORT.md"), "w").write("\n".join(out) + "\n")
    print("\n".join(out), flush=True)


def wx(o):
    """Window excluded (metric correction DR_metric): every per-round series takes the preceding round's value in the window rounds."""
    wt = [t for t in (o.get("anch_sync") or {}).get("win_t", []) if t > 0]
    if not wt:
        return o
    o = dict(o)
    n = len(o["excess"])
    for k_, v in list(o.items()):
        if isinstance(v, np.ndarray) and v.ndim >= 1 and len(v) == n:
            v = v.copy()
            for t in wt:
                v[t] = v[t - 1]
            o[k_] = v
    return o


def hcheck(res, o, excl):
    f = (lambda L: [wx(x) for x in L]) if excl else (lambda L: L)
    s = {c: T.osum(f(res.get(("DH", o, c), [])), c) for c in HONEST}
    wr, mr = worst_rec(f(res.get(("DH", o, "drop"), [])))
    return s, wr, mr


def report_r(jobs=None):
    res = results()
    f8 = B.results(["F7", "F8"])
    pasF = f8.get(("F7", "none (fair share)"), [])
    out = ["# DR: synctest-r (FlashFlow's reservation rule in the synchronised window)\n"] + [f"Rule: {RULES_DR[k]}\n" for k in RULES_DR]
    rows, tw = [], {}
    cells = [("three-way", ATTS[2][0], PLACE[0][0]), ("three-way", ATTS[2][0], PLACE[1][0]), ("MirageFlow n=20 alone", ATTS[0][0], PLACE[0][0]),
             ("probes + tests, no co-residence (attacker's relays)", "probes + tests", None)]
    fin = {ATTS[2][0]: f8.get(("F8", "final", "combotests")), ATTS[0][0]: f8.get(("F8", "final", 20)), "probes + tests": res.get(("D", "FINAL", "probes + tests"))}
    for lab, an, pn in cells:
        r = {"attack": lab, "placement": pn or "–"}
        if fin.get(an) and pasF:
            r["FINAL"] = f"{ratio(fin[an], pasF)[0]:.2f}×"
        for o in ("group24", "synctest", "synctest-r"):
            os_ = res.get(("D", o, an, pn) if pn else ("D", o, an), [])
            pas = res.get(("D", o, "passive"), [])
            if os_ and pas:
                rt, m, e = ratio(os_, pas)
                r[o] = f"{rt:.2f}× ({cell(m)} / {cell(e)})"
                tw[(o, lab, pn)] = rt
        rows.append(r)
    ta = pd.DataFrame(rows).fillna("–")
    save("tab_dr_attacks", ta)
    out += ["\n## Attacks (5 seeds; ratio = max over middle/exit of share ÷ the scheme's passive share)\n", md_table(ta)]
    dt, p20 = res.get(("D", "synctest-r", "dishonest testers"), []), res.get(("D", "synctest-r", "passive 0.2"), [])
    acc, m, e = ratio(dt, p20)
    hl, hf = honest_loss(dt, p20)
    tdt = pd.DataFrame([{"accomplices: share ÷ passive share": f"{acc:.2f}× ({cell(m)} / {cell(e)})", "honest loss, capacity-weighted (%)": f"{hl:.2f}",
                         "honest relays losing > 10 % (%)": f"{hf:.1f}"}])
    save("tab_dr_dishonest_testers", tdt)
    out += ["\n## synctest-r: dishonest testers (5 seeds, paired with passive frac 0.2)\n", md_table(tdt)]
    rows, ok = [], {}
    fs, fw, _ = hcheck(res, "FINAL", False)
    for o in ("FINAL", "synctest", "synctest-r"):
        for excl in ((False,) if o == "FINAL" else (True, False)):
            s, wr, mr = hcheck(res, o, excl)
            ds = s["σ=0.67"]["excess_j"][0] - fs["σ=0.67"]["excess_j"][0]
            dw = s["switch"]["excess_j"][0] - fs["switch"]["excess_j"][0]
            good = ds <= 0.1 + 1e-9 and dw <= 0.1 + 1e-9 and np.isfinite(wr) and wr <= fw + 1 + 1e-9
            if excl or o == "FINAL":
                ok[o] = good
            rows.append({"version": o, "metric": "window excluded (rule)" if excl else ("literal" if o != "FINAL" else "–"),
                         "static σ=0.67 joint (%)": f"{cell(s['σ=0.67']['excess_j'])} ({ds:+.2f} pp)",
                         "switching joint (%)": f"{cell(s['switch']['excess_j'])} ({dw:+.2f} pp)",
                         "drop: 5 %-abs recovery, worst / mean (min)": f"{wr:.1f} / {mr:.1f} (FINAL {fw:.1f})",
                         "RTT > 25 s static (%)": cell(s["σ=0.67"].get("overloaded h3-4"), 3),
                         "within 0.1 pp / 1 min": "yes" if good else "no"})
    th = pd.DataFrame(rows)
    save("tab_dr_honest", th)
    out += ["\n## Honest check (3000–3002; same configs for FINAL)\n", md_table(th)]
    rows = []
    for o in res.get(("DW", "synctest-r"), []):
        wt = (o.get("anch_sync") or {}).get("win_t", [])
        if not wt:
            continue
        t = wt[0]
        ej, eo = np.asarray(o["excess_joint"], float), np.asarray(o["excess"], float)
        rows.append({"seed": o["cfg"]["seed"], "joint excess in the window round, literal (%)": f"{100 * ej[t]:.1f}",
                     "joint excess, 10 min after − 10 min before (pp)": f"{100 * (np.nanmean(ej[t + 1:t + 61]) - np.nanmean(ej[t - 60:t])):+.3f}",
                     "old excess, 10 min after − 10 min before (pp)": f"{100 * (np.nanmean(eo[t + 1:t + 61]) - np.nanmean(eo[t - 60:t])):+.3f}"})
    twc = pd.DataFrame(rows)
    save("tab_dr_window_cost", twc)
    tt = 2 * 10.0 * 0.75 / (0.5 * 86400.0) * 100
    out += ["\n## synctest-r: the window's user-visible cost (static σ = 0.67, window forced at 7 h, 3 seeds)\n", md_table(twc),
            f"\nUsers keep r = 25 % of capacity for 10 s per 24 h: 0.75 × 10 s / 86400 s = {100 * 0.75 * 10 / 86400:.4f} % of capacity-time lost. "
            f"Test traffic ≈ 2 × 0.75 × Σc × 10 s ÷ relay-carried bytes = {tt:.4f} %.\n"]
    t3 = "three-way"
    a_ok = tw.get(("synctest-r", t3, PLACE[0][0]), np.inf) <= 2 and tw.get(("synctest-r", t3, PLACE[1][0]), np.inf) <= 2
    adopt = a_ok and acc <= 1.5 and hl <= 10 and ok.get("synctest-r", False)
    why = (f"three-way {tw.get(('synctest-r', t3, PLACE[0][0]), np.nan):.2f}× (i) / {tw.get(('synctest-r', t3, PLACE[1][0]), np.nan):.2f}× (ii); "
           f"dishonest testers {acc:.2f}×, honest loss {hl:.2f} %; honest check (window excluded) {'ok' if ok.get('synctest-r') else 'fails'}")
    set_state(dr_decision="adopt synctest-r" if adopt else "not adopted", dr_why=why)
    out += [f"\n## Decision\n\n{why}.\n\n**SYNCTEST-R: {'ADOPT' if adopt else 'NOT ADOPTED (FINAL unchanged)'}**\n"]
    open(os.path.join(OUT, "DR_REPORT.md"), "w").write("\n".join(out) + "\n")
    print("\n".join(out), flush=True)


def rules(jobs=None):
    st = state()
    r = dict(st.get("rules", {}))
    r.update(RULES_D)
    r.update(RULES_DR)
    set_state(rules=r)
    print(json.dumps({**RULES_D, **RULES_DR}, indent=1, ensure_ascii=False))


def run(jobs):
    F4.install()
    T.run(groups(), jobs)


ITEMS = {"rules": rules, "run": run, "report": report, "report_r": report_r}

if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--item", required=True)
    ap.add_argument("--jobs", type=int, default=11)
    a = ap.parse_args()
    ITEMS[a.item](a.jobs)
