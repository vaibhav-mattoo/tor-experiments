"""Six leave-one-out figures for Balance-RegreTor v2 (Tor simulator).

python -m regretor.experiments.essential [--jobs 11]

300 relays / 5k clients, 720 rounds (2 h), seeds 2000-2002, steady state = second half.
Figures -> results/figures/essential/, CSVs -> results/data/essential/, cache -> results/cache_essential/.
"""
import argparse
import json
import os
import time

import numpy as np
import pandas as pd

from . import common
from .common import DATA_DIR, FIG_DIR, REF, agg, build, smooth, style

SEEDS = [2000, 2001, 2002]
SCALE = "small"
R = 720
STEP = 222  # 37 min, not aligned with the hourly refresh at 360
OUT_F = os.path.join(FIG_DIR, "essential")
OUT_D = os.path.join(DATA_DIR, "essential")
C_V2, C_ABL, C_ABL2, C_ORIG, C_VAN = "#2a78d6", "#e34948", "#9b4dca", "#4a3aa7", "#eb6834"
BASE = {"time": {"rounds": R}, "metrics": {"mi": False, "latency": False}}
SWITCH = {"capacity": {"process": "switch", "H_change": 360, "switch_phase": 97}}
V2 = "regretor_v2"


def v2(**kw):
    return {"regretor_v2": kw} if kw else {}


F1_CONDS = [("σ=0", {"directory": {"mismatch_sigma": 0.0}}), ("σ=0.67", {"directory": {"mismatch_sigma": 0.67}}),
            ("cap = consensus", {"network": {"capacity_source": "consensus"}})]
F1_SCH = ["vanilla", "oracle", "regretor", V2]
F2_ARMS = [("real_only_iw", v2(feedback="real_only_iw")), ("probe_uniform", v2(feedback="probe_uniform")),
           ("real_plus_padding (v2)", {})]
F3_ARMS = [("v2 (projection on)", {}), ("projection off", v2(learner_projection=False))]
BYZ = {"adversary": {"kind": "passive", "frac": 0.1, "beta_ch": 0.2}}
NOBYZ = {"adversary": {"kind": "passive", "frac": 0.1, "beta_ch": 0.0}}
F4_ARMS = [("v2 (cutoff+mix)", {}), ("no mix-back (α=0)", v2(fs_alpha=0.0)),
           ("no cutoff", v2(min_share_cutoff=0.0, padding_cutoff=False)),
           ("neither", v2(min_share_cutoff=0.0, padding_cutoff=False, fs_alpha=0.0))]
CONS = {"network": {"capacity_source": "consensus"}}
STEPC = {"capacity": {"process": "step", "step_round": STEP, "step_frac": 0.25, "step_mult": 0.2}}
F5_ARMS = [("v2, hourly ref", V2, v2(ref_period=360)), ("v2, 5-min ref", V2, {}), ("oracle", "oracle", {}),
           ("vanilla", "vanilla", {})]
BUF = {"adversary": {"kind": "internal_buffer", "frac": 0.05}}
F6_ARMS = [("vanilla", "vanilla", {}), ("v2, a=0", V2, v2(audit_rate=0.0)), ("v2, a=0.2", V2, v2(audit_rate=0.2))]


def cfgs():
    out = []
    add = lambda k, sc, *ov: [out.append((k, build(SCALE, BASE, *ov, seed=s, scheme=sc))) for s in SEEDS]
    for ci, (_, ov) in enumerate(F1_CONDS):
        for sc in F1_SCH:
            add(("F1", ci, sc), sc, ov)
    for n, ov in F2_ARMS:
        add(("F2", n), V2, SWITCH, ov)
    add(("F2", "vanilla"), "vanilla", SWITCH)
    for n, ov in F3_ARMS:
        add(("F3", n), V2, SWITCH, ov)
    for sq in (True, False):
        for att in (True, False):
            add(("F3c", sq, att), V2, BYZ if att else NOBYZ, v2(client_squeeze=sq))
    for n, ov in F4_ARMS:
        add(("F4", n), V2, CONS, ov)
    for sc in ("vanilla", "oracle"):
        add(("F4", sc), sc, CONS)
    for n, sc, ov in F5_ARMS:
        add(("F5", n), sc, STEPC, ov)
    for n, sc, ov in F6_ARMS:
        add(("F6", n), sc, BUF, ov)
    return out


def tail(x, frac=0.5):
    x = np.asarray(x, float)
    return float(np.nanmean(x[int(len(x) * (1 - frac)):]))


def ms(v):
    m, h = agg(v)
    return float(m), float(h)


