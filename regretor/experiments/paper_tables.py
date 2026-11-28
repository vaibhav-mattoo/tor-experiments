"""LaTeX tables (booktabs) and number macros for the paper, generated from the result CSVs.

python -m regretor.experiments.paper_tables      -> results/data/final/paper_tables.tex

Every macro carries a comment with its source CSV, row and 95 % CI. Rerun after any campaign; nothing is typed by hand.
Sources: results/data/final (consensus-guard campaign), results/data/fix (own guards, fixes, drift lemma),
results/data/overnight (chosen version, if present).
"""
import os
import re

import numpy as np
import pandas as pd

ROOT = os.path.join(os.path.dirname(__file__), "..", "..", "results", "data")
FINAL, FIX, OVN = (os.path.join(ROOT, d) for d in ("final", "fix", "overnight"))
OUT = os.path.join(FINAL, "paper_tables.tex")
DIG = dict(zip("0123456789", ["Zero", "One", "Two", "Three", "Four", "Five", "Six", "Seven", "Eight", "Nine"]))
LINES, MACROS = [], {}


def rd(d, name):
    p = os.path.join(d, name + ".csv")
    return pd.read_csv(p) if os.path.exists(p) else None


def mname(*parts):
    s = "".join(str(p).title() for p in parts)
    s = "".join(DIG.get(ch, ch) for ch in s)
    s = re.sub(r"[^A-Za-z]", "", s)
    return s


def macro(name, val, src, ci=None, d=2):
    if val is None or (isinstance(val, float) and np.isnan(val)):
        return
    v = f"{val:.{d}f}" if isinstance(val, (float, np.floating)) else str(val)
    note = f"% {src}" + (f"; 95% CI ± {ci:.{d}f}" if ci is not None and not (isinstance(ci, float) and np.isnan(ci)) else "")
    if name in MACROS:
        raise ValueError("duplicate macro " + name)
    MACROS[name] = v
    LINES.append(f"\\newcommand{{\\{name}}}{{{v}}}  {note}")


def pm(m, h, d=1):
    if m is None or (isinstance(m, float) and np.isnan(m)):
        return "--"
    return f"{m:.{d}f}" if h is None or (isinstance(h, float) and np.isnan(h)) else f"{m:.{d}f} $\\pm$ {h:.{d}f}"


def parse_cell(s):
    """'3.43 ± 0.02' -> (3.43, 0.02)."""
    if not isinstance(s, str):
        return (float(s), np.nan) if s == s else (np.nan, np.nan)
    m = re.match(r"\s*([-+\d.eE]+)(?:\s*±\s*([-+\d.eE]+))?", s)
    return (float(m.group(1)), float(m.group(2)) if m.group(2) else np.nan) if m else (np.nan, np.nan)


UNI = {"φ": "$\\phi$", "β": "$\\beta$", "σ": "$\\sigma$", "θ₁": "$\\theta_1$", "θ": "$\\theta$", "±": "$\\pm$", "−": "$-$",
       "–": "--", "≥": "$\\ge$", "≤": "$\\le$", "%": "\\%", "×": "$\\times$", "η": "$\\eta$"}


def tex(c):
    c = str(c)
    if "\\%" in c or "$" in c:
        return c
    for k, v in UNI.items():
        c = c.replace(k, v)
    return c


def tex_table(label, caption, head, rows, align=None):
    rows = [[tex(c) for c in r] for r in rows]
    align = align or "l" + "r" * (len(head) - 1)
    out = ["\\begin{table}[t]", "\\centering\\small", f"\\caption{{{caption}}}", f"\\label{{{label}}}",
           f"\\begin{{tabular}}{{{align}}}", "\\toprule", " & ".join(head) + " \\\\", "\\midrule"]
    out += [" & ".join(str(c) for c in r) + " \\\\" for r in rows]
    out += ["\\bottomrule", "\\end{tabular}", "\\end{table}", ""]
    return "\n".join(out)


SCH = {"vanilla": "Tor (fixed weights)", "sbws": "Tor (sbws)", "flashflow": "FlashFlow", "peerflow": "PeerFlow", "car": "CAR",
       "predictor": "PredicTor", "claps_cr": "CLAPS", "thesis": "$\\varepsilon$-EXP3", "ours_a": "Ours, per-guard",
       "ours_b": "Ours, shared middle", "oracle": "Optimal"}
