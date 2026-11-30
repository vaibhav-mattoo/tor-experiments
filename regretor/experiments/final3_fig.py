"""Final round: figures (3.15 × 1.25 in, one panel each, CSV each, overlap check) and paper_tables.tex."""
import json
import os

import numpy as np
import pandas as pd

from . import final as F
from . import final3 as T
from . import final3_b as B
from . import r4_report as RR
from . import r5 as C
from . import r6 as P

W6, R1H, R2H, R4H, R12H, STEP = T.W6, T.R1H, T.R2H, T.R4H, T.R12H, T.STEP
ms = T.ms
OUT, FIGD = T.OUT, T.FIGD
SH = {"final": "Ours", "delay": "Ours (delay-only)", "flashflow": "FlashFlow 24 h", "ff1h": "FlashFlow 1 h", "peerflow": "PeerFlow",
      "sbws": "sbws (5-day)", "vanilla": "Tor weights"}


def _logy(ax):
    """Log y only when the axis has positive data (a figure with missing runs stays drawable)."""
    vals = []
    for ln in ax.get_lines():
        vals += list(np.asarray(ln.get_ydata(), float))
    for p_ in ax.patches:
        vals.append(float(p_.get_height()))
    v = np.asarray(vals, float)
    if np.any(np.isfinite(v) & (v > 0)):
        ax.set_yscale("log")


GLONG = {"drop φ=0.2": "drops 1/5 of circuits", "drop φ=0.5": "drops 1/2 of circuits", "selective DoS": "selective DoS",
         "favour-new f=0.5": "favors young circuits (50%)", "favour-new f=0.8": "favors young circuits (80%)",
         "favour probes a=0.8": "serves probes first (0.8)", "favour probes a=0.95": "serves probes first (0.95)",
         "favour probes a=0.99": "serves probes first (0.99)", "favour tests": "serves tests first",
         "favour tests + favour probes a=0.95 (single relay)": "probes + tests, one relay",
         "favour members a=0.5": "serves members first (0.5)", "favour members a=0.87": "serves members first (0.87)",
         "dishonest members (framing)": "framing honest relays", "geo spoof +50 ms": "spoofs location (+50 ms)",
         "baseline inflation +150 ms (first 2 h)": "inflates baseline early"}