def save(fig, name, df):
    os.makedirs(OUT_F, exist_ok=True)
    os.makedirs(OUT_D, exist_ok=True)
    fig.savefig(os.path.join(OUT_F, f"{name}.png"), bbox_inches="tight")
    fig.savefig(os.path.join(OUT_F, f"{name}.pdf"), bbox_inches="tight")
    df.to_csv(os.path.join(OUT_D, f"{name}.csv"), index=False)
    import matplotlib.pyplot as plt
    plt.close(fig)


def ex(o):
    return 100 * tail(o["excess"])


def bars(ax, names, vals, cols):
    ax.bar(range(len(names)), [v[0] for v in vals], yerr=[v[1] for v in vals], color=cols, capsize=2)
    ax.set_xticks(range(len(names)), names, rotation=25, ha="right", fontsize=7)
    ax.grid(axis="x", visible=False)


def f1(res, S):
    plt = style()
    fig, ax = plt.subplots(figsize=(3.5, 2.8))
    col = {"vanilla": C_VAN, "oracle": REF, "regretor": C_ORIG, V2: C_V2}
    lab = {"vanilla": "vanilla", "oracle": "oracle", "regretor": "original", V2: "v2"}
    rows, w = [], 0.2
    for j, sc in enumerate(F1_SCH):
        vals = [ms([max(ex(o), 1e-3) for o in res[("F1", ci, sc)]]) for ci in range(3)]
        ax.bar(np.arange(3) + (j - 1.5) * w, [v[0] for v in vals], w, yerr=[v[1] for v in vals], color=col[sc],
               capsize=1.5, label=lab[sc], hatch="//" if sc == "oracle" else None, edgecolor="white" if sc == "oracle" else None)
        rows += [dict(condition=F1_CONDS[ci][0], scheme=sc, excess_pct=v[0], ci95=v[1]) for ci, v in enumerate(vals)]
    ax.set_yscale("log")
    ax.set_xticks(range(3), [c[0] for c in F1_CONDS], fontsize=7.5)
    ax.set_ylabel("excess F/F*−1 (%)")
    ax.legend(fontsize=6.5, ncol=2)
    ax.grid(axis="x", visible=False)
    save(fig, "F1", pd.DataFrame(rows))
    S["F1"] = rows


def f2(res, S):
    plt = style()
    fig, (a, b) = plt.subplots(1, 2, figsize=(7, 2.8))
    cols = {"real_only_iw": C_ABL, "probe_uniform": C_ABL2, "real_plus_padding (v2)": C_V2, "vanilla": C_VAN}
    rows = []
    for n in [x[0] for x in F2_ARMS] + ["vanilla"]:
        outs = res[("F2", n)]
        m, h = agg(np.array([smooth(o["excess"], 30) for o in outs]))
        t = (np.arange(len(m)) + 0.5) * 30 * 10 / 60
        a.plot(t, 100 * m, color=cols[n], ls="--" if n == "vanilla" else "-", label=n)
        e = ms([ex(o) for o in outs])
        d = np.mean([(tail(o["pad"]) + tail(o["probe"])) / 0.01 / o["scheme_stats"].get("n_choosers", np.nan)
                     if "n_choosers" in o["scheme_stats"] else np.nan for o in outs])
        rows.append(dict(arm=n, excess_pct=e[0], ci95=e[1], dummies_per_chooser_round=d))
        if n != "vanilla":
            b.errorbar(max(d, 1e-3), e[0], yerr=e[1], color=cols[n], marker="o", capsize=2)
            b.annotate(n if d > 0 else n + " (0 dummies)", (max(d, 1e-3), e[0]), fontsize=6.5, xytext=(4, 4),
                       textcoords="offset points")
    b.axhline([r for r in rows if r["arm"] == "vanilla"][0]["excess_pct"], color=C_VAN, ls="--", lw=1)
    a.set_yscale("log"); a.set_xlabel("time (min)"); a.set_ylabel("excess (%), 5-min mean"); a.legend(fontsize=6.5)
    a.set_title("(a) hourly capacity switches", fontsize=8.5)
    b.set_xscale("log"); b.set_yscale("log"); b.set_xlabel("dummies per chooser per round"); b.set_ylabel("steady excess (%)")
    b.set_title("(b) cost vs benefit", fontsize=8.5)
    save(fig, "F2", pd.DataFrame(rows))
    S["F2"] = rows


def _band_series(o, key):
    d = {}
    for r in o["scheme_stats"].get("_win", o["window"]):
        if key in r:
            d[r["t"]] = max(d.get(r["t"], 0), r[key])
    t = np.array(sorted(d))
    return t, np.array([d[x] for x in t])


