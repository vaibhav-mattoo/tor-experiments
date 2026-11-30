"""Final round, part 2: simplification rule on FINAL (user, 2026-11-29 ~22:50 CT; pre-registered before running).
Ablate four pieces of FINAL (3 report seeds; static σ = 0.67, switching, drop, the three-way attack, favour probes a = 0.99, passive)
and drop every piece whose removal changes static and switching joint excess by ≤ 0.1 pp, worst-seed recovery by ≤ 1 min and no
attack ratio by more than 0.1× fair share. If anything is dropped, F1/F2 (10 seeds) are rerun for the simplified FINAL and both
versions are reported. FINAL = the CHOICE rule's pick (D.choose). Outputs: S_REPORT.md, tab_s_*.csv.

python -m regretor.experiments.final4_s --item rules | run | report | run10 | report
"""
import argparse
import json
import os

import numpy as np
import pandas as pd

from . import final3 as T
from . import final3_b as B
from . import final4 as F4
from . import final4_d as D

OUT = T.OUT
W6, STEP = T.W6, T.STEP
S10, S3 = T.S10, T.S3
cell, md_table, save, state, set_state = T.cell, T.md_table, T.save, T.state, T.set_state

RULES_S = {
    "S_simplify": "Simplification rule (user, 2026-11-29 ~22:50 CT, pre-registered before running), applied to FINAL (A6s−own, or A6s−own + "
                  "synctest-rf if DF adopted it): ablate one at a time (3 report seeds 3000–3002; static σ = 0.67, aligned switching, drop, "
                  "the three-way attack MirageFlow n = 20 + favour probes a = 0.95 + favour tests, favour probes a = 0.99, passive for the "
                  "fair share) (a) the coordinate cap on the probe baseline (pm_cap: b = min(6-h running minimum, coordinate-predicted RTT × "
                  "e^0.6) → running minimum only), (b) median-of-means (mom_k 8 → 1), (c) the separate floor (share_floor off; the "
                  "readers-only median already keeps the share of relays read by fewer than ⌈r/2⌉ members, which is the merged rule), (d) "
                  "coverage (cover_r off; also removes the floor and the keep-share rule). Drop from FINAL every piece whose removal "
                  "changes static and switching joint excess by ≤ 0.1 pp (absolute, vs FINAL on the same seeds), worst-seed 5 %-absolute "
                  "recovery by ≤ 1 min, and no attack ratio (max over middle/exit of share ÷ the variant's passive share) by more than "
                  "0.1×. If anything is dropped: F1/F2 (10 report seeds) rerun for the simplified FINAL, both versions reported; the other "
                  "campaign tables stay on the version they were run with.",
}

PIECES = [("− coordinate cap on the probe baseline", lambda b: dict(b, pm_cap=False)),
          ("− median-of-means (k = 1)", lambda b: dict(b, mom_k=1)),
          ("− separate floor (merged into keep-share)", lambda b: dict(b, share_floor=False)),
          ("− coverage", lambda b: {k: v for k, v in b.items() if k != "cover_r"})]
ATT = [("three-way", F4.TRIPLE), ("favour probes a=0.99", T.favp(0.99)), ("passive", T.PASSIVE)]
HON = ["σ=0.67", "switch", "drop"]


def base_ov():
    """The FINAL chosen by the CHOICE rule (D.choose), before simplification; FINAL-v1 until a choice is recorded."""
    st = state()
    if st.get("final_choice_spec"):
        return dict(st["final_choice_spec"])
    return dict(st.get("final4_spec_v1") or F4.final_ov())


def variants():
    b = base_ov()
    return [("FINAL", b)] + [(nm, fn(b)) for nm, fn in PIECES]


def simplified():
    st = state()
    drop = st.get("s_drop", [])
    b = base_ov()
    for nm, fn in PIECES:
        if nm in drop:
            b = fn(b)
    return b


def groups(ten=False):
    g = []
    for nm, ov in variants():
        g += [(("S", nm, c), T.tcfg(ov, c, sd)) for c in HON for sd in S3]
        g += [(("S", nm, an), T.ours(ov, ("adv", a), sd, logs=B.CHK)) for an, a in ATT for sd in S3]
    if ten and state().get("s_drop"):
        so = simplified()
        for c in list(B.SIGS) + ["switch", "drop"]:
            g += [(("S10", "simplified", c), T.tcfg(so, c, sd)) for sd in S10]
            g += [(("S10", "FINAL", c), T.tcfg(base_ov(), c, sd)) for sd in S10]
    return g


def results(ten=False):
    F4.install()
    return T.run(groups(ten), 11)


def rec(os_):
    rr = [T.rec_c5(np.asarray(o["excess"], float), W6 + STEP) for o in os_]
    return (max(rr) if rr and all(np.isfinite(rr)) else np.inf), rr


