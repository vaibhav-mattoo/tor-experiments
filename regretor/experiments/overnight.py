"""Overnight queue: committee-only probing (N1), loss variants (N2), choice and full suite (N3), user-circuit feedback
(N4), scaling (N5), 24-h runs (N6), sensitivity (N7). Fresh cache results/cache_overnight; outputs
results/data/overnight/, results/figures/overnight/. Every choice is made on tuning seeds 1000-1002 by a rule fixed
in advance (printed when applied):

  rank by score = mean(static excess σ=0.67 hours 3-4, excess 30-60 min after the drop), among configs whose capture
  (max of persistent / extreme, accomplices' share hours 1-4) is at most (c)'s + 0.5 pp; ties -> lower probe share.

python -m regretor.experiments.overnight --item N1 --jobs 11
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

common.CACHE = os.path.join(common.RESULTS, "cache_overnight")
OUT = os.path.join(common.DATA_DIR, "overnight")
FIGD = os.path.join(common.FIG_DIR, "overnight")
TUNE, SEEDS = X.TUNE, X.SEEDS
SC = F.SC
R1H, R2H, R4H, R6H, R12H = F.R1H, F.R2H, F.R4H, F.R6H, F.R12H
STEP = F.STEP
ms = F.ms
A1 = {"probe_timing": "lifetime"}
ADV_CAP = F.ADV_CAP
STATE = os.path.join(OUT, "choices.json")
CACHE_FIX = os.path.join(common.RESULTS, "cache_fix")


def save(name, df):
    os.makedirs(OUT, exist_ok=True)
    df.to_csv(os.path.join(OUT, name + ".csv"), index=False)


def state():
    return json.load(open(STATE)) if os.path.exists(STATE) else {}


def set_state(**kw):
    s = state()
    s.update(kw)
    os.makedirs(OUT, exist_ok=True)
    json.dump(s, open(STATE, "w"), indent=1, default=str)


def lever():
    """The C8 lever (EWMA control-variate baseline) if it helped on tuning seeds; used by every variant that still
    uses the per-chooser control variate."""
    return state().get("c8_lever") or {}


# ---------------------------------------------------------------------------------------------- variants
def cp(B=250, K=100, thp=0.25, agg="median", rp=30, **extra):
    """(c) with committee-only probing."""
    ov = dict(A1, committee_probe=True, cp_budget=B, committee_size=K, ref_theta_guard=thp, ref_theta_middle=thp,
              aggregate_rule=agg, ref_period=rp)
    if B != "all":
        ov.update(lever())          # the C8 lever, if it helped, applies to every control-variate variant
    ov.update(extra)
    return ("ours_c1", ov)


def ref_arm(v):
    return (v, dict(A1, **lever()))


def name_of(sc, ov):
    if ov.get("committee_probe"):
        s = f"c-cp B={ov['cp_budget']} K={ov['committee_size']} θp={ov['ref_theta_guard']} {ov['aggregate_rule']} ref={ov['ref_period'] * 10 // 60:g}min"
    else:
        s = {"ours_a": "(a)", "ours_b": "(b)", "ours_c1": "(c)"}[sc]
    if ov.get("loss", "delay") != "delay":
        s += f" loss={ov['loss']} η={ov.get('eta')}"
    if ov.get("util_d0_mult", 1.0) != 1.0:
        s += f" d0×{ov['util_d0_mult']}"
    if ov.get("feedback") == "users":
        s += " users' circuits"
    return s


def COND(kind):
    adv = lambda a: {"adversary": a}
    return {"static": (R4H, [F.S067]),
            "static σ=0": (R4H, [{"directory": {"mismatch_sigma": 0.0}}]),
            "drop": (R2H, [F.S067, F.STEPC]),
            "persistent": (R4H, [F.S067, adv(dict(ADV_CAP, byz_strategy="persistent"))]),
            "extreme": (R4H, [F.S067, adv(dict(ADV_CAP, byz_strategy="extreme"))]),
            "favour": (R4H, [F.S067, adv({"kind": "favor_new", "frac": 0.05, "favor_f": 0.2})]),
            "geo": (R4H, [F.S067, adv({"kind": "passive", "frac": 0.05, "geo_spoof_ms": 50.0})])}[kind]


def cfg(sc, ov, kind, sd, extra_ov=None, lat=False):
    r, ex = COND(kind)
    o = dict(ov, **(extra_ov or {}))
    if kind in ("persistent", "extreme"):
        o["capture_log"] = True
    return F.build(SC, E.base(r, latency=lat), *ex, {"ours": o}, seed=sd, scheme=sc)


def metrics(res, key, kinds):
    m = {}
    g = lambda k: res.get(key + (k,), [])
    if "static" in kinds:
        m["static"] = ms([100 * F.h34(o["excess"]) for o in g("static")])
        m["probe_share"] = ms([100 * o["probe_frac"] for o in g("static")])
    if "static σ=0" in kinds:
        m["static σ=0"] = ms([100 * F.h34(o["excess"]) for o in g("static σ=0")])
    if "drop" in kinds:
        m["drop"] = ms([100 * float(np.nanmean(o["excess"][STEP + 180:STEP + 360])) for o in g("drop")])
    for k in ("persistent", "extreme"):
        if k in kinds:
            m[k] = ms([F.share(o, slice(R1H, None)) for o in g(k)])
    for k in ("favour", "geo"):
        if k in kinds:
            m[k] = ms([100 * float(np.nanmean(o["att_mid"][3 * R1H:])) for o in g(k)])
            m[k + " excess"] = ms([100 * F.h34(o["excess"]) for o in g(k)])
    m["_static_seeds"] = [100 * F.h34(o["excess"]) for o in g("static")]
    m["_drop_seeds"] = [100 * float(np.nanmean(o["excess"][STEP + 180:STEP + 360])) for o in g("drop")]
    return m


def score(m):
    return float(np.mean([m["static"][0], m["drop"][0]]))


def capture(m):
    return max(m.get("persistent", (np.nan,))[0], m.get("extreme", (np.nan,))[0])


def table(rows):
    out = []
    for nm, m in rows:
        r = {"config": nm}
        for k, v in m.items():
            if k.startswith("_"):
                continue
            r[k] = f"{v[0]:.2f} ± {v[1]:.2f}" if isinstance(v, tuple) and not np.isnan(v[1]) else (f"{v[0]:.2f}" if isinstance(v, tuple) else v)
        if "static" in m and "drop" in m:
            r["score"] = f"{score(m):.2f}"
        if "persistent" in m:
            r["capture (max)"] = f"{capture(m):.2f}"
        out.append(r)
    return pd.DataFrame(out)


def choose(cands, cap_ref):
    ok = [(nm, m) for nm, m in cands if not (capture(m) > cap_ref + 0.5)]
    if not ok:
        ok = cands
    ok.sort(key=lambda x: (score(x[1]), x[1].get("probe_share", (0,))[0]))
    return ok


# ---------------------------------------------------------------------------------------------- analytic overhead
def analytic_overhead(K, B, PKB=6.0, W=150.0):
    """Real network (2026-10-02 consensus), committee-only probing: committee of K seats per pool drawn by guard
    weight (middle pool) / middle weight (exit pool); a member probes every successor (B='all') or q = min(1,
    max(B·π̄, q_min)) per successor. Crossings counted: chooser, middle and exit (guard probes), chooser and exit
    (middle probes), as for the all-chooser figure (0.44 %)."""
    from ..torweights import position_weights
    d = pd.read_csv(os.path.join(os.path.dirname(common.__file__), "..", "data", "network.csv"))
    w = json.load(open(os.path.join(os.path.dirname(common.__file__), "..", "data", "consensus_bw_weights.json")))
    cw = d.consweight.values.astype(float)
    g, e = d.guard.values, d.exit.values
    bww = {k: w[k] / 1e4 for k in ["Wgg", "Wgd", "Wee", "Wed", "Wmg", "Wme", "Wmd"]}
    bww["Wmm"] = 1.0
    wg, wm, we, _ = position_weights(cw, g, e, bww)
    pm, pe = wm / wm.sum(), we[e] / we[e].sum()
    def members(wts):
        wts = wts / wts.sum()
        return float(np.sum(1 - (1 - wts) ** K))
    Km, Ke = members(wg[g]), members(wm)
    def nprobe(ref):
        return float(len(ref)) if B == "all" else float(np.minimum(1, np.maximum(float(B) * ref, 0.002)).sum())
    nm_, ne_ = nprobe(pm), nprobe(pe)
    cross = Km * nm_ * 3 + Ke * ne_ * 2
    carried = 0.5 * d.observed_bandwidth.values.astype(float).sum()
    tot = cross * PKB * 1e3 / W
    # received per probed relay: as a middle (Km members, each probe hits u once) and as an exit (middle probes' exits
    # follow the exit reference, plus exit-pool probes)
    recv_mid = Km * (np.ones(len(pm)) if B == "all" else np.minimum(1, np.maximum(float(B) * pm, 0.002)))
    recv_exit = np.zeros(len(d))
    recv_exit[e] = Km * nm_ * pe + Ke * (np.ones(len(pe)) if B == "all" else np.minimum(1, np.maximum(float(B) * pe, 0.002)))
    recv = (recv_mid + recv_exit) * PKB / W
    return dict(members_mid=round(Km, 1), members_exit=round(Ke, 1), probes_per_member_mid=round(nm_), probes_per_member_exit=round(ne_),
                KBps_sent_per_member_mid=round(nm_ * PKB / W, 1), KBps_sent_per_member_exit=round(ne_ * PKB / W, 1),
                KBps_received_per_relay_mean=round(float(recv.mean()), 2), KBps_received_per_relay_max=round(float(recv.max()), 1),
                network_share_pct=round(100 * tot / carried, 4), vs_all_chooser_pct=0.437, total_MBps=round(tot / 1e6, 1))


# ---------------------------------------------------------------------------------------------- N1
N1K = ["static", "drop", "persistent", "extreme", "favour", "geo"]


def n1_stage1():
    arms = [(name_of(*cp(B, K)), cp(B, K)) for B in (250, 1000, "all") for K in (100, 200, 400)]
    arms += [(name_of(*ref_arm(v)), ref_arm(v)) for v in ("ours_a", "ours_b", "ours_c1")]
    return arms


def n1_run(jobs):
    arms1 = n1_stage1()
    res = F.run([(("N1", nm, k), cfg(sc, ov, k, sd)) for nm, (sc, ov) in arms1 for k in N1K for sd in TUNE], jobs)
    M = {nm: metrics(res, ("N1", nm), N1K) for nm, _ in arms1}
    cap_c = capture(M["(c)"])
    cand = [(nm, M[nm]) for nm, (sc, ov) in arms1 if ov.get("committee_probe")]
    best2 = [nm for nm, _ in choose(cand, cap_c)[:2]]
    print(f"N1 stage 1: (c) capture {cap_c:.2f}; best two committee-probing configs: {best2}")
    spec = dict(arms1)
    arms2 = []
    for nm in best2:
        sc, ov = spec[nm]
        for agg in ("median", "trimmed_mean"):
            for thp in (0.25, 0.5):
                for rp in (15, 30):
                    o = dict(ov, aggregate_rule=agg, ref_theta_guard=thp, ref_theta_middle=thp, ref_period=rp)
                    arms2.append((name_of(sc, o), (sc, o)))
    arms2 = list(dict(arms2).items())
    res2 = F.run([(("N1", nm, k), cfg(sc, ov, k, sd)) for nm, (sc, ov) in arms2 for k in N1K for sd in TUNE], jobs)
    for nm, _ in arms2:
        M[nm] = metrics(res2, ("N1", nm), N1K)
    spec.update(dict(arms2))
    allcp = [(nm, M[nm]) for nm in spec if spec[nm][1].get("committee_probe")]
    ranked = choose(allcp, cap_c)
    best = ranked[0][0]
    # B_c = ALL vs the best weighted-probing config (Welch t-test on per-seed scores)
    from scipy.stats import ttest_ind
    alls = [x for x in ranked if spec[x[0]][1]["cp_budget"] == "all"]
    wts = [x for x in ranked if spec[x[0]][1]["cp_budget"] != "all"]
    note = ""
    if alls and wts:
        a, w = alls[0], wts[0]
        sa = (np.array(a[1]["_static_seeds"]) + np.array(a[1]["_drop_seeds"])) / 2
        sw = (np.array(w[1]["_static_seeds"]) + np.array(w[1]["_drop_seeds"])) / 2
        p = ttest_ind(sa, sw, equal_var=False).pvalue
        within = (p > 0.05) or (score(a[1]) <= score(w[1]))
        note = (f"best ALL config {a[0]} score {score(a[1]):.2f} vs best weighted {w[0]} score {score(w[1]):.2f}; Welch p = {p:.3f}; "
                + ("ALL is within noise of (or better than) the best weighted config -> prefer ALL" if within else "ALL is worse beyond noise"))
        if within:
            best = a[0]
    print("N1:", note, "-> chosen:", best)
    rows = [(nm, M[nm]) for nm in spec]
    df = table(rows)
    for nm in spec:
        sc, ov = spec[nm]
        if ov.get("committee_probe"):
            ao = analytic_overhead(ov["committee_size"], ov["cp_budget"])
            for k, v in ao.items():
                df.loc[df.config == nm, "real " + k] = v
    save("tab_n1", df)
    set_state(n1_best=best, n1_spec=spec[best], n1_note=note, cap_c=cap_c, n1_ref={k: M[k] for k in ("(a)", "(b)", "(c)")})
    pd.set_option("display.width", 300)
    print(df.to_string(index=False))
    return spec[best]


# ---------------------------------------------------------------------------------------------- N2
N2K = ["static σ=0", "static", "drop", "favour", "geo"]


def n2_run(jobs):
    st = state()
    sc, base = st["n1_spec"]
    arms = [(name_of(sc, base), (sc, base))]
    for eta in (1.0, 3.0, 10.0):
        o = dict(base, loss="util", eta=eta)
        arms.append((name_of(sc, o), (sc, o)))
    for eta in (0.5, 1.0):
        o = dict(base, loss="logutil", eta=eta)
        arms.append((name_of(sc, o), (sc, o)))
    groups = [(("N2", nm, k), cfg(s_, o, k, sd)) for nm, (s_, o) in arms for k in N2K for sd in TUNE]
    for nm, (s_, o) in arms[1:]:
        for mult in (0.5, 1.5):
            groups += [(("N2", nm, f"d0×{mult}"), cfg(s_, dict(o, util_d0_mult=mult), "static", sd)) for sd in TUNE]
    res = F.run(groups, jobs)
    M = {}
    for nm, _ in arms:
        m = metrics(res, ("N2", nm), N2K)
        for mult in (0.5, 1.5):
            os_ = res.get(("N2", nm, f"d0×{mult}"), [])
            if os_:
                m[f"static d0×{mult}"] = ms([100 * F.h34(o["excess"]) for o in os_])
        M[nm] = m
    ranked = sorted(arms, key=lambda a: score(M[a[0]]))
    best_nm, best = ranked[0]
    print("N2 ranking by score:", [(nm, round(score(M[nm]), 2)) for nm, _ in ranked])
    # the best loss variant on (a) (per-guard lists, Hedge with that loss)
    loss = best[1].get("loss", "delay")
    rows = [(nm, M[nm]) for nm, _ in arms]
    if loss != "delay":
        a_arms = [("(a)", ("ours_a", dict(A1, **lever()))),
                  (f"(a) loss={loss} η={best[1]['eta']}", ("ours_a", dict(A1, **lever(), loss=loss, eta=best[1]["eta"])))]
        if loss == "logutil":
            a_arms = a_arms[:1]   # logutil needs every successor's ρ̂ per chooser: not defined for per-guard sampled probing
        res_a = F.run([(("N2a", nm, k), cfg(s_, o, k, sd)) for nm, (s_, o) in a_arms for k in N2K for sd in TUNE], jobs)
        for nm, _ in a_arms:
            rows.append((nm, metrics(res_a, ("N2a", nm), N2K)))
    df = table(rows)
    save("tab_n2", df)
    set_state(n2_best=best_nm, n2_spec=best)
    pd.set_option("display.width", 300)
    print(df.to_string(index=False))


# ---------------------------------------------------------------------------------------------- N3
def n3_choose():
    st = state()
    cap_c = st["cap_c"]
    cands = []
    # N1/N2 winners need capture numbers on tuning seeds; the N2 winner reuses N1's capture if only the loss changed
    res = F.run([(("N3t", nm, k), cfg(sc, ov, k, sd)) for nm, (sc, ov) in
                 [("n2", tuple(st["n2_spec"]))] for k in N1K for sd in TUNE], 11)
    m2 = metrics(res, ("N3t", "n2"), N1K)
    cands.append((name_of(*st["n2_spec"]), m2, st["n2_spec"]))
    for k in ("(a)", "(b)", "(c)"):
        m = {kk: tuple(v) if isinstance(v, list) and kk[0] != "_" else v for kk, v in st["n1_ref"][k].items()}
        cands.append((k, m, list(ref_arm({"(a)": "ours_a", "(b)": "ours_b", "(c)": "ours_c1"}[k]))))
    ok = [c for c in cands if not (capture(c[1]) > cap_c + 0.5)]
    ok.sort(key=lambda c: (score(c[1]), c[1].get("probe_share", (0,))[0]))
    nm, m, spec = ok[0]
    why = (f"lowest score (mean of static σ=0.67 and 30-60 min after drop) = {score(m):.2f} among versions with capture <= "
           f"(c)'s {cap_c:.2f} + 0.5 pp; candidates: " + "; ".join(f"{c[0]}: score {score(c[1]):.2f}, capture {capture(c[1]):.2f}, "
                                                                   f"favour {c[1].get('favour', (np.nan,))[0]:.2f}, geo {c[1].get('geo', (np.nan,))[0]:.2f}, "
                                                                   f"probe share {c[1].get('probe_share', (np.nan,))[0]:.2f}" for c in cands))
    print("N3 choice:", nm, "--", why)
    set_state(n3_name=nm, n3_spec=spec, n3_why=why)
    return spec


def suite_cfgs(tag, sc, ov):
    out = []
    for lab, sg in F.SIGMAS:
        for sd in SEEDS:
            o = dict(ov, list_log=True) if lab == "0.67" else dict(ov)
            out.append(((tag, "eff", lab), F.build(SC, E.base(R4H), {"directory": {"mismatch_sigma": sg}}, {"ours": o}, seed=sd, scheme=sc)))
    for cond, c_ in (("drop", {**F.STEPC, **F.S067}), ("switch", {**F.SWITCH, **F.S067})):
        out += [((tag, cond), F.build(SC, E.base(latency=False), c_, {"ours": ov}, seed=sd, scheme=sc)) for sd in SEEDS]
    for beta in (0.0, 0.2):
        out += [((tag, "long", beta), F.build(SC, E.base(R12H, latency=False), F.SWITCH, F.S067, {"adversary": dict(ADV_CAP, beta_ch=beta)},
                                              {"ours": dict(ov, drift_log=True)}, seed=sd, scheme=sc)) for sd in SEEDS]
    for st_, sov in [("honest", {"beta_ch": 0.0})] + list(F.STRAT.items()):
        out += [((tag, "cap", st_), F.build(SC, E.base(R6H, latency=False), F.S067, {"adversary": dict(ADV_CAP, **sov)},
                                            {"ours": dict(ov, capture_log=True, drift_log=True)}, seed=sd, scheme=sc)) for sd in SEEDS]
    for n in E.CLUSTER:
        out += [((tag, "mf", n), F.build(SC, E.base(R4H, latency=False), F.S067, {"adversary": {"kind": "mirageflow", "frac": 0.05, "cluster_n": n}},
                                         {"ours": ov}, seed=sd, scheme=sc)) for sd in SEEDS]
    games = X.GAMEC + [("favour-new f=0.2", {"kind": "favor_new", "frac": 0.05, "favor_f": 0.2}),
                       ("favour-new f=0.5", {"kind": "favor_new", "frac": 0.05, "favor_f": 0.5}),
                       ("geo spoof +50 ms", {"kind": "passive", "frac": 0.05, "geo_spoof_ms": 50.0}),
                       ("geo spoof +100 ms", {"kind": "passive", "frac": 0.05, "geo_spoof_ms": 100.0}),
                       ("none (fair share)", {"kind": "passive", "frac": 0.05})]
    for nm, adv in games:
        out += [((tag, "game", nm), F.build(SC, E.base(R4H, latency=False), F.S067, {"adversary": adv}, {"ours": dict(ov, att_lat_log=True)},
                                            seed=sd, scheme=sc)) for sd in SEEDS]
    return out, games


def n3_run(jobs):
    from scipy.stats import ttest_rel
    from . import fix_report as R
    st = state()
    sc, ov = st["n3_spec"]
    groups, games = suite_cfgs("N3", sc, ov)
    res = F.run(groups, jobs)
    # own guards (C6 procedure: guard weights from the middle reference averaged over a 4-h warm-up run, same seed)
    conds = ["σ=0", "σ=0.25", "σ=0.5", "σ=0.67", "switch", "drop"]
    own = F.run(X.own_guard_runs("N3own", [(sc, "own guards", ov)], SEEDS, jobs, conds), jobs)
    # baselines with own guards (Stage 0, cache_fix) and the consensus-guard numbers of the final campaign
    common.CACHE = CACHE_FIX
    s0 = F.run(X.s0_cfgs(), jobs)
    common.CACHE = os.path.join(common.RESULTS, "cache_overnight")
    old = pd.read_csv(os.path.join(common.DATA_DIR, "final", "tab_efficiency.csv"))
    nm = st["n3_name"]
    md = [f"# N3: full suite for the chosen version — {nm}\n", f"Spec: `{sc}` + `{ov}`\n", f"Why: {st['n3_why']}\n"]
    # main efficiency comparison (own guards)
    rows = []
    r = {"scheme": nm + ", own guards"}
    for c in conds:
        os_ = own.get(("N3own", sc, "own guards", c), [])
        s_ = X.summarize(os_, c)
        r[c] = R.cell(s_["excess"]) if s_ else "–"
        if c == "drop" and s_:
            r["recovery (min) [seeds]"] = f"{R.cell(s_['recovery'])} [{s_['recovered']}]"
    rows.append(r)
    for k, lab in (("flashflow", "FlashFlow, own guards"), ("peerflow", "PeerFlow, own guards"), ("sbws", "Tor (sbws), own guards")):
        r = {"scheme": lab}
        for c, (s_, _) in zip(conds[:4], F.SIGMAS):
            r[c] = R.cell(ms([100 * F.h34(o["excess"]) for o in s0.get(("S0", "eff", s_, k), [])]))
        r["switch"] = R.cell(ms([100 * float(np.nanmean(o["excess"][R1H // 2:])) for o in s0.get(("S0", "switch", k), [])]))
        r["drop"] = R.cell(ms([100 * float(np.nanmean(o["excess"][STEP + 180:STEP + 360])) for o in s0.get(("S0", "drop", k), [])]))
        rows.append(r)
    eff_main = pd.DataFrame(rows).fillna("")
    save("tab_n3_efficiency_own_guards", eff_main)
    md += ["## Efficiency, every scheme with guards from its own weights (excess %, hours 3–4; switching from 30 min; drop 30–60 min)\n",
           R.md_table(eff_main)]
    rows = []
    for lab, sg in F.SIGMAS:
        os_ = res.get(("N3", "eff", lab), [])
        r = {"sigma": lab, nm + ", consensus guards": R.cell(ms([100 * F.h34(o["excess"]) for o in os_]))}
        for k in ("vanilla", "flashflow", "peerflow", "ours_a", "ours_b"):
            o_ = old[(old.key == k) & np.isclose(old.sigma.astype(float), sg)]
            r[F.LAB.get(k, k) + " (final campaign)"] = f"{float(o_.excess_pct.iloc[0]):.2f}" if len(o_) else "–"
        rows.append(r)
    eff_cons = pd.DataFrame(rows)
    save("tab_n3_efficiency_consensus_guards", eff_cons)
    md += ["\n## Efficiency with consensus guards (secondary)\n", R.md_table(eff_cons)]
    # RTT vs FlashFlow (own guards), paired over seeds
    rr = []
    for c, lab in (("σ=0", "0"), ("σ=0.67", "0.67")):
        mine = X.summarize(own.get(("N3own", sc, "own guards", c), []), c)
        ff = X.summarize(s0.get(("S0", "eff", lab, "flashflow"), []), c)
        r = {"sigma": lab}
        for q in ("p50", "p90"):
            a, b = mine[f"_{q}s"], ff[f"_{q}s"]
            sd_ = sorted(set(a) & set(b))
            t = ttest_rel([a[s] for s in sd_], [b[s] for s in sd_])
            r[f"{q} ours (s)"] = R.cell(mine[q]); r[f"{q} FlashFlow (s)"] = R.cell(ff[q])
            r[f"{q} diff"] = f"{1000 * np.mean([a[s] - b[s] for s in sd_]):+.0f} ms, p = {t.pvalue:.3f}{' (significant)' if t.pvalue < 0.05 else ''}"
        r["overloaded ours (%)"] = R.cell(mine["overloaded"]); r["overloaded FlashFlow (%)"] = R.cell(ff["overloaded"])
        rr.append(r)
    rtt = pd.DataFrame(rr)
    save("tab_n3_rtt_vs_flashflow", rtt)
    md += ["\n## Circuit RTT vs FlashFlow (both with own guards; paired t-test over seeds 3000–3009)\n", R.md_table(rtt)]
    # dynamics, long, capture, MF, gaming, guard discovery, overhead, drift
    d = res.get(("N3", "drop"), [])
    s_ = X.summarize(d, "drop")
    dyn = pd.DataFrame([{"30–60 min after drop (%)": R.cell(s_["excess"]), "recovery (min) [seeds]": f"{R.cell(s_['recovery'])} [{s_['recovered']}]",
                         "hourly switching (%)": R.cell(ms([100 * float(np.nanmean(o["excess"][R1H // 2:])) for o in res.get(("N3", "switch"), [])]))}])
    md += ["\n## Drop and switching (consensus guards)\n", R.md_table(dyn)]
    lng = []
    dr = []
    for beta in (0.0, 0.2):
        os_ = res.get(("N3", "long", beta), [])
        r = {"dishonest": beta}
        for h in (0, 3, 6, 9):
            r[f"{h}–{h + 3} h"] = R.cell(ms([100 * np.nanmean(o["excess"][h * R1H:(h + 3) * R1H]) for o in os_]))
        lng.append(r)
        for o in os_:
            x = R.drift_check(o)
            if x:
                dr.append(dict(run=f"12 h β={beta}", seed=o["cfg"]["seed"], **x))
    md += ["\n## 12-hour runs (excess %)\n", R.md_table(pd.DataFrame(lng))]
    hon = {o["cfg"]["seed"]: o for o in res.get(("N3", "cap", "honest"), [])}
    cap = []
    for st_ in ["honest"] + list(F.STRAT):
        os_ = res.get(("N3", "cap", st_), [])
        r = {"strategy": st_ + (" (unprojected)" if st_ == "extreme" else ""), "share h1–6 (%)": R.cell(ms([F.share(o, slice(R1H, None)) for o in os_])),
             "excess (%)": R.cell(ms([100 * float(np.nanmean(o["excess"][R1H:])) for o in os_]))}
        if st_ != "honest":
            dec = [R.decompose_lemma(o, hon[o["cfg"]["seed"]], 0.0) for o in os_ if o["cfg"]["seed"] in hon]
            r["Thm 6.4 violated"] = f"{sum(bool(np.any(x['lhs'] > x['bound'])) for x in dec)}/{len(dec)}"
            if dec and all("bound_lemma" in x for x in dec):
                r["lemma-corrected bound violated"] = f"{sum(bool(np.any(x['lhs'] > x['bound_lemma'])) for x in dec)}/{len(dec)}"
                r["LHS / lemma bound"] = f"{np.mean([np.nanmax(x['lhs'] / x['bound_lemma']) for x in dec]):.2f}"
        for o in os_:
            x = R.drift_check(o)
            if x:
                dr.append(dict(run=f"capture {st_}", seed=o["cfg"]["seed"], **x))
        cap.append(r)
    md += ["\n## Capture by 20 % dishonest choosers (6 h; accomplices' capacity 9.94 %)\n", R.md_table(pd.DataFrame(cap).fillna(""))]
    mf = pd.DataFrame([{"cluster n": n, "attacker share (%)": R.cell(ms([F.share(o, slice(3 * R1H, R4H)) for o in res.get(("N3", "mf", n), [])]))}
                       for n in E.CLUSTER])
    md += ["\n## MirageFlow (attacker capacity 4.97 %)\n", R.md_table(mf)]
    gm = []
    for gn, _ in games:
        os_ = res.get(("N3", "game", gn), [])
        gm.append({"attack": gn, "middle share (%)": R.cell(ms([100 * np.nanmean(o["att_mid"][3 * R1H:]) for o in os_])),
                   "exit share (%)": R.cell(ms([100 * np.nanmean(o["att_exit"][3 * R1H:]) for o in os_])),
                   "excess (%)": R.cell(ms([100 * F.h34(o["excess"]) for o in os_])),
                   "users' queueing at attacker (ms)": R.cell(ms([1000 * R.tail_mean(o["userlat_A"]) for o in os_])) if os_ and "userlat_A" in os_[0] else "–"})
    md += ["\n## Gaming (5 % of capacity adversarial)\n", R.md_table(pd.DataFrame(gm))]
    e67 = res.get(("N3", "eff", "0.67"), [])
    if e67 and "guess" in e67[0]:
        gd = pd.DataFrame([{"linked circuits": n, "guard guessed (%)": R.cell(ms([100 * o["guess"].loc[n, "top1"] for o in e67])),
                            "Tor (%)": f"{100 * np.mean([o['guess'].loc[n, 'vanilla_top1'] for o in e67]):.2f}"} for n in (10, 50, 200, 1000)])
        md += ["\n## Guard discovery (σ = 0.67)\n", R.md_table(gd)]
    ovh = {"probe share of simulated traffic (%)": R.cell(ms([100 * o["probe_frac"] for o in e67]))}
    if ov.get("committee_probe"):
        ovh.update(analytic_overhead(ov["committee_size"], ov["cp_budget"]))
    md += ["\n## Overhead\n", R.md_table(pd.DataFrame([ovh]))]
    if dr:
        d = pd.DataFrame(dr)
        agg = d.groupby("run", sort=False).agg(seeds=("seed", "size"), step_viol_seeds_A=("step_viol_any_A", "sum"),
                                                cum_ratio_max_A=("cum_ratio_max_A", "max"), step_viol_seeds_rand=("step_viol_any_rand", "sum"),
                                                cum_ratio_max_rand=("cum_ratio_max_rand", "max"), maj_fail_frac=("maj_fail_frac", "max"),
                                                hon_seats_min=("hon_seats_min", "min")).reset_index()
        save("tab_n3_drift", agg)
        md += ["\n## Drift-lemma check\n", R.md_table(agg.round(4))]
    with open(os.path.join(OUT, "N3_REPORT.md"), "w") as f:
        f.write("\n".join(md) + "\n")
    print("\n".join(md))


# ---------------------------------------------------------------------------------------------- N4
def n4_run(jobs):
    st = state()
    sc, ov = st["n3_spec"]
    users = dict(ov, feedback="users")
    arms = [(name_of(sc, ov), (sc, ov)), (name_of(sc, users), (sc, users))]
    K4 = ["static", "drop", "favour", "geo"]
    res = F.run([(("N4", nm, k), cfg(s_, o, k, sd)) for nm, (s_, o) in arms for k in K4 for sd in TUNE], jobs)
    df = table([(nm, metrics(res, ("N4", nm), K4)) for nm, _ in arms])
    save("tab_n4_users", df)
    print("EXPLORATORY: Tor currently has no clean primitive for a guard to time its clients' round trips.")
    print(df.to_string(index=False))


# ---------------------------------------------------------------------------------------------- N5
def scale_ov(n):
    if n == 300:
        return "small", {"clients": {"n": int(round(20000 * 300 / 654))}}
    frac = n / 9357.0
    return "scaled", {"network": {"frac": frac}, "clients": {"n": int(round(20000 * n / 654))}}


def n5_cfgs(sizes):
    st = state()
    sc, ov = st["n3_spec"]
    out = []
    for n in sizes:
        scale, sov = scale_ov(n)
        for arm, s_, o, extra in (("ours", sc, ov, {}), ("flashflow", "flashflow", None, X.OWN)):
            for sd in (3000, 3001, 3002):
                ours = {"ours": o} if o is not None else {}
                out.append((("N5", n, arm, "static"), F.build(scale, E.base(R4H, latency=False), sov, F.S067, ours, extra, seed=sd, scheme=s_)))
                out.append((("N5", n, arm, "drop"), F.build(scale, E.base(R2H, latency=False), sov, F.S067, F.STEPC, ours, extra, seed=sd, scheme=s_)))
    return out


def n5_run(jobs, sizes):
    res = F.run(n5_cfgs(sizes), jobs)
    rows = []
    for n in sizes:
        for arm in ("ours", "flashflow"):
            st_ = res.get(("N5", n, arm, "static"), [])
            dr_ = res.get(("N5", n, arm, "drop"), [])
            rows.append({"relays": n, "scheme": state()["n3_name"] if arm == "ours" else "FlashFlow, own guards",
                         "static σ=0.67 (%)": X.ms([100 * F.h34(o["excess"]) for o in st_]),
                         "30–60 min after drop (%)": X.ms([100 * float(np.nanmean(o["excess"][STEP + 180:STEP + 360])) for o in dr_])})
    df = pd.DataFrame(rows)
    save("tab_n5_scaling", df)
    print(df.to_string(index=False))


# ---------------------------------------------------------------------------------------------- N6
R24H = 24 * R1H


def n6_cfgs():
    st = state()
    sc, ov = st["n3_spec"]
    arms = [("chosen", sc, {"ours": ov}, {}), ("(b)", "ours_b", {"ours": dict(A1, **lever())}, {}), ("FlashFlow, own guards", "flashflow", {}, X.OWN)]
    return [(("N6", nm), F.build(SC, E.base(R24H, latency=False), F.SWITCH, F.S067, o, extra, seed=sd, scheme=s_))
            for nm, s_, o, extra in arms for sd in range(3000, 3005)]


def n6_run(jobs):
    res = F.run(n6_cfgs(), jobs)
    rows = []
    for nm in ("chosen", "(b)", "FlashFlow, own guards"):
        os_ = res.get(("N6", nm), [])
        r = {"scheme": state()["n3_name"] if nm == "chosen" else nm}
        for h in range(0, 24, 3):
            m_, h_ = ms([100 * np.nanmean(o["excess"][h * R1H:(h + 3) * R1H]) for o in os_])
            r[f"{h}–{h + 3} h"] = f"{m_:.2f} ± {h_:.2f}"
        rows.append(r)
    df = pd.DataFrame(rows)
    save("tab_n6_24h", df)
    print(df.to_string(index=False))


# ---------------------------------------------------------------------------------------------- N7
def n7_cfgs():
    st = state()
    sc, ov = st["n3_spec"]
    seeds = range(3000, 3005)
    out = []
    thkey = ("ref_theta_guard", "ref_theta_middle") if ov.get("committee_probe") or sc == "ours_c1" else ("theta_middle",)
    for th in (0.25, 0.5, 1.0):
        o = dict(ov, **{k: th for k in thkey})
        for kind in ("static", "drop", "persistent"):
            out += [(("N7", "θ", th, kind), cfg(sc, o, kind, sd)) for sd in seeds]
    for beta in (0.1, 0.2, 0.3):
        for kind in ("persistent", "extreme"):
            r, ex = COND(kind)
            ex = [F.S067, {"adversary": dict(ADV_CAP, byz_strategy=kind, beta_ch=beta)}]
            out += [(("N7", "β", beta, kind), F.build(SC, E.base(R4H, latency=False), *ex, {"ours": dict(ov, capture_log=True)}, seed=sd, scheme=sc))
                    for sd in seeds]
    for frac in (0.025, 0.05, 0.1):
        for nm, adv in (("favour", {"kind": "favor_new", "frac": frac, "favor_f": 0.2}), ("geo", {"kind": "passive", "frac": frac, "geo_spoof_ms": 50.0}),
                        ("none", {"kind": "passive", "frac": frac})):
            out += [(("N7", "attacker capacity", frac, nm), F.build(SC, E.base(R4H, latency=False), F.S067, {"adversary": adv}, {"ours": ov},
                                                                   seed=sd, scheme=sc)) for sd in seeds]
    if ov.get("committee_probe") or True:
        for K in (100, 200, 400):
            o = dict(ov, committee_size=K)
            for kind in ("static", "drop", "persistent"):
                out += [(("N7", "committee", K, kind), cfg(sc, o, kind, sd)) for sd in seeds]
    return out


def n7_run(jobs):
    res = F.run(n7_cfgs(), jobs)
    rows = []
    for k, os_ in sorted(res.items(), key=lambda kv: str(kv[0])):
        _, par, val, kind = k
        if kind in ("static",):
            v = ms([100 * F.h34(o["excess"]) for o in os_]); met = "static excess σ=0.67 (%)"
        elif kind == "drop":
            v = ms([100 * float(np.nanmean(o["excess"][STEP + 180:STEP + 360])) for o in os_]); met = "30–60 min after drop (%)"
        elif kind in ("persistent", "extreme"):
            v = ms([F.share(o, slice(R1H, None)) for o in os_]); met = f"capture {kind}: accomplices' share (%)"
        else:
            v = ms([100 * float(np.nanmean(o["att_mid"][3 * R1H:])) for o in os_]); met = f"{kind}: attacker middle share (%)"
        cap_ = F.cap_of(os_) if os_ else np.nan
        rows.append({"parameter": par, "value": val, "metric": met, "mean ± CI": f"{v[0]:.2f} ± {v[1]:.2f}", "attacker capacity (%)": cap_})
    df = pd.DataFrame(rows)
    save("tab_n7_sensitivity", df)
    print(df.to_string(index=False))


# ---------------------------------------------------------------------------------------------- estimate
def estimate(jobs=11):
    """Rough wall time from the Stage-B/C measurements (≈ 60 s per 4-h run of Ours at 654 relays with 11 workers busy)."""
    per4h = 60.0
    n1 = (12 * 6 + 16 * 6) * 3 * per4h * 0.9
    n2 = (6 * 5 + 10) * 3 * per4h * 0.9 + 15 * per4h
    n3 = (230 * 1.2 + 100) * per4h
    n4 = 2 * 4 * 3 * per4h
    n5 = 24 * per4h * 6
    n6 = 15 * per4h * 6
    n7 = 150 * per4h
    tot = {"N1": n1, "N2": n2, "N3": n3, "N4": n4, "N5": n5, "N6": n6, "N7": n7}
    for k, v in tot.items():
        print(f"  {k}: ≈ {v / jobs / 60:.0f} min")
    print(f"  total ≈ {sum(tot.values()) / jobs / 3600:.1f} h on {jobs} workers")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--item", required=True)
    ap.add_argument("--jobs", type=int, default=11)
    ap.add_argument("--sizes", type=int, nargs="*", default=[300, 1500, 3000])
    a = ap.parse_args()
    os.makedirs(OUT, exist_ok=True)
    if a.item == "estimate":
        estimate(a.jobs)
    elif a.item == "N1":
        n1_run(a.jobs)
    elif a.item == "N2":
        n2_run(a.jobs)
    elif a.item == "N3choose":
        n3_choose()
    elif a.item == "N3":
        n3_run(a.jobs)
    elif a.item == "N4":
        n4_run(a.jobs)
    elif a.item == "N5":
        n5_run(a.jobs, a.sizes)
    elif a.item == "N6":
        n6_run(a.jobs)
    elif a.item == "N7":
        n7_run(a.jobs)


if __name__ == "__main__":
    main()