def f3(res, S):
    plt = style()
    fig, (a, b, c) = plt.subplots(1, 3, figsize=(7, 2.6))
    cols = {"v2 (projection on)": C_V2, "projection off": C_ABL}
    rows = []
    for n, _ in F3_ARMS:
        outs = res[("F3", n)]
        m, h = agg(np.array([smooth(o["excess"], 30) for o in outs]))
        t = (np.arange(len(m)) + 0.5) * 30 * 10 / 60
        a.plot(t, 100 * m, color=cols[n], label=n)
        for key, lsty in (("max_abslog_band_pi", "-"), ("max_abslog_band_sigma", ":")):
            ser = [_band_series(o, key) for o in outs]
            L = min(len(s[1]) for s in ser)
            b.plot(ser[0][0][:L] * 10 / 60, np.mean([s[1][:L] for s in ser], 0), color=cols[n], ls=lsty,
                   label=f"{n}: {'posted π' if lsty == '-' else 'client σ'}")
        e = ms([ex(o) for o in outs])
        rows.append(dict(panel="a", arm=n, excess_pct=e[0], ci95=e[1],
                         peak_excess_pct=float(np.mean([100 * np.nanmax(smooth(o["excess"], 30)) for o in outs]))))
    b.axhline(0.5, color=REF, ls=":", lw=1)
    a.set_yscale("log"); a.set_xlabel("time (min)"); a.set_ylabel("excess (%)"); a.legend(fontsize=6)
    a.set_title("(a) excess", fontsize=8.5)
    b.set_yscale("log"); b.set_xlabel("time (min)"); b.set_ylabel("max |log list/π̄|"); b.legend(fontsize=5)
    b.set_title("(b) band violation (θ dotted)", fontsize=8.5)
    names, vals_x, vals_s, cc = [], [], [], []
    for sq in (True, False):
        att = {o["cfg"]["seed"]: o for o in res[("F3c", sq, True)]}
        no = {o["cfg"]["seed"]: o for o in res[("F3c", sq, False)]}
        xx = ms([ex(att[s]) - ex(no[s]) for s in SEEDS])
        sh = ms([100 * tail((att[s]["att_mid"] + att[s]["att_exit"]) / 2) for s in SEEDS])
        n = "squeeze on (v2)" if sq else "squeeze off"
        names.append(n); vals_x.append(xx); vals_s.append(sh); cc.append(C_V2 if sq else C_ABL)
        rows.append(dict(panel="c", arm=n, extra_excess_pp=xx[0], extra_ci95=xx[1], colluder_share_pct=sh[0], share_ci95=sh[1]))
    capsh = 100 * float(np.mean([o["c0"][o["A"]].sum() / o["c0"].sum() for o in res[("F3c", True, True)]]))
    xs = np.arange(2)
    c.bar(xs - 0.2, [v[0] for v in vals_s], 0.4, yerr=[v[1] for v in vals_s], color=cc, capsize=2, label="colluder share (%)")
    c.bar(xs + 0.2, [v[0] for v in vals_x], 0.4, yerr=[v[1] for v in vals_x], color=cc, alpha=0.45, capsize=2,
          label="extra excess (pp)")
    c.axhline(capsh, color=REF, ls=":", lw=1)
    c.set_xticks(xs, names, fontsize=7); c.legend(fontsize=6); c.grid(axis="x", visible=False)
    c.set_title("(c) 20 % Byzantine choosers", fontsize=8.5)
    save(fig, "F3", pd.DataFrame(rows))
    S["F3"] = rows + [dict(colluder_capacity_share_pct=capsh)]


def f4(res, S):
    plt = style()
    fig, (a, b) = plt.subplots(1, 2, figsize=(7, 2.8))
    names = [x[0] for x in F4_ARMS] + ["vanilla", "oracle"]
    cols = [C_V2, C_ABL2, C_ABL, "#7a1f1f", C_VAN, REF]
    v2out = {o["cfg"]["seed"]: o for o in res[("F4", "v2 (cutoff+mix)")]}
    rows, ve, vf = [], [], []
    for n in names:
        outs = res[("F4", n)]
        e = ms([max(ex(o), 1e-3) for o in outs])
        tiny = lambda o: v2out[o["cfg"]["seed"]]["scheme_stats"]["ref_mid"] < 2.5e-5
        f = ms([float(np.mean(o["rho_snap"][tiny(o)])) for o in outs])
        ntiny = float(np.mean([tiny(o).sum() for o in outs]))
        ve.append(e); vf.append(f)
        rows.append(dict(arm=n, excess_pct=e[0], ci95=e[1], tiny_fullness=f[0], tiny_ci95=f[1], n_tiny=ntiny))
    bars(a, names, ve, cols); a.set_yscale("log"); a.set_ylabel("excess (%)"); a.set_title("(a) capacity = consensus", fontsize=8.5)
    bars(b, names, vf, cols); b.set_yscale("log"); b.set_ylabel("mean fullness ρ")
    b.set_title("(b) relays with π̄ < π_min", fontsize=8.5)
    b.axhline(1, color=REF, ls=":", lw=1)
    save(fig, "F4", pd.DataFrame(rows))
    S["F4"] = rows