def report(jobs=None):
    ten = bool(state().get("s_drop"))
    res = results(ten)
    out = ["# S: simplification rule on FINAL\n", f"Rule: {RULES_S['S_simplify']}\n", f"FINAL here = `{base_ov()}`\n"]
    ref = {}
    rows, drop = [], []
    for nm, _ in variants():
        s = {c: T.osum(res.get(("S", nm, c), []), c) for c in HON}
        wr, rr = rec(res.get(("S", nm, "drop"), []))
        pas = res.get(("S", nm, "passive"), [])
        at = {an: D.ratio(res.get(("S", nm, an), []), pas)[0] for an, _ in ATT[:2]}
        v = dict(static=s["σ=0.67"]["excess_j"][0], switch=s["switch"]["excess_j"][0], rec=wr, **at)
        if nm == "FINAL":
            ref = v
        d = {k: v[k] - ref[k] for k in v}
        keep_ok = (abs(d["static"]) <= 0.1 + 1e-9 and abs(d["switch"]) <= 0.1 + 1e-9 and np.isfinite(v["rec"]) and abs(d["rec"]) <= 1 + 1e-9
                   and all(abs(d[an]) <= 0.1 + 1e-9 for an, _ in ATT[:2]))
        if nm != "FINAL" and keep_ok:
            drop.append(nm)
        rows.append({"version": nm, "static σ=0.67 joint (%)": f"{v['static']:.2f} ({d['static']:+.2f})", "switching joint (%)": f"{v['switch']:.2f} ({d['switch']:+.2f})",
                     "recovery worst seed (min) [per seed]": f"{v['rec']:.1f} ({d['rec']:+.1f}) {rr}",
                     "three-way (× fair)": f"{v['three-way']:.2f} ({d['three-way']:+.2f})",
                     "favour probes a=0.99 (× fair)": f"{v['favour probes a=0.99']:.2f} ({d['favour probes a=0.99']:+.2f})",
                     "drop?": "–" if nm == "FINAL" else ("DROP" if keep_ok else "keep")})
    if "− coverage" in drop and "− separate floor (merged into keep-share)" not in drop:
        drop.remove("− coverage")
        note = "\n'− coverage' qualified alone but removing coverage also removes the floor, which did not qualify: coverage kept.\n"
    else:
        note = ""
    ta = pd.DataFrame(rows)
    save("tab_s_ablation", ta)
    set_state(s_drop=drop)
    out += ["\n## Ablations (3 seeds; change vs FINAL in brackets)\n", md_table(ta), note,
            f"\n**Dropped: {', '.join(drop) if drop else 'nothing'}**\n"]
    if drop and ten:
        rows = []
        for c in list(B.SIGS) + ["switch", "drop"]:
            for nm in ("FINAL", "simplified"):
                os_ = res.get(("S10", nm, c), [])
                s = T.osum(os_, c)
                r_ = {"condition": c, "version": nm, "joint (%)": cell(s.get("excess_j")), "RTT > 25 s (%)": cell(s.get("overloaded h3-4"), 3)}
                if c == "drop":
                    wr, rr = rec(os_)
                    r_["5 %-abs recovery, worst / mean (min)"] = f"{wr:.1f} / {np.mean(rr):.1f}"
                rows.append(r_)
        t10 = pd.DataFrame(rows).fillna("")
        save("tab_s_f1f2_simplified", t10)
        out += ["\n## F1/F2 for both versions (10 report seeds)\n", f"Simplified FINAL = `{simplified()}`\n", md_table(t10)]
    elif drop:
        out += ["\n(F1/F2 for the simplified FINAL pending: item run10.)\n"]
    open(os.path.join(OUT, "S_REPORT.md"), "w").write("\n".join(out) + "\n")
    print("\n".join(out), flush=True)


def rules(jobs=None):
    st = state()
    r = dict(st.get("rules", {}))
    r.update(RULES_S)
    set_state(rules=r)
    print(json.dumps(RULES_S, indent=1, ensure_ascii=False))


def run(jobs):
    F4.install()
    T.run(groups(False), jobs)


def run10(jobs):
    F4.install()
    T.run(groups(True), jobs)


def finalize(jobs=None):
    """Install the chosen and simplified FINAL as final4_spec (FINAL-v1 kept as final4_spec_v1). Prints CHANGED / UNCHANGED."""
    st = state()
    v1 = dict(st.get("final4_spec_v1") or F4.final_ov())
    new = simplified()
    set_state(final4_spec_v1=v1, final4_spec=new, final4=st.get("final_choice", "FINAL-v1") + (" simplified (" + ", ".join(st.get("s_drop", [])) + ")" if st.get("s_drop") else ""))
    print("CHANGED" if new != v1 else "UNCHANGED", new, flush=True)


ITEMS = {"rules": rules, "run": run, "report": report, "run10": run10, "finalize": finalize}

if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--item", required=True)
    ap.add_argument("--jobs", type=int, default=11)
    a = ap.parse_args()
    ITEMS[a.item](a.jobs)