def figures(res, S):
    os.makedirs(FIGD, exist_ok=True)
    RR.FIGD = FIGD
    plt = RR.plt_setup()
    COL = dict(RR.COL, ff1h="#66C2A5", final=RR.COL["ours"], delay="#7fa3d6")
    issues = {}
    keys = ["final"] + ([] if B.same() else ["delay"]) + B.BK

    def new():
        return plt.subplots(figsize=(3.15, 1.25), constrained_layout=True)

    def legend_right(ax, **kw):
        ax.legend(frameon=False, loc="center left", bbox_to_anchor=(1.0, 0.5), handlelength=1.2, **kw)

    # efficiency
    fig, ax = new(); rows = []
    xs = [float(c[2:]) for c in B.SIGS]
    for k in keys:
        ys = [S.get((k, c), {}).get("excess_j", (np.nan, np.nan)) for c in B.SIGS]
        ax.plot(xs, [y[0] for y in ys], marker="o", ms=2, color=COL[k], label=SH[k], lw=1.4 if k == "final" else 0.8)
        rows += [{"scheme": SH[k], "sigma": x, "joint_pct": y[0], "ci95": y[1], "delay_pct": S.get((k, c), {}).get("excess_d", (np.nan,))[0]}
                 for x, y, c in zip(xs, ys, B.SIGS)]
    _logy(ax); ax.set_xlabel("consensus weight error σ"); ax.set_ylabel("excess, joint (%)")
    legend_right(ax)
    issues["fig_efficiency"] = RR.savefig(fig, "fig_efficiency", pd.DataFrame(rows))

    # drop: per-minute series (old metric as in the caption; CSV has both)
    fig, ax = new(); rows = []
    for k in ["final"] + ([] if B.same() else ["delay"]) + ["flashflow", "ff1h", "peerflow"]:
        key = ("F2", k, "drop") if k in ("final", "delay") else ("F2b", k, "drop")
        os_ = res.get(key, [])
        if not os_:
            continue
        off = W6 if k in ("final", "delay") else 0
        n = R2H if k in ("final", "delay") else R4H
        A = np.array([np.asarray(o["excess"][off:off + n], float) for o in os_])
        J = np.array([np.asarray(o["excess_joint"][off:off + n], float) for o in os_])
        m = pd.Series(np.nanmean(A, 0)).rolling(6, min_periods=1).mean().values
        mj = pd.Series(np.nanmean(J, 0)).rolling(6, min_periods=1).mean().values
        t = (np.arange(len(m)) - STEP) * 10 / 60
        ax.plot(t, 100 * m, color=COL[k], label=SH[k], lw=1.4 if k == "final" else 0.8)
        rows += [{"scheme": SH[k], "min_after_drop": a, "old_excess_pct": 100 * b, "joint_excess_pct": 100 * c_} for a, b, c_ in zip(t[::6], m[::6], mj[::6])]
        if k == "final":
            t_end = t[-1]
    ax.axvline(0, color="k", lw=0.4, ls=":"); _logy(ax); ax.set_xlim(-30, 120)
    if "t_end" in locals():
        ax.axvline(t_end, color=COL["final"], lw=0.4, ls=":")
        ax.text(t_end + 1, ax.get_ylim()[0] * 1.15, "end of\nour runs", fontsize=4, color=COL["final"], va="bottom")
    ax.set_xlabel("minutes after the drop"); ax.set_ylabel("excess, old (%)")
    legend_right(ax)
    issues["fig_drop"] = RR.savefig(fig, "fig_drop", pd.DataFrame(rows))

    # gaming (F7): each attack's ratio to its own fair share (as in the F7 table: max over middle/exit of share ÷ passive share;
    # single relay vs a single passive relay; framing: accomplices' share ÷ capacity), horizontal bars, one row per attack
    fig, ax = new(); rows = []
    t7 = B.f7(res)
    t7 = t7[~t7["attack"].astype(str).str.startswith("none")]
    fig.set_size_inches(3.15, 0.14 * len(t7) + 0.45)
    for i, (_, r_) in enumerate(t7.iterrows()):
        try:
            v = float(r_["max ratio to fair share"])
        except (TypeError, ValueError):
            v = np.nan
        ax.barh(i, v, color=COL["final"], height=0.6)
        rows.append({"attack": r_["attack"], "ratio_to_fair_share": v, "middle_share_pct": r_.get("middle share (%)", ""),
                     "exit_share_pct": r_.get("exit share (%)", "")})
    ax.axvline(1.0, color="k", lw=0.5, ls="--"); ax.axvline(2.0, color="k", lw=0.4, ls=":")
    ax.set_yticks(range(len(t7))); ax.set_yticklabels([GLONG.get(n, B.GSHORT.get(n, n)) for n in t7["attack"]], fontsize=5)
    ax.invert_yaxis()
    ax.set_xlabel("attacker share ÷ fair share", fontsize=5)
    fig.tight_layout(pad=0.2)
    issues["fig_gaming"] = RR.savefig(fig, "fig_gaming", pd.DataFrame(rows))

    # queue model: curves, band, Shadow binned cell means
    fig, ax = new(); rows = []
    cv = T.curves()
    sm = json.load(open(T.SMOOTH_F))
    lo, hi = np.asarray(cv["low"]["w_s"]), np.asarray(cv["high"]["w_s"])
    ax.fill_between(cv["central"]["w_rho"], 1000 * lo, 1000 * hi, color="#7fa3d6", alpha=0.35, lw=0, label="bootstrap band")
    ax.plot(cv["central"]["w_rho"], 1000 * np.asarray(cv["central"]["w_s"]), color=COL["final"], lw=1.2, label="smooth fit (used)")
    ax.plot(cv["isotonic"]["w_rho"], 1000 * np.asarray(cv["isotonic"]["w_s"]), color="#999999", lw=0.8, ls="--", label="isotonic")
    old = json.load(open(os.path.join(T.common.DATA_DIR, "r5", "w_fit.json")))
    for n in ("central", "low", "high", "isotonic"):
        rows += [{"curve": n, "rho": a, "w_ms": 1000 * b} for a, b in zip(cv[n]["w_rho"], cv[n]["w_s"])]
    rows += [{"curve": "r5 model (replaced)", "rho": a, "w_ms": 1000 * b} for a, b in zip(old["w_rho"], old["w_s"])]
    bins = sm.get("binned", [])
    if bins:
        bx = [np.mean([float(z) for z in b_["rho_bin"].split("-")]) for b_ in bins]
        by = [1000 * b_["mean_q_s"] for b_ in bins]
        be = [[1000 * (b_["mean_q_s"] - b_["ci95"][0]) for b_ in bins], [1000 * (b_["ci95"][1] - b_["mean_q_s"]) for b_ in bins]]
        ax.errorbar(bx, by, yerr=be, fmt="o", ms=1.8, color="k", lw=0.5, capsize=1, label="Shadow (bin mean, 95% CI)")
        rows += [{"curve": "Shadow binned cells", "rho": a, "w_ms": b, "n": b_["n"]} for a, b, b_ in zip(bx, by, bins)]
    ax.set_xlabel("utilization ρ"); ax.set_ylabel("w(ρ) (ms)"); ax.set_ylim(0, 75)
    ax.legend(frameon=False, loc="upper left", handlelength=1.4, fontsize=4.2)
    issues["fig_queue_model"] = RR.savefig(fig, "fig_queue_model", pd.DataFrame(rows))

    # switching: joint excess over the measurement phase
    fig, ax = new(); rows = []
    for k in ["final", "flashflow", "ff1h", "peerflow"]:
        key = ("F2", k, "switch") if k == "final" else ("F2b", k, "switch")
        os_ = res.get(key, [])
        if not os_:
            continue
        off = W6 if k == "final" else 0
        J = np.array([np.asarray(o["excess_joint"][off:off + R2H], float) for o in os_])
        m = pd.Series(np.nanmean(J, 0)).rolling(6, min_periods=1).mean().values
        t = np.arange(len(m)) * 10 / 60
        ax.plot(t, 100 * m, color=COL[k], label=SH[k], lw=1.4 if k == "final" else 0.8)
        rows += [{"scheme": SH[k], "minutes": a, "joint_pct": 100 * b} for a, b in zip(t[::6], m[::6])]
    for j in range(2):
        ax.axvline((C.FIRST + 360 * j) * 10 / 60, color="k", lw=0.4, ls=":")
    _logy(ax); ax.set_xlabel("minutes (capacity switches dotted)"); ax.set_ylabel("excess, joint (%)")
    legend_right(ax)
    issues["fig_switching"] = RR.savefig(fig, "fig_switching", pd.DataFrame(rows))

    # long runs: hourly means over 12 h
    fig, ax = new(); rows = []
    for k, key, off in (("final", ("F3", "final"), W6), ("flashflow", ("F3b", "flashflow"), 0), ("ff1h", ("F3b", "ff1h"), 0), ("peerflow", ("F3b", "peerflow"), 0)):
        os_ = res.get(key, [])
        if not os_:
            continue
        hm = [ms([100 * np.nanmean(o["excess_joint"][off + h * R1H:off + (h + 1) * R1H]) for o in os_])[0] for h in range(12)]
        ax.plot(np.arange(12) + 0.5, hm, marker="o", ms=1.8, color=COL[k], label=SH[k], lw=1.4 if k == "final" else 0.8)
        rows += [{"scheme": SH[k], "hour": h, "joint_pct": v} for h, v in enumerate(hm)]
    _logy(ax); ax.set_xlabel("hour of 12-h hourly switching"); ax.set_ylabel("excess, joint (%)")
    legend_right(ax)
    issues["fig_long_runs"] = RR.savefig(fig, "fig_long_runs", pd.DataFrame(rows))

    # capture
    fig, ax = new(); rows = []
    for i, (nm, _) in enumerate(B.CAPS):
        os_ = res.get(("F4", nm), [])
        v = ms([F.share(o, slice(W6 + R1H, None)) for o in os_])
        ax.bar(i, v[0], yerr=v[1], color=COL["final"], width=0.6, error_kw={"lw": 0.5, "capsize": 1})
        rows.append({"strategy": nm, "share_pct": v[0], "ci95": v[1], "capacity_pct": F.cap_of(os_) if os_ else np.nan})
    capv = np.nanmean([r_["capacity_pct"] for r_ in rows]) if rows else P.CAPACITY_ACC
    ax.axhline(capv, color="k", lw=0.5, ls="--")
    CAP_SHORT = {"honest": "honest", "persistent": "persist.", "bait-and-switch": "bait-sw.", "extreme β=0.2": "extr. .2", "extreme β=0.3": "extr. .3"}
    ax.set_xticks(range(len(B.CAPS))); ax.set_xticklabels([CAP_SHORT.get(nm, nm) for nm, _ in B.CAPS], fontsize=5)
    ax.set_ylabel("accomplices' share (%)")
    issues["fig_capture"] = RR.savefig(fig, "fig_capture", pd.DataFrame(rows))

    # MirageFlow
    fig, ax = new(); rows = []
    for j, n in enumerate((5, 20)):
        for i, k in enumerate(("final", "flashflow", "sbws")):
            os_ = res.get(("F8", k, n), [])
            v = ms([F.share(o, slice(W6 if k == "final" else 3 * R1H, None)) for o in os_])
            ax.bar(j * 4 + i, v[0], yerr=v[1], color=COL[k], width=0.8, error_kw={"lw": 0.5, "capsize": 1}, label=SH[k] if j == 0 else None)
            rows.append({"cluster_n": n, "scheme": SH[k], "share_pct": v[0], "ci95": v[1]})
    ax.axhline(4.92, color="k", lw=0.5, ls="--"); ax.set_xticks([1, 5]); ax.set_xticklabels(["cluster n = 5", "cluster n = 20"])
    ax.set_ylabel("attacker share (%)"); legend_right(ax)
    issues["fig_mirageflow"] = RR.savefig(fig, "fig_mirageflow", pd.DataFrame(rows))

    # ablation
    fig, ax = new(); rows = []
    ab = B.ablations(B.fo())
    for i, (nm, _) in enumerate(ab):
        a = T.osum(res.get(("F9", nm, "σ=0.67"), []), "σ=0.67").get("excess_j", (np.nan, np.nan))
        b = T.osum(res.get(("F9", nm, "drop"), []), "drop").get("excess_j", (np.nan, np.nan))
        ax.bar(i - 0.18, a[0], width=0.34, color=COL["final"], label="static" if i == 0 else None)
        ax.bar(i + 0.18, b[0], width=0.34, color="#7fa3d6", label="after drop" if i == 0 else None)
        rows.append({"arm": nm, "static_joint": a[0], "static_ci95": a[1], "drop_joint": b[0], "drop_ci95": b[1]})
    _logy(ax); ax.set_xticks(range(len(ab))); ax.set_xticklabels(B.ABL_SHORT[:len(ab)], fontsize=4.4); ax.set_ylabel("excess, joint (%)")
    ax.legend(frameon=False, loc="upper left", ncol=2, handlelength=1.0)
    issues["fig_ablation"] = RR.savefig(fig, "fig_ablation", pd.DataFrame(rows))

    # RTT CDF
    from ..metrics import LAT_EDGES
    fig, ax = new(); rows = []
    for k, key in (("final", ("F1", "final", "σ=0.67")), ("flashflow", ("F1b", "flashflow", "σ=0.67")), ("vanilla", ("F1b", "vanilla", "σ=0.67"))):
        hs = [o["lat_hist_late"] for o in res.get(key, []) if o.get("lat_hist_late") is not None]
        if not hs:
            continue
        h = np.sum(hs, 0); cdf = np.cumsum(h) / h.sum()
        ax.plot(LAT_EDGES[1:], cdf, color=COL[k], label=SH[k], lw=1.4 if k == "final" else 0.8)
        rows += [{"scheme": SH[k], "rtt_s": x, "cdf": y} for x, y in zip(LAT_EDGES[1:], cdf)]
    ax.set_xscale("log"); ax.set_xlim(0.05, 30); ax.set_xlabel("circuit RTT (s), static σ = 0.67"); ax.set_ylabel("CDF")
    ax.legend(frameon=False, loc="lower right", handlelength=1.2)
    issues["fig_rtt_cdf"] = RR.savefig(fig, "fig_rtt_cdf", pd.DataFrame(rows))

    # cold start
    fig, ax = new(); rows = []
    for c, col in (("σ=0", "#0047AB"), ("σ=0.67", "#D55E00")):
        os_ = res.get(("F1", "final", c), [])
        if not os_:
            continue
        A = np.array([np.asarray(o["excess_joint"][:W6 + R2H], float) for o in os_])
        m = pd.Series(100 * np.nanmean(A, 0)).rolling(30, min_periods=1).mean().values
        t = np.arange(len(m)) * 10 / 3600
        ax.plot(t, m, color=col, lw=1.0, label=c)
        rows += [{"sigma": c, "hours": a, "joint_pct": b} for a, b in zip(t[::18], m[::18])]
    ax.axvline(6, color="k", lw=0.4, ls=":"); _logy(ax); ax.set_xlabel("hours from cold start (Tor weights)"); ax.set_ylabel("excess, joint (%)")
    ax.legend(frameon=False, loc="upper right", handlelength=1.2)
    issues["fig_coldstart"] = RR.savefig(fig, "fig_coldstart", pd.DataFrame(rows))

    # regret vs lemma bound (A1)
    fig, ax = new(); rows = []
    p = os.path.join(OUT, "tab_a1_regret.csv")
    if os.path.exists(p):
        a1 = pd.read_csv(p)
        a1 = a1[a1["position"] == "middle"]
        lab = [f"{r_['run'].replace('static ', '').replace('extreme capture ', 'extr. ').replace('switching (12 h)', '12-h sw.')}, {r_['interval']}" for _, r_ in a1.iterrows()]
        x = np.arange(len(a1))
        ax.bar(x - 0.18, a1["regret per update"].astype(float), width=0.34, color=COL["final"], label="regret / update")
        ax.bar(x + 0.18, a1["bound: KL + step + bias"].astype(float), width=0.34, color="#7fa3d6", label="lemma bound")
        ax.set_xticks(x); ax.set_xticklabels(lab, fontsize=3.0, rotation=60, ha="right", rotation_mode="anchor")
        _logy(ax); ax.set_ylabel("per update (middle)", fontsize=5)
        ax.legend(frameon=False, loc="upper left", ncol=2, handlelength=1.0, fontsize=4.5)
        rows = a1.to_dict("records")
    issues["fig_regret"] = RR.savefig(fig, "fig_regret", pd.DataFrame(rows))
    json.dump(issues, open(os.path.join(FIGD, "overlap_check.json"), "w"), indent=1, ensure_ascii=False)
    print("overlap check:", {k: len(v) for k, v in issues.items()}, flush=True)
    return issues