def f5(res, S):
    plt = style()
    fig, ax = plt.subplots(figsize=(3.5, 2.8))
    cols = {"v2, hourly ref": C_ABL, "v2, 5-min ref": C_V2, "oracle": REF, "vanilla": C_VAN}
    rows = []
    for n, _, _ in F5_ARMS:
        outs = res[("F5", n)]
        m, _ = agg(np.array([smooth(o["excess"], 6) for o in outs]))
        t = ((np.arange(len(m)) + 0.5) * 6 - STEP) * 10 / 60
        ax.plot(t, np.maximum(100 * m, 1e-2), color=cols[n], ls="--" if n in ("oracle", "vanilla") else "-", label=n, lw=1.2)
        seg = lambda a, b: ms([100 * tail(o["excess"][STEP + a:STEP + b], 1.0) for o in outs])
        r = dict(arm=n, pre=seg(-120, 0), min0_20=seg(6, 120), min30_60=seg(180, 360), last_hour=seg(R - STEP - 360, R - STEP))
        rows.append({k: (v if isinstance(v, str) else v[0]) for k, v in r.items()} | {k + "_ci95": v[1] for k, v in r.items() if not isinstance(v, str)})
    ax.axvline(0, color=REF, ls=":", lw=0.8)
    ax.axvline((360 - STEP) * 10 / 60, color=C_ABL, ls=":", lw=0.8)
    ax.set_yscale("log"); ax.set_xlabel("minutes since step"); ax.set_ylabel("excess (%), 1-min mean"); ax.legend(fontsize=6.5)
    save(fig, "F5", pd.DataFrame(rows))
    S["F5"] = rows


def f6(res, S):
    plt = style()
    fig, (a, b) = plt.subplots(1, 2, figsize=(7, 2.6))
    names = [x[0] for x in F6_ARMS]
    cols = [C_VAN, C_ABL, C_V2]
    rows, vs, ve = [], [], []
    for n in names:
        outs = res[("F6", n)]
        sh = ms([100 * tail((o["att_mid"] + o["att_exit"]) / 2) for o in outs])
        e = ms([ex(o) for o in outs])
        vs.append(sh); ve.append(e)
        rows.append(dict(arm=n, attacker_share_pct=sh[0], share_ci95=sh[1], excess_pct=e[0], excess_ci95=e[1]))
    capsh = 100 * float(np.mean([o["c0"][o["A"]].sum() / o["c0"].sum() for o in res[("F6", "vanilla")]]))
    bars(a, names, vs, cols); a.axhline(capsh, color=REF, ls=":", lw=1); a.set_ylabel("attacker share of mid+exit (%)")
    a.set_title("(a) selections (dotted: capacity share)", fontsize=8.5)
    bars(b, names, ve, cols); b.set_yscale("log"); b.set_ylabel("excess (%)"); b.set_title("(b) excess", fontsize=8.5)
    save(fig, "F6", pd.DataFrame(rows))
    S["F6"] = rows + [dict(attacker_capacity_share_pct=capsh)]


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--jobs", type=int, default=11)
    a = ap.parse_args()
    common.CACHE = os.path.join(common.RESULTS, "cache_essential")
    t0 = time.time()
    todo = cfgs()
    # longest runs first so the pool does not idle at the end
    order = sorted(range(len(todo)), key=lambda i: todo[i][1]["scheme"] != "regretor")
    outs = common.run_all([todo[i][1] for i in order], a.jobs, verbose=False)
    res = {}
    for i, o in zip(order, outs):
        res.setdefault(todo[i][0], []).append(o)
    wall = {}
    for k, v in res.items():
        wall[k[0][:2]] = wall.get(k[0][:2], 0) + sum(o["wall_s"] for o in v)
    t_sim = time.time() - t0
    S = {"n_runs": len(todo), "sim_wall_s": t_sim, "core_s_per_fig": wall}
    for f in (f1, f2, f3, f4, f5, f6):
        f(res, S)
    S["total_wall_s"] = time.time() - t0
    with open(os.path.join(OUT_D, "summary.json"), "w") as fh:
        json.dump(S, fh, indent=1, default=float)
    print(json.dumps(S, indent=1, default=float))


if __name__ == "__main__":
    main()
