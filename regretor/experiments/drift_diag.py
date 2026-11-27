"""Diagnostic for the 12-hour drift of 'ours' under hourly capacity changes (tuning seeds, 300 relays).

Per window it records, for the guards' pool (middles):
  stranded   fraction of total capacity on relays whose reference share < 0.5 x their current capacity share
  credit     mean budget credit of honest guards
  stale      mean |b(u) - Q(u)| / X_max over honest rows (control-variate baseline vs the current cost-to-go)
  q_small    fraction of relays probed at the q_min floor

python -m regretor.experiments.drift_diag --arms default no_budget qmin02 --jobs 11
"""
import argparse
import os
import pickle
from multiprocessing import get_context

import numpy as np

from . import common
from .eval import R12H, S067, SWITCH, base

TUNE = [1000, 1001, 1002]
OUT = "results/data/eval/drift"

ARMS = {
    "default": {},
    "no_budget": {"budget": False},
    "qmin02": {"q_min": 0.02},
    "iw": {"estimator": "iw"},
    "floor24": {"probe_floor": "max_ref", "probe_floor_h": 24, "probe_floor_frac": 1.0},
    "shared_ref": {"theta_guard": 0.0, "ref_theta_guard": 0.25},
    "gamma10": {"budget_gamma": 0.10},
    "gamma20": {"budget_gamma": 0.20},
    "Gamma10": {"budget_Gamma": 10.0},
    "gamma10_G6": {"budget_gamma": 0.10, "budget_Gamma": 6.0},
    "shared_nobudget": {"theta_guard": 0.0, "ref_theta_guard": 0.25, "budget": False},
    "shared_floor": {"theta_guard": 0.0, "ref_theta_guard": 0.25, "probe_floor": "max_ref", "probe_floor_h": 24,
                     "probe_floor_frac": 1.0},
}


def _run(args):
    arm, seed, scale, rounds, beta = args
    from ..sim import Sim
    from ..schemes import paper as P
    path = os.path.join(OUT, f"{arm}_{scale}_{seed}_{rounds}" + (f"_b{beta}" if beta else "") + ".pkl")
    if os.path.exists(path):
        return path
    cfg = common.build(scale, base(rounds, latency=False), SWITCH, S067, {"ours": ARMS[arm]},
                       {"adversary": {"kind": "passive", "frac": 0.1, "beta_ch": beta}} if beta else None, seed=seed, scheme="ours")
    sim = Sim(cfg)
    sch = sim.scheme
    env = sim.env
    diag = []
    orig = sch._window_end

    def hooked(t, m):
        p = sch.mid
        c = env.c[p.su]
        cs = c / c.sum()
        qd = p.qd_sum / max(p.nr, 1)
        Q = np.minimum(sch._true_q(p, qd), sch.X_max)
        hon = ~p.byz
        stale = float(np.abs(p.base[hon] - Q[hon]).mean() / sch.X_max)
        q = p.probe_q()
        orig(t, m)
        diag.append(dict(t=t, stranded=float(c[p.ref < 0.5 * cs].sum() / c.sum()),
                         over=float(c[p.ref > 2.0 * cs].sum() / c.sum()),
                         credit=float(p.credit[~p.byz].mean()), stale=stale,
                         q_small=float((q <= sch.pc["q_min"] + 1e-12).mean())))
    sch._window_end = hooked
    o = sim.run()
    res = dict(arm=arm, seed=seed, excess=o["excess"], diag=diag, beta=beta)
    if beta:
        res["att"] = (o["att_mid"] + o["att_exit"]) / 2
        res["att_cap"] = float(o["c0"][o["A"]].sum() / o["c0"].sum())
    os.makedirs(OUT, exist_ok=True)
    with open(path, "wb") as f:
        pickle.dump(res, f)
    return path


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--arms", nargs="+", default=["default", "no_budget", "qmin02"])
    ap.add_argument("--scale", default="small")
    ap.add_argument("--rounds", type=int, default=R12H)
    ap.add_argument("--seeds", nargs="+", type=int, default=TUNE)
    ap.add_argument("--jobs", type=int, default=11)
    ap.add_argument("--beta", type=float, default=0.0, help="fraction of dishonest choosers (capture check)")
    a = ap.parse_args()
    todo = [(arm, s, a.scale, a.rounds, a.beta) for arm in a.arms for s in a.seeds]
    with get_context("fork").Pool(a.jobs) as pool:
        paths = pool.map(_run, todo, chunksize=1)
    print(f"{'arm':14s} " + " ".join(f"exc{h0}-{h0 + 3}h" for h0 in range(0, 12, 3)) + "   stranded(0-1h,11-12h)  credit  stale")
    for arm in a.arms:
        rs = [pickle.load(open(p, "rb")) for p in paths if os.path.basename(p).startswith(arm + "_")]
        rs = [r for r in rs if r["arm"] == arm and r.get("beta", 0.0) == a.beta]
        R1 = 360
        ex = [100 * np.mean([np.nanmean(r["excess"][h0 * R1:(h0 + 3) * R1]) for r in rs]) for h0 in range(0, 12, 3)]
        nw = len(rs[0]["diag"])
        k = max(1, nw // 12)
        st0 = np.mean([np.mean([d["stranded"] for d in r["diag"][:k]]) for r in rs])
        st1 = np.mean([np.mean([d["stranded"] for d in r["diag"][-k:]]) for r in rs])
        cr = [np.mean([d["credit"] for d in r["diag"][-k:]]) for r in rs]
        sl0 = np.mean([np.mean([d["stale"] for d in r["diag"][:k]]) for r in rs])
        sl1 = np.mean([np.mean([d["stale"] for d in r["diag"][-k:]]) for r in rs])
        print(f"{arm:14s} " + " ".join(f"{e:9.2f}" for e in ex) +
              f"   {100 * st0:5.1f}% -> {100 * st1:5.1f}%   {np.mean(cr):.2f}   {sl0:.3f}->{sl1:.3f}" +
              (f"   capture {100 * np.mean([r['att'].mean() for r in rs]):.2f}% (cap {100 * np.mean([r['att_cap'] for r in rs]):.2f}%)"
               if a.beta else ""), flush=True)


if __name__ == "__main__":
    main()