def tex():
    from . import paper_tables as PT
    PT.LINES.clear(); PT.MACROS.clear()
    tabs = []
    spec = [("tab_headline", "tab:f3-headline", "Headline (10 seeds; central queue curve).", "Head"),
            ("tab_f1_efficiency", "tab:f3-eff", "Efficiency vs consensus error (10 seeds).", "Eff"),
            ("tab_f2_dynamics", "tab:f3-dyn", "Aligned switching and capacity drop, guards fixed (10 seeds).", "Dyn"),
            ("tab_f3_12h", "tab:f3-long", "12-h aligned switching (5 seeds).", "Long"),
            ("tab_f4_capture", "tab:f3-capture", "Capture by dishonest choosers (10 seeds).", "Cap"),
            ("tab_f5_rtt", "tab:f3-rtt", "RTT distribution (paired, 10 seeds).", "Rtt"),
            ("tab_f6_guard_guessing", "tab:f3-guess", "Guard guessing.", "Guess"),
            ("tab_f7_gaming", "tab:f3-gaming", "Gaming (5 seeds).", "Game"),
            ("tab_f8_mirageflow", "tab:f3-mirage", "MirageFlow (5 seeds).", "Mirage"),
            ("tab_sensitivity_curves", "tab:f3-sens", "Sensitivity to the queue curve.", "Sens"),
            ("tab_f9_ablation", "tab:f3-ablation", "Ablation (3 seeds).", "Abl"),
            ("tab_f10_scaling", "tab:f3-scaling", "Scaling (3 seeds).", "Scale"),
            ("tab_t_bounds", "tab:f3-bounds", "Per-update movement bound.", "Bound"),
            ("tab_a1_regret", "tab:f3-regret", "Interval regret vs the lemma bound.", "Reg"),
            ("tab_a1_equilibrium_gap", "tab:f3-eqgap", "Equilibrium gap.", "Eq"),
            ("tab_a2_implied_loss", "tab:f3-implied", "Implied-loss bias.", "Impl"),
            ("tab_a4_costs", "tab:f3-costs", "Real-network costs.", "Cost"),
            ("tab_c7_coldstart", "tab:f3-cold", "Cold start.", "Cold"),
            ("tab_curves", "tab:f3-curves", "Queue curves w(ρ) (ms).", "Curve"),
            ("tab_pilot", "tab:f3-pilot", "Pilot targets (tuning seeds).", "Pilot"),
            ("tab_r1_curve_robustness", "tab:f3-a1", "A1 curve robustness (tuning seeds).", "Aone"),
            ("tab_r2_dstar_validation", "tab:f3-a2", "A2 D* validation.", "Atwo"),
            ("tab_r3_oracle_ladder", "tab:f3-a3", "A3 oracle ladder (tuning seeds).", "Athree"),
            ("tab_r4_tuning", "tab:f3-a4", "A4 tuning (tuning seeds).", "Afour"),
            ("tab_a5_cap_sync", "tab:f3-a5", "A5 synchronised cap (tuning seeds).", "Afive"),
            ("tab_a5_test_traffic", "tab:f3-a5traffic", "A5 test traffic (analytic).", "Afivet"),
            ("tab_a6_anchored", "tab:f3-a6", "A6 capacity-anchored utilisation (tuning seeds).", "Asix"),
            ("tab_a6_attacks", "tab:f3-a6att", "A6 attacks (tuning seeds).", "Asixatt"),
            ("tab_a6_test_traffic", "tab:f3-a6traffic", "A6 test traffic (analytic).", "Asixt")]
    for name, label, cap, tag in spec:
        p = os.path.join(OUT, name + ".csv")
        if not os.path.exists(p):
            continue
        try:
            df = pd.read_csv(p).fillna("")
        except pd.errors.EmptyDataError:
            continue
        if df.empty:
            continue
        cols = list(df.columns)
        rows = [[PT.tex(str(v)) for v in r] for r in df.values.tolist()]
        tabs.append(PT.tex_table(label, cap, [PT.tex(str(c)) for c in cols], rows, "l" * min(2, len(cols)) + "r" * max(0, len(cols) - 2)))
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
                    nm = "Fin" + PT.mname(tag) + rk + PT.mname(str(c))[:30]
                    if nm in PT.MACROS:
                        continue
                    PT.macro(nm, m, f"final3/{name}.csv row {i} col '{c}'", h if not np.isnan(h) else None, d=3 if abs(m) < 1 else 2)
    path = os.path.join(OUT, "paper_tables.tex")
    with open(path, "w") as f:
        f.write("% Generated by python -m regretor.experiments.final3 --item Breport -- do not edit by hand. Final round.\n"
                "% Needs \\usepackage{booktabs}.\n\n" + "\n".join(PT.LINES) + "\n\n" + "\n".join(tabs))
    print(f"wrote {path}: {len(PT.MACROS)} macros, {len(tabs)} tables", flush=True)