SHORT = {"vanilla": "Tor", "sbws": "Sbws", "flashflow": "FlashFlow", "peerflow": "PeerFlow", "car": "Car", "predictor": "PredicTor",
         "claps_cr": "Claps", "thesis": "Exp", "ours_a": "OursA", "ours_b": "OursB", "ours_c1": "OursC", "oracle": "Optimal"}


def main():
    tables = []
    # ---- efficiency, consensus guards (final campaign)
    e = rd(FINAL, "tab_efficiency")
    sig = ["0", "0.25", "0.5", "0.67"]
    if e is not None:
        rows = []
        for k in SCH:
            g = e[e.key == k]
            if g.empty:
                continue
            row = [SCH[k]]
            for s in sig:
                r = g[np.isclose(g.sigma.astype(float), float(s))]
                if r.empty:
                    row.append("--"); continue
                r = r.iloc[0]
                row.append(pm(r.excess_pct, r.excess_pct_ci))
                macro(mname("ExcessCons", SHORT[k], "Sig", s), r.excess_pct, f"final/tab_efficiency.csv key={k} sigma={s} (h3-4)", r.excess_pct_ci)
            rows.append(row)
        tables.append(tex_table("tab:eff-consensus", "Excess congestion cost (\\%, hours 3--4 of 4\\,h) with guards drawn from consensus "
                                "weights, against the error $\\sigma$ of the consensus weights. 654 relays, 10 seeds, mean $\\pm$ 95\\% CI.",
                                ["Scheme"] + [f"$\\sigma={s}$" for s in sig], rows))
    # ---- efficiency, own guards (Stage 0 for baselines; C6 for Ours)
    s0 = rd(FIX, "tab_s0_guards")
    c6 = rd(FIX, "tab_c6_main_efficiency_own_guards")
    if s0 is not None:
        rows = []
        if c6 is not None:
            for _, r in c6.iterrows():
                if not str(r.scheme).startswith("("):
                    continue
                row = [r.scheme.replace(", A1", "")]
                tag = {"(a)": "OursA", "(b)": "OursB", "(c)": "OursC"}[r.scheme[:3]]
                for s in sig:
                    m, h = parse_cell(r[f"σ={s} (h3–4)"])
                    row.append(pm(m, h))
                    macro(mname("ExcessOwn", tag, "Sig", s), m, f"fix/tab_c6_main_efficiency_own_guards.csv {r.scheme} sigma={s}", h)
                m, h = parse_cell(r["hourly switching"]); row.append(pm(m, h)); macro(mname("SwitchOwn", tag), m, "fix/tab_c6 hourly switching", h)
                m, h = parse_cell(r["30–60 min after drop"]); row.append(pm(m, h)); macro(mname("DropOwn", tag), m, "fix/tab_c6 30-60 min after drop", h)
                rows.append(row)
        for k in ("flashflow", "peerflow", "sbws"):
            g = s0[s0.key == k]
            row = [SCH[k]]
            for s in sig:
                r = g[g.metric == f"excess σ={s}"].iloc[0]
                row.append(pm(r.own_guards, r.own_guards_ci))
                macro(mname("ExcessOwn", SHORT[k], "Sig", s), r.own_guards, f"fix/tab_s0_guards.csv {k} excess sigma={s} own guards", r.own_guards_ci)
            for met, nm in (("hourly switching", "SwitchOwn"), ("30–60 min after drop", "DropOwn")):
                r = g[g.metric == met].iloc[0]
                row.append(pm(r.own_guards, r.own_guards_ci))
                macro(mname(nm, SHORT[k]), r.own_guards, f"fix/tab_s0_guards.csv {k} {met} own guards", r.own_guards_ci)
            rows.append(row)
        tables.append(tex_table("tab:eff-own", "Excess congestion cost (\\%) when every scheme draws guards from its own weights "
                                "(Ours: the middle reference averaged over a 4-h warm-up run, the design's 30-day average). Static "
                                "runs: hours 3--4; hourly switching: from 30\\,min; drop: 30--60\\,min after a quarter of the "
                                "capacity drops to one fifth.", ["Scheme"] + [f"$\\sigma={s}$" for s in sig] + ["Switching", "Drop"], rows))
    # ---- drop and switching (final, consensus guards)
    d = rd(FINAL, "tab_dynamics")
    if d is not None:
        rows = []
        for k in SCH:
            dd, sw = d[(d.key == k) & (d.condition == "drop")], d[(d.key == k) & (d.condition == "switch")]
            if dd.empty:
                continue
            r = dd.iloc[0]
            row = [SCH[k], pm(r["pre_pct"], r["pre_ci"]), pm(r["30_60_pct"], r["30_60_ci"]),
                   pm(r["recovery_min"], r["recovery_ci"], 0) + f" ({int(r['recovered_seeds'])}/10)"]
            macro(mname("DropCons", SHORT[k]), r["30_60_pct"], f"final/tab_dynamics.csv drop {k} 30-60 min", r["30_60_ci"])
            if not sw.empty:
                s_ = sw.iloc[0]
                row.append(pm(s_.excess_pct, s_.excess_ci))
                macro(mname("SwitchCons", SHORT[k]), s_.excess_pct, f"final/tab_dynamics.csv switch {k}", s_.excess_ci)
            rows.append(row)
        tables.append(tex_table("tab:dynamics", "Capacity drop at 37\\,min and hourly switching (excess \\%, consensus guards).",
                                ["Scheme", "Before", "30--60 min", "Recovery (min)", "Switching"], rows))
    # ---- MirageFlow
    m = rd(FINAL, "fig_mirageflow")
    if m is not None:
        piv = m.pivot_table(index="key", columns="cluster_n", values="att_share_pct", sort=False)
        rows = []
        for k, r in piv.iterrows():
            rows.append([SCH.get(k, k)] + [f"{v:.1f}" for v in r.values])
            macro(mname("MirageTwenty", SHORT.get(k, k)), r[20], f"final/fig_mirageflow.csv {k} n=20 attacker share")
        macro("MirageCapacity", m.capacity_share_pct.iloc[0], "final/fig_mirageflow.csv attacker capacity share")
        tables.append(tex_table("tab:mirageflow", "MirageFlow: attacker's share of middle and exit choices (\\%, hours 3--4) "
                                "for clusters of $n$ co-resident relays holding 5\\% of capacity.",
                                ["Scheme"] + [f"$n={c}$" for c in piv.columns], rows))
    # ---- gaming (final + fix C1)
    g = rd(FINAL, "tab_gaming")
    c1 = rd(FIX, "tab_c1_attacks")
    if g is not None:
        rows = []
        for _, r in g.iterrows():
            rows.append([r.attack, r.version, pm(r.mid_share_pct, r.mid_share_ci), pm(r.exit_share_pct, r.exit_share_ci), pm(r.excess_pct, r.excess_ci)])
        tables.append(tex_table("tab:gaming", "Gaming the probes (5\\% of capacity adversarial; first-exchange probe timing).",
                                ["Attack", "Version", "Middle (\\%)", "Exit (\\%)", "Excess (\\%)"], rows, "llrrr"))
    if c1 is not None:
        rows = []
        for _, r in c1.iterrows():
            rows.append([r.attack, r.version, r["middle share (%)"].replace("±", "$\\pm$"), r["exit share (%)"].replace("±", "$\\pm$"),
                         r["excess (%)"].replace("±", "$\\pm$")])
            if r.attack.startswith("favour-new f=0.2") or r.attack.startswith("geo spoof +50 ms") or r.attack.startswith("favour-new, worst"):
                mm, hh = parse_cell(r["middle share (%)"])
                macro(mname("Attack", r.attack.split(",")[0].split(" ")[0], re.sub(r"[^A-Za-z0-9]", "", r.attack), r.version[:3]), mm,
                      f"fix/tab_c1_attacks.csv {r.attack} {r.version} middle share", hh)
        tables.append(tex_table("tab:attacks-fixed", "Attacks with lifetime probe timing (5\\% of capacity adversarial).",
                                ["Attack", "Version", "Middle (\\%)", "Exit (\\%)", "Excess (\\%)"], rows, "llrrr"))
    # ---- capture (fix C2: lifetime timing, lemma-corrected Thm 6.4)
    cap = rd(FIX, "tab_c2_capture")
    if cap is not None:
        rows = []
        for _, r in cap.iterrows():
            row = [r.version, r.strategy, str(r["share h1–6 (%)"]).replace("±", "$\\pm$"), str(r["excess (%)"]).replace("±", "$\\pm$"),
                   r.get("Thm 6.4 violated (seeds)", "") if isinstance(r.get("Thm 6.4 violated (seeds)", ""), str) else "",
                   r.get("lemma-corrected bound violated (seeds)", "") if isinstance(r.get("lemma-corrected bound violated (seeds)", ""), str) else ""]
            rows.append(row)
            mm, hh = parse_cell(r["share h1–6 (%)"])
            macro(mname("Capture", r.version[:3], r.strategy.split(" ")[0]), mm, f"fix/tab_c2_capture.csv {r.version} {r.strategy}", hh)
        macro("CaptureCapacity", float(cap["capacity (%)"].iloc[0]), "fix/tab_c2_capture.csv accomplices' capacity share")
        tables.append(tex_table("tab:capture", "Capture by 20\\% dishonest choosers over 6\\,h: accomplices' share of choices "
                                "(capacity 9.94\\%), excess, and seeds violating Theorem~6.4 and the drift-lemma-corrected bound.",
                                ["Version", "Strategy", "Share (\\%)", "Excess (\\%)", "Thm 6.4", "Corrected"], rows, "llrrrr"))
    # ---- θ1 sweep
    t = rd(FINAL, "tab_theta1")
    if t is not None:
        rows = []
        for _, r in t.iterrows():
            rows.append([r.arm.replace("θ₁", "$\\theta_1$"), pm(r.excess_pct, r.excess_ci), pm(r.drop_30_60_pct, r.drop_30_60_ci),
                         pm(r.guess_n200_pct, r.guess_n200_ci), pm(r.guess_n1000_pct, r.guess_n1000_ci), pm(r.capture_pct, r.capture_ci)])
            macro(mname("GuessThousand", re.sub(r"[^A-Za-z0-9]", "", r.key)), r.guess_n1000_pct, f"final/tab_theta1.csv {r.key} guard guessed @1000", r.guess_n1000_ci)
        macro("GuessTor", t.tor_guess_pct.iloc[0], "final/tab_theta1.csv Tor largest-guard guess rate")
        tables.append(tex_table("tab:theta1", "Guards' band $\\theta_1$ and shared lists: static excess, excess 30--60\\,min after a "
                                "drop, guard guessed after 200 / 1000 linked circuits, capture (\\%).",
                                ["Arm", "Static", "Drop", "Guess@200", "Guess@1000", "Capture"], rows))
    # ---- ablation
    a = rd(FINAL, "fig_ablation")
    if a is not None:
        rows = []
        for _, r in a.iterrows():
            rows.append([r.arm.replace("−", "$-$"), pm(r.excess_pct, r.excess_ci), pm(r.drop_30_60_pct, r.drop_30_60_ci)])
            macro(mname("Abl", r.key), r.excess_pct, f"final/fig_ablation.csv {r.key} static", r.excess_ci)
        tables.append(tex_table("tab:ablation", "Ablation of the per-guard version: static excess and excess 30--60\\,min after a drop (\\%).",
                                ["Arm", "Static", "Drop"], rows))
    # ---- overhead
    o = rd(FINAL, "tab_overhead")
    if o is not None:
        r = o.iloc[0]
        macro("ProbeKBpsGuardSim", r.kBps_per_guard, "final/tab_overhead.csv per-guard probe rate (simulator)", d=1)
        macro("ProbeShareSim", r.probe_share_of_traffic_pct, "final/tab_overhead.csv probe share of simulated traffic")
    macro("ProbeShareReal", 0.44, "analytic, 2026-10-02 consensus, B=250, 2.5-min windows, 6 KB per relay crossed (fix Stage 0)")
    macro("ProbeKBpsGuardReal", 10.3, "analytic, 2026-10-02 consensus: guard->middle probes sent per guard", d=1)
    # ---- drift lemma
    dr = rd(FIX, "tab_c2_drift")
    if dr is not None:
        rows = [[r.version, r.run, int(r.step_viol_seeds_A), f"{r.cum_ratio_max_A:.2f}", f"{r.cum_ratio_max_rand:.2f}", f"{r.hon_seats_min:.2f}"]
                for _, r in dr.iterrows()]
        macro("DriftMaxRatio", float(dr.cum_ratio_max_A.max()), "fix/tab_c2_drift.csv max cumulative ratio over all runs (accomplices)")
        macro("DriftViolations", int(dr.step_viol_seeds_A.sum() + dr.step_viol_seeds_rand.sum()), "fix/tab_c2_drift.csv per-step violations, all runs", d=0)
        tables.append(tex_table("tab:drift", "Drift-lemma check: seeds with a per-step violation, the largest cumulative ratio "
                                "$\\bar\\pi^t/\\max(\\bar\\pi^0, e^{\\theta}\\max_{s\\le t} d^s)$ for the accomplices and for 20 random "
                                "relays, and the smallest honest seat fraction.",
                                ["Version", "Run", "Violations", "Ratio (A)", "Ratio (random)", "Honest seats"], rows, "llrrrr"))
    # ---- chosen version (overnight N3), if present
    for tag, d_ in (("Chosen", OVN), ("Median", os.path.join(OVN, "n3b"))):
        n3 = os.path.join(d_, "tab_n3_efficiency_own_guards.csv")
        if not os.path.exists(n3):
            continue
        x = pd.read_csv(n3)
        r = x.iloc[0]
        src = os.path.relpath(n3, ROOT)
        for s in sig:
            mm, hh = parse_cell(r[f"σ={s}"])
            macro(mname("ExcessOwn", tag, "Sig", s), mm, f"{src} {r.scheme} sigma={s}", hh)
        for c, nm in (("switch", "SwitchOwn"), ("drop", "DropOwn")):
            mm, hh = parse_cell(r[c])
            macro(mname(nm, tag), mm, f"{src} {r.scheme} {c}", hh)
    final_version(tables, sig)
    with open(OUT, "w") as f:
        f.write("% Generated by python -m regretor.experiments.paper_tables -- do not edit by hand.\n"
                "% Needs \\usepackage{booktabs}.\n\n")
        f.write("\n".join(LINES) + "\n\n")
        f.write("\n".join(tables))
    print(f"wrote {OUT}: {len(MACROS)} macros, {len(tables)} tables")


