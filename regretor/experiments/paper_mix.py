"""C2: the paper scheme's learner in the mixnet simulator (latency_aware.sim.LatMixSim, unchanged).

Policy "paper": layer-1 nodes keep lists over layer 2 and layer-2 nodes over layer 3. Each window every node
probes its successors with loop packets (q = min(1, max(B·π̄, q_min)), so with W = 80 and B = 250 every successor
every window); a reading is the cost-to-go through the successor (link latency + queueing + a Poisson mixing delay,
and for layer 1 the expected remainder under the successor's list), capped at X_max. Constant-step Hedge, the
earned-share budget, the box [e^-θ π̄, π̄(1 + min(e^θ − 1, c + γ))] with θ = 0.25 (layer 1) / 0.5 (layer 2), and the
coordinate-wise median of all lists as the reference every window (n_c ≥ W, so the committee median equals it).
"""
import numpy as np

from latency_aware.sim import LatMixSim

from ..band import kl_project_bounds, median_reference, normalize
from ..schemes import PAPER_DEFAULTS
from ..schemes.paper import budget_step, budget_upper, probe_estimate


class PaperMixSim(LatMixSim):
    def _setup(self):
        if self.lc["policy"] != "paper":
            return super()._setup()
        W = self.W
        pc = dict(PAPER_DEFAULTS, **self.c.get("paper", {}))
        self.pc = pc
        self.Ls = (self.L12, self.L23)
        self.pools = []
        for li, th in ((0, pc["theta_guard"]), (1, pc["theta_middle"])):
            ref = np.full(W, 1.0 / W)
            self.pools.append({"ref": ref, "sig": np.tile(ref, (W, 1)), "credit": np.full((W, W), pc["budget_Gamma"]),
                               "theta": th, "L": self.Ls[li]})
        self.prng = np.random.default_rng([self.c["seed"], 777])
        self._publish()

    def _publish(self):
        if self.lc["policy"] != "paper":
            return super()._publish()
        for p in self.pools:
            p["sigma"] = p["sig"]
        self.D2 = np.zeros(self.W)

    def _window_update(self, t, rho_read):
        if self.lc["policy"] != "paper":
            return super()._window_update(t, rho_read)
        pc, W = self.pc, self.W
        qd = self.qd_last
        mix = self.c["delay1"]
        X_max = pc["X_max"]
        # cost-to-go of a layer-2 node choosing layer-3 node k, and the expected remainder through layer-2 node j
        Q2 = self.L23 + qd[2][None, :] + mix
        tail2 = (self.pools[1]["sig"] * Q2).sum(1)
        Q1 = self.L12 + qd[1][None, :] + mix + tail2[None, :]
        for p, Q in zip(self.pools, (Q1, Q2)):
            q = np.minimum(1.0, np.maximum(pc["probe_budget"] * p["ref"], pc["q_min"]))
            probed = self.prng.random((W, W)) < q[None, :]
            X = np.minimum(Q + self.prng.exponential(mix, (W, W)) - mix, X_max)   # one random mixing delay per probe
            lhat = np.where(probed, probe_estimate(X, q[None, :], X_max), 0.0)
            lw = np.log(np.maximum(p["sig"], 1e-300)) - pc["eta"] * lhat
            lw -= lw.max(1, keepdims=True)
            tilde = normalize(np.exp(lw))
            p["credit"], _ = budget_step(p["sig"], p["ref"], p["credit"], pc["budget_gamma"], pc["budget_Gamma"])
            p["ref"] = median_reference(p["sig"])
            lo = np.exp(-p["theta"]) * p["ref"]
            hi = budget_upper(p["ref"][None, :], p["credit"], p["theta"], pc["budget_gamma"]) if pc["budget"] else \
                np.broadcast_to(np.exp(p["theta"]) * p["ref"], (W, W))
            p["sig"] = kl_project_bounds(tilde, lo, hi)
        self._publish()


def run_paper_mix(cfg):
    from latency_aware.sim import run_lat
    import latency_aware.sim as LS
    orig = LS.LatMixSim
    try:
        LS.LatMixSim = PaperMixSim
        return run_lat(cfg)
    finally:
        LS.LatMixSim = orig
