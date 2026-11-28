# Simplified protocol (RESULTS_STANDALONE.md §7.5): Fixed-Share OMD mixing toward π̄, no uniform prior mix,
# asymmetric band with a minimum-share cutoff (no floor, no padding below it), 5-min reference, w = 30,
# one reading per successor per window. Override any key with cfg["regretor_v2"] = {...}.
V2_DEFAULTS = {
    "learner": "fixed_share", "fs_mix_to_ref": True, "prior_mix": 0.0, "w": 30, "reference": "hourly",
    "ref_period": 30, "band_mode": "asym_cutoff", "theta_down": 0.5, "theta_up": 0.5,
    "min_share_cutoff": 2.5e-5, "padding_cutoff": True, "eps_resurrect": 0.05, "single_reading": True,
    "audit_rate": 0.0,
}

# The paper's scheme (regretor_paper, schemes/paper.py). Override any key with cfg["regretor_paper"] = {...}.
PAPER_DEFAULTS = {
    "learner": "hedge_const", "eta": 0.3, "theta_guard": 0.25, "theta_middle": 0.5, "band": True,
    "prior": "reference", "budget": True, "budget_gamma": 0.05, "budget_Gamma": 3.0, "w": 30,
    "feedback": "probes", "probe_budget": 250, "q_min": 0.002, "probe_alloc": "reference", "X_max": 10.0, "estimator": "iw", "baseline_alpha": 1.0,
    "probe_loss": "full_delay", "probe_size": None, "reference": "committee", "committee_size": 100,
    "ref_period": 30, "stall_start": None, "stall_windows": 0, "witnesses_captured_frac": 0.0, "k_exit": 3,
    "iw_omin": 0.02, "theory_log": False, "accuracy_log": False, "stability_log": False, "rtt_log": False,
    "list_log": False,
}

# Our scheme as evaluated in the paper (scheme "ours"): the paper scheme with the control-variate estimator,
# the loss net of the round trip predicted from public coordinates, X_max = 1.5 s, η = 10 and 2.5-min windows
# (tuned on seeds 1000-1002 at 300 and 654 relays; results/data/eval/tuning_*.csv).
OURS_DEFAULTS = {**PAPER_DEFAULTS, "estimator": "baseline", "probe_loss": "geo_residual", "geo_err": 0.3,
                 "X_max": 1.5, "eta": 10.0, "w": 15}

# Final evaluation versions (new scheme names; 'ours' above is unchanged). All use realistic 6 KB probes
# (0.0366 message units, E2) at B = 250 (retuned at 654 relays, tab_retune_654.csv) and log TV(committee median,
# honest traffic-weighted mean list) and the capture decomposition (logging only).
FINAL_PROBES = {"probe_size": 0.0366, "probe_budget": 250, "tv_log": True, "capture_log": True}
VERSIONS = {
    # (a) per-guard lists in the θ1 band, earned-share budget, witnesses
    "ours_a": {**OURS_DEFAULTS, **FINAL_PROBES},
    # (b) clients of every guard sample the middle reference; guards' Hedge proposals (band 0.25) feed the median
    "ours_b": {**OURS_DEFAULTS, **FINAL_PROBES, "theta_guard": 0.0, "ref_theta_guard": 0.25},
    # (c) aggregate everywhere: clients sample the reference at both positions; choosers' lists (bands 0.25 / 0.5)
    # are proposals only; no budget, no witness enforcement
    "ours_c": {**OURS_DEFAULTS, **FINAL_PROBES, "aggregate": True, "budget": False},
    # (c') as (c) but choosers propose one Hedge step from the reference (as in b) at both positions
    "ours_c1": {**OURS_DEFAULTS, **FINAL_PROBES, "aggregate": True, "budget": False, "theta_guard": 0.0,
                "theta_middle": 0.0, "ref_theta_guard": 0.25, "ref_theta_middle": 0.5},
}

from .base import LagOracle, Oracle, Uniform, Vanilla


def make_scheme(name, sim):
    if name == "vanilla":
        return Vanilla(sim)
    if name == "uniform":
        return Uniform(sim)
    if name == "oracle":
        return Oracle(sim)
    if name == "lag_oracle":
        return LagOracle(sim)
    if name == "regretor":
        from .regretor import RegreTor
        return RegreTor(sim)
    if name == "regretor_v2":
        from .regretor import RegreTor
        sim.cfg = dict(sim.cfg)
        sim.cfg["regretor"] = {**sim.cfg["regretor"], **V2_DEFAULTS, **sim.cfg.get("regretor_v2", {})}
        return RegreTor(sim)
    if name == "regretor_paper":
        from .paper import PaperRegreTor
        sim.cfg = dict(sim.cfg)
        sim.cfg["paper"] = {**PAPER_DEFAULTS, **sim.cfg.get("regretor_paper", {})}
        return PaperRegreTor(sim)
    if name == "ours":
        from .paper import PaperRegreTor
        sim.cfg = dict(sim.cfg)
        sim.cfg["paper"] = {**OURS_DEFAULTS, **sim.cfg.get("ours", {})}
        return PaperRegreTor(sim)
    if name in VERSIONS:
        from .paper import PaperRegreTor
        sim.cfg = dict(sim.cfg)
        sim.cfg["paper"] = {**VERSIONS[name], **sim.cfg.get("ours", {})}
        return PaperRegreTor(sim)
    if name in ("sbws", "flashflow", "peerflow", "car", "predictor"):
        from .measured import SCHEMES
        return SCHEMES[name](sim)
    if name in ("claps_cr", "claps_ge"):
        from .claps import Claps
        return Claps(sim, variant=name.split("_")[1])
    if name == "thesis":
        from .thesis import ThesisRegreTor
        return ThesisRegreTor(sim)
    raise ValueError(name)
