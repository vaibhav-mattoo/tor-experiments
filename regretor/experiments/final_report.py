"""Markdown tables (mean ± 95% CI) from the final campaign's CSVs -> results/data/final/TABLES.md.

python -m regretor.experiments.final_report
"""
import os

import numpy as np
import pandas as pd

D = "results/data/final"


def pm(m, h, d=2):
    if m is None or (isinstance(m, float) and np.isnan(m)):
        return "–"
    if h is None or (isinstance(h, float) and np.isnan(h)):
        return f"{m:.{d}f}"
    return f"{m:.{d}f} ± {h:.{d}f}"


def table(df, cols, head):
    out = ["| " + " | ".join(head) + " |", "|" + "---|" * len(head)]
    for _, r in df.iterrows():
        cells = []
        for c in cols:
            if isinstance(c, tuple):
                cells.append(pm(r.get(c[0]), r.get(c[1])))
            else:
                v = r.get(c)
                cells.append(f"{v:.2f}" if isinstance(v, (float, np.floating)) else str(v))
        out.append("| " + " | ".join(cells) + " |")
    return "\n".join(out)


def rd(name):
    p = os.path.join(D, name + ".csv")
    return pd.read_csv(p) if os.path.exists(p) else None


def main():
    md = ["# Final campaign tables (654 relays, report seeds 3000-3009, mean ± 95% CI)\n"]
    e = rd("tab_efficiency")
    if e is not None:
        md.append("## Efficiency vs consensus-weight error σ: excess cost (%), hours 3–4 of 4 h (2-h value in brackets)\n")
        piv = []
        for sc, g in e.groupby("scheme", sort=False):
            row = {"scheme": sc}
            for _, r in g.iterrows():
                row[f"σ={r.sigma}"] = f"{pm(r.excess_pct, r.excess_pct_ci)} ({r.excess_2h_pct:.2f})"
            piv.append(row)
        p = pd.DataFrame(piv)
        md.append(table(p, list(p.columns), list(p.columns)))
        md.append("\n### Latency at σ = 0.67\n")
        s = e[e.sigma.astype(str).isin(["0.67"])]
        md.append(table(s, ["scheme", ("p50_s", "p50_s_ci"), ("slow_1s_pct", "slow_1s_pct_ci"), ("overloaded_pct", "overloaded_pct_ci"),
                            ("probe_traffic_pct", "probe_traffic_pct_ci"), ("tv_mid_pct", "tv_mid_pct_ci"), ("tv_exit_pct", "tv_exit_pct_ci")],
                        ["scheme", "median RTT (s)", "> 1 s (%)", "overloaded (%)", "probe traffic (%)", "TV mid (%)", "TV exit (%)"]))
    o = rd("tab_overhead")
    if o is not None:
        md.append("\n## Probe overhead (6 KB probes, B = 250, 2.5-min windows)\n")
        md.append(table(o, list(o.columns), list(o.columns)))
    d = rd("tab_dynamics")
    if d is not None:
        md.append("\n## Capacity drop at 37 min (25 % of capacity to 1/5) and hourly switching\n")
        dd = d[d.condition == "drop"]
        md.append(table(dd, ["scheme", ("pre_pct", "pre_ci"), ("0_30_pct", "0_30_ci"), ("30_60_pct", "30_60_ci"), ("end_pct", "end_ci"),
                             ("recovery_min", "recovery_ci"), "recovered_seeds"],
                        ["scheme", "before (%)", "0–30 min (%)", "30–60 min (%)", "last 12 min (%)", "recovery (min)", "seeds recovered"]))
        ds = d[d.condition == "switch"]
        md.append("\n" + table(ds, ["scheme", ("excess_pct", "excess_ci")], ["scheme", "excess, hourly switching (%)"]))
    m = rd("fig_mirageflow")
    if m is not None:
        md.append("\n## MirageFlow: attacker's share of middle/exit choices (%), hours 3–4\n")
        piv = m.pivot_table(index="scheme", columns="cluster_n", values="att_share_pct", sort=False).reset_index()
        piv.columns = [str(c) for c in piv.columns]
        md.append(table(piv, list(piv.columns), ["scheme"] + [f"n={c}" for c in piv.columns[1:]]))
        md.append(f"\n(attacker's capacity {m.capacity_share_pct.iloc[0]:.2f} %)")
    g = rd("tab_gaming")
    if g is not None:
        md.append("\n## Gaming the probes (5 % of capacity adversarial), hours 3–4\n")
        md.append(table(g, ["attack", "version", ("mid_share_pct", "mid_share_ci"), ("exit_share_pct", "exit_share_ci"),
                            ("excess_pct", "excess_ci"), "capacity_share_pct"],
                        ["attack", "version", "middle share (%)", "exit share (%)", "excess (%)", "capacity (%)"]))
    c = rd("tab_capture")
    if c is not None:
        md.append("\n## Capture by 20 % dishonest choosers (6 h): accomplices' share of choices (%)\n")
        cc = c[c.strategy != "bound check (Thm. 6.4)"]
        md.append(table(cc, ["version", "strategy", ("share_h1_6_pct", "share_h1_6_ci"), ("share_h5_6_pct", "share_h5_6_ci"),
                             ("excess_pct", "excess_ci"), "capacity_share_pct"],
                        ["version", "strategy", "hours 1–6", "hour 6", "excess (%)", "capacity (%)"]))
    t = rd("tab_thm64_decomposition")
    if t is not None:
        md.append("\n## Theorem 6.4 decomposition (cumulative excess circuits through accomplices at the middle position, 6 h)\n")
        agg = t.groupby(["version", "strategy"], sort=False).agg(
            n=("seed", "size"), lhs=("lhs", "mean"), dishonest=("dishonest", "mean"), honest_eq=("honest_eq", "mean"),
            poisoning=("poisoning", "mean"), bound=("thm64_bound", "mean"), violated=("thm64_violated", "sum"),
            corrected=("corrected_bound", "mean"), corrected_violated=("corrected_violated", "sum"),
            slack=("corrected_slack", "mean")).reset_index()
        md.append(table(agg, list(agg.columns), list(agg.columns)))
    th = rd("tab_theta1")
    if th is not None:
        md.append("\n## θ₁ sweep and shared lists\n")
        md.append(table(th, ["arm", ("excess_pct", "excess_ci"), ("excess_2h_pct", "excess_2h_ci"), ("drop_30_60_pct", "drop_30_60_ci"),
                             ("guess_n200_pct", "guess_n200_ci"), ("guess_n1000_pct", "guess_n1000_ci"), "tor_guess_pct",
                             ("capture_pct", "capture_ci"), "capacity_share_pct"],
                        ["arm", "excess h3–4 (%)", "excess h2 (%)", "after drop (%)", "guess @200 (%)", "guess @1000 (%)",
                         "Tor guess (%)", "capture (%)", "capacity (%)"]))
    lo = rd("fig_long_runs")
    if lo is not None:
        md.append("\n## 12-hour runs, 30 % of relays change capacity hourly: excess (%) per 3-hour block\n")
        md.append(table(lo, ["scheme", "dishonest_choosers"] + [(f"excess_h{h}_{h + 3}_pct", f"excess_h{h}_{h + 3}_ci") for h in (0, 3, 6, 9)],
                        ["scheme", "dishonest", "0–3 h", "3–6 h", "6–9 h", "9–12 h"]))
    a = rd("fig_ablation")
    if a is not None:
        md.append("\n## Ablation of (a)\n")
        md.append(table(a, ["arm", ("excess_pct", "excess_ci"), "excess_2h_pct", ("drop_30_60_pct", "drop_30_60_ci")],
                        ["arm", "static h3–4 (%)", "static h2 (%)", "30–60 min after drop (%)"]))
    et = rd("tab_eta")
    if et is not None:
        md.append("\n## Step size η for (a) (capacity drop)\n")
        md.append(table(et, ["eta", ("drop_30_60_pct", "drop_30_60_ci"), ("phi_up_pct", "phi_up_ci")],
                        ["η", "30–60 min after drop (%)", "windows where Φ rises (%)"]))
    with open(os.path.join(D, "TABLES.md"), "w") as f:
        f.write("\n".join(md) + "\n")
    print("\n".join(md))


if __name__ == "__main__":
    main()