R3 = os.path.join(ROOT, "r3")


def cellx(s):
    """'3.43 ± 0.02' -> '3.43 $\\pm$ 0.02' (keeps '–')."""
    return tex(str(s)) if isinstance(s, str) else pm(s, None)


def final_version(tables, sig):
    """Round 3: the final version (c-cp median + median-of-means + B_c proportional to pool size), macros prefixed Final."""
    eff = rd(R3, "tab_d6_efficiency_own_guards")
    if eff is None:
        return
    src = "r3/tab_d6_efficiency_own_guards.csv"
    rows = []
    for _, r in eff.iterrows():
        nm = str(r.scheme)
        tag = ("FinalHeadline" if "headline" in nm else "FinalAlt") if nm.startswith("Final") else \
            {"FlashFlow": "FlashFlowRthree", "PeerFlow": "PeerFlowRthree", "Tor (sbws)": "SbwsRthree"}.get(nm.split(",")[0])
        row = [nm.replace(" — headline", " (headline)")]
        for s in sig:
            m, h = parse_cell(r[f"σ={s}"]); row.append(pm(m, h, 2))
            if tag:
                macro(mname("ExcessOwn", tag, "Sig", s), m, f"{src} {nm} sigma={s}", h)
        for c, mn in (("switch", "SwitchOwn"), ("drop", "DropOwn")):
            m, h = parse_cell(r[c]); row.append(pm(m, h, 2))
            if tag:
                macro(mname(mn, tag), m, f"{src} {nm} {c}", h)
        rec = r.get("recovery (min) [seeds]", "")
        row.append(cellx(rec) if isinstance(rec, str) and rec.strip() else "--")
        rows.append(row)
    tables.append(tex_table("tab:final-eff", "Final version: excess congestion cost (\\%) with guards from each scheme's own weights "
                            "(Ours: the middle reference averaged as stated). Static: hours 3--4; switching: from 30\\,min; drop: "
                            "30--60\\,min after the drop; recovery: minutes (seeds recovered). 654 relays, seeds 3000--3009.",
                            ["Scheme"] + [f"$\\sigma={s}$" for s in sig] + ["Switching", "Drop", "Recovery"], rows, "l" + "r" * 7))
    rtt = rd(R3, "tab_d6_rtt_vs_flashflow")
    if rtt is not None:
        rows = []
        for _, r in rtt.iterrows():
            rows.append([f"{r.guards} {r.sigma}"] + [cellx(r[c]) for c in ("p50 h3-4: ours / FF (s)", "p90 h3-4: ours / FF (s)", "p90 h3-4 diff",
                                                                            "overloaded h3-4: ours / FF (%)", "overloaded h3-4 diff")])
            if r.guards == "(iii)":
                a = str(r["p90 h3-4: ours / FF (s)"]).split("/")
                macro(mname("FinalPNinety", r.sigma), parse_cell(a[0])[0], f"r3/tab_d6_rtt_vs_flashflow.csv {r.guards} {r.sigma} p90 h3-4 (s)")
                macro(mname("FlashFlowPNinety", r.sigma), parse_cell(a[1])[0], f"r3/tab_d6_rtt_vs_flashflow.csv {r.sigma} FlashFlow p90 h3-4 (s)")
                a = str(r["overloaded h3-4: ours / FF (%)"]).split("/")
                macro(mname("FinalOverloaded", r.sigma), parse_cell(a[0])[0], f"r3/tab_d6_rtt_vs_flashflow.csv {r.guards} {r.sigma} RTT>25s h3-4 (%)")
        tables.append(tex_table("tab:final-rtt", "Final version vs FlashFlow (both with own guards): circuit RTT in hours 3--4, "
                                "paired $t$-test over seeds (* $p<0.05$); overloaded = RTT above 25\\,s.",
                                ["Guards, $\\sigma$", "p50 (s)", "p90 (s)", "p90 diff", "Overloaded (\\%)", "Diff"], rows, "lrrrrr"))
    cap = rd(R3, "tab_d6_capture")
    if cap is not None:
        rows = []
        for _, r in cap.iterrows():
            rows.append([r.strategy, cellx(r["share h1–6 (%)"]), cellx(r["excess (%)"]),
                         r.get("Thm 6.4 violated", "") if isinstance(r.get("Thm 6.4 violated", ""), str) else "",
                         r.get("lemma-corrected bound violated", "") if isinstance(r.get("lemma-corrected bound violated", ""), str) else ""])
            m, h = parse_cell(r["share h1–6 (%)"])
            macro(mname("FinalCapture", re.sub(r"[^A-Za-z0-9]", "", r.strategy.split(" (")[0])), m, f"r3/tab_d6_capture.csv {r.strategy}", h)
        tables.append(tex_table("tab:final-capture", "Final version: capture by dishonest choosers over 6\\,h (accomplices' share of "
                                "choices, capacity 9.94\\%), excess, and seeds violating Theorem~6.4 / the drift-lemma-corrected bound.",
                                ["Strategy", "Share (\\%)", "Excess (\\%)", "Thm 6.4", "Corrected"], rows, "lrrrr"))
    gm = rd(R3, "tab_d6_gaming")
    if gm is not None:
        rows = []
        for _, r in gm.iterrows():
            rows.append([r.attack, cellx(r["middle share (%)"]), cellx(r["exit share (%)"]), cellx(r["excess (%)"])])
            m, h = parse_cell(r["middle share (%)"])
            macro(mname("FinalAttackMid", re.sub(r"[^A-Za-z0-9]", "", r.attack)), m, f"r3/tab_d6_gaming.csv {r.attack} middle share", h)
            m, h = parse_cell(r["exit share (%)"])
            macro(mname("FinalAttackExit", re.sub(r"[^A-Za-z0-9]", "", r.attack)), m, f"r3/tab_d6_gaming.csv {r.attack} exit share", h)
        tables.append(tex_table("tab:final-gaming", "Final version: gaming (5\\% of capacity adversarial), attacker's share of middle "
                                "and exit choices in hours 3--4 and excess.", ["Attack", "Middle (\\%)", "Exit (\\%)", "Excess (\\%)"], rows, "lrrr"))
    ov = rd(R3, "tab_d6_overhead")
    if ov is not None:
        for _, r in ov.iterrows():
            if str(r.setting).startswith("real network, B_c = 1000"):
                macro("FinalProbeShareReal", float(r.network_share_pct), f"r3/tab_d6_overhead.csv {r.setting}", d=3)
            elif "9,357" in str(r.setting):
                macro("FinalProbeShareRealScaled", float(r.network_share_pct), f"r3/tab_d6_overhead.csv {r.setting}", d=3)
    sc = rd(R3, "tab_d3_scaling")
    if sc is not None:
        rows = [[int(r.relays), r.scheme, cellx(r["static σ=0.67 (%)"]), cellx(r["30–60 min after drop (%)"]), r.recovered] for _, r in sc.iterrows()]
        tables.append(tex_table("tab:final-scaling", "Scaling (seeds 3000--3002): static excess at $\\sigma=0.67$ and 30--60\\,min after a "
                                "drop (\\%), with $B_c$ fixed and proportional to the pool size.",
                                ["Relays", "Scheme", "Static", "Drop", "Recovered"], rows, "llrrr"))
    dr = rd(R3, "tab_d6_drift")
    if dr is not None:
        macro("FinalDriftViolations", int(dr.step_viol_seeds_A.sum() + dr.step_viol_seeds_rand.sum()), "r3/tab_d6_drift.csv per-step violations, all runs", d=0)
        macro("FinalDriftMaxRatio", float(dr.cum_ratio_max_A.max()), "r3/tab_d6_drift.csv max cumulative ratio (accomplices)")


if __name__ == "__main__":
    main()
