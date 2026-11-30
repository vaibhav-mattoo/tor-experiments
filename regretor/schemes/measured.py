"""Baselines from the literature that change how relays are weighted or chosen (opt-in schemes).

All of them keep Tor's guard choice (consensus guard weights, persistent per client), as every other arm.

* ``sbws``     Tor's current scanner. Hourly, every relay is measured with a 2-hop download whose rate is the
               bandwidth a new stream gets (processor sharing: c·(1−ρ̄), with log-normal measurement noise), and
               the weight is sbws's Torflow scaling (sbws/lib/v3bwfile.py, ``bw_torflow_scale``, L1422–1526):
               w = max(bw_mean/mu, bw_filt/muf) · desc_bw, capped at 5 % of the total (TORFLOW_BW_MARGIN). The
               descriptor bandwidth is the relay's observed bandwidth: the largest carried load seen so far
               (started from the consensus weight). bw_filt is approximated by bw_mean (one stream per hour).
* ``flashflow`` Central capacity measurement (Traudt, Jansen, Johnson): capacity within 11 % of truth 95 % of the
               time (log-normal σ = 0.056), re-measured every 24 h (default ``period_h``).
* ``peerflow`` Johnson et al. PoPETs 2017, Fig. 2/3: weights from peers' reports of carried traffic ρ (Laplace
               noise), ε_inc = ε_dec = 0.25, target utilisation t = network utilisation, self-reported capacity σ
               as the ceiling, κ bootstrapped from the consensus. Updated every ``period_h`` hours (the paper's
               median is 27.7 h; the default here is 1 h, which favours PeerFlow).
* ``car``      Congestion-aware routing (Wang, Bauer, Forero, Goldberg, FC 2012): per-relay congestion estimates
               from circuit round trips (Tc = T − Tmin + γ, γ = 0.02 s, split over the hops as in §4.4, mean of
               the last L = 20); long-term selection draws 10 candidates by weight and picks one with
               P ∝ 1/(α + t_c); instant response rebuilds a circuit whose congestion exceeds 0.5 s. Estimates are
               pooled over all clients (more information than any single client has: favours CAR).
* ``predictor`` PredicTor (Barton et al., ACM TOPS 2025): draw middle and exit by weight, a gradient-boosted
               classifier on (bandwidth, latitude, longitude) of the three hops predicts whether the path is
               slower than the median of the training data, and slow paths are redrawn (up to ``max_draws``).
               Retrained every hour on the previous hour's circuits (end-to-end latency as the label).

MirageFlow (Sendner et al., NDSS 2024) is the adversary kind ``mirageflow``: the adversarial relays are clusters
of ``cluster_n`` co-resident relays that detect scanner traffic and give the measured relay the whole link, so
scanner-based weights (consensus, sbws, FlashFlow) of adversarial relays are multiplied by ``cluster_n``.
"""
import numpy as np

from ..env import rng_for
from ..sampling import sample_vector
from ..torweights import position_weights
from .base import Scheme

DEFAULTS = {
    "sbws": {"meas_noise": 0.15, "cap_frac": 0.05, "period_h": 1.0},
    "flashflow": {"err": 0.056, "period_h": 24.0},
    "peerflow": {"eps_inc": 0.25, "eps_dec": 0.25, "laplace_frac": 0.01, "period_h": 1.0},
    "car": {"gamma": 0.02, "L": 20, "alpha": 0.02, "n_cand": 10, "drop_s": 0.5, "sample": 400},
    "predictor": {"max_draws": 4, "train_max": 30000, "period_h": 1.0},
}


def _inflate(sim):
    adv = sim.cfg["adversary"]
    if adv["kind"] == "mirageflow":
        return np.where(sim.env.A, float(adv.get("cluster_n", 10)), 1.0)
    if adv.get("mirage_n") and adv.get("scanner_infl", False):
        # fix (2026-11-29): a combined attack run by a MirageFlow cluster (adversary key mirage_n) inflates the scanner too, as
        # env.directory already does for the consensus. Without this, the F8 "MirageFlow + favour probes" baseline rows had NO
        # inflation (FlashFlow 4.86 % vs 50.5 % for MirageFlow alone). Opt-in key so the cached old rows stay reproducible.
        return np.where(sim.env.A, float(adv["mirage_n"]), 1.0)
    return np.ones(sim.env.n)


class CentralWeights(Scheme):
    """Middle/exit choice by position weights computed from a scheme-specific weight vector."""
    variant = None

    def __init__(self, sim):
        super().__init__(sim)
        self.name = self.variant
        self.pc = {**DEFAULTS[self.variant], **self.cfg.get(self.variant, {})}
        env = self.env
        env.directory(0)
        self.infl = _inflate(sim)
        self.r = rng_for(self.cfg["seed"], "scheme", 31)
        self.period = max(1, int(round(self.pc["period_h"] * 3600 / env.delta)))
        self.y_sum = np.zeros(env.n)
        self.rho_sum = np.zeros(env.n)
        self.y_peak = np.zeros(env.n)
        self.nr = 0
        self.w = self.init_weights()
        self._set(self.w)
        self.log = []

    def _set(self, w):
        """Tor position weights from w; if the dir-spec balance equations have no solution for this w (the
        CLAPS implementation raises), keep the last valid Wxx constants, as the authorities keep the last case."""
        env = self.env
        try:
            self.wg_own, self.wm, self.we, self.bww = position_weights(w, env.guard, env.exit)
        except (ValueError, UnboundLocalError):  # the CLAPS file leaves Wgg unset in one degenerate case
            self.n_bww_fallback = getattr(self, "n_bww_fallback", 0) + 1
            self.wg_own, self.wm, self.we, _ = position_weights(w, env.guard, env.exit, getattr(self, "bww", env.bww))
        if self.cfg.get("baseline_guards") == "own" and self.cfg.get("baseline_guard_redraw", "update") == "update":
            # opt-in: guards are drawn from the scheme's own guard weights, as if the scheme were deployed. Each
            # client keeps its random number, so a weight update moves only the clients near a CDF boundary.
            # Guards are re-drawn at every weight update (steady state of a deployment; generous in dynamics).
            # (baseline_guard_redraw: "never" = drawn once, fixed; "hourly" = re-drawn every hour, see observe)
            have = np.flatnonzero(env.c_guard >= 0)
            if len(have):
                env.c_guard[have] = sample_vector(self.wg_own, env.c_uguard[have])

    def guards_for(self, country, u):
        if self.cfg.get("baseline_guards") == "own":
            return sample_vector(self.wg_own, u)
        return super().guards_for(country, u)

    def choose(self, t, m, gl, dry=False):
        u = self.rng.random((2, m.N))
        return sample_vector(self.wm, u[0]), sample_vector(self.we, u[1])

    def _hourly_redraw(self, t):
        if self.cfg.get("baseline_guards") == "own" and self.cfg.get("baseline_guard_redraw") == "hourly" and \
                (t + 1) % int(round(3600.0 / self.env.delta)) == 0:
            env = self.env
            have = np.flatnonzero(env.c_guard >= 0)
            if len(have):
                env.c_guard[have] = sample_vector(self.wg_own, env.c_uguard[have])

    def observe(self, t, obs, m, mids, exits):
        self._hourly_redraw(t)
        y = obs.rho * obs.c
        self.y_sum += y
        self.rho_sum += obs.rho
        self.y_peak = np.maximum(self.y_peak, np.minimum(y, obs.c))
        self.nr += 1
        if (t + 1) % self.period == 0:
            self.w = self.update(t, obs)
            self._set(self.w)
            self.y_sum[:] = 0
            self.rho_sum[:] = 0
            self.nr = 0

    def final_stats(self):
        return {"log": self.log, "n_bww_fallback": getattr(self, "n_bww_fallback", 0)}


class Sbws(CentralWeights):
    variant = "sbws"

    def init_weights(self):
        env = self.env
        self.desc = env.cw0 * self.infl     # descriptor observed bandwidth; starts at the current consensus
        return self.desc.copy()

    def update(self, t, obs):
        env = self.env
        rho = self.rho_sum / max(self.nr, 1)
        # a measurement stream under processor sharing gets the spare share of the link
        meas = env.c * np.maximum(1.0 - rho, 0.02) * np.exp(self.r.normal(0.0, self.pc["meas_noise"], env.n))
        meas = meas * self.infl            # MirageFlow: the measured relay gets the whole cluster's link
        if self.pc.get("avg_days"):
            # opt-in: sbws aggregates the measurements of the last avg_days days (default data_period 5 days):
            # the weight uses the mean of every measurement so far, up to that cap
            self.meas_hist = getattr(self, "meas_hist", [])
            self.meas_hist.append(meas)
            keep = max(1, int(round(float(self.pc["avg_days"]) * 24.0 / float(self.pc["period_h"]))))
            del self.meas_hist[:-keep]
            meas = np.mean(self.meas_hist, axis=0)
        self.desc = np.maximum(self.desc, self.y_peak * self.infl)
        bw = meas / meas.mean() * self.desc
        cap = self.pc["cap_frac"] * bw.sum()
        bw = np.minimum(bw, cap)
        self.log.append({"t": t, "w_err": float(np.median(np.abs(np.log(bw / bw.sum() / (env.c / env.c.sum())))))})
        return bw


class FlashFlow(CentralWeights):
    variant = "flashflow"

    def __init__(self, sim):
        super().__init__(sim)
        if self.pc.get("stagger", False):
            # opt-in: each relay is re-measured once per period_h at its own offset (FlashFlow measures relays one at a
            # time across the period); the latest measurements are published every publish_h hours (the consensus)
            env = self.env
            self.st_meas = np.asarray(self.w, float).copy()
            self.st_off = rng_for(self.cfg["seed"], "scheme", 32).integers(0, self.period, env.n)
            self.st_pub = max(1, int(round(float(self.pc.get("publish_h", 1.0)) * 3600 / env.delta)))

    def observe(self, t, obs, m, mids, exits):
        if not self.pc.get("stagger", False):
            return super().observe(t, obs, m, mids, exits)
        self._hourly_redraw(t)
        env = self.env
        due = np.flatnonzero((t - self.st_off) % self.period == 0) if t > 0 else np.array([], np.int64)
        if len(due):
            noise = np.exp(self.r.normal(0.0, self.pc["err"], len(due)))
            self.st_meas[due] = env.c[due] * noise * self.infl[due]
        if (t + 1) % self.st_pub == 0:
            self.w = self.st_meas.copy()
            self._set(self.w)

    def _measure(self):
        env = self.env
        return getattr(env, "c", env.c0) * np.exp(self.r.normal(0.0, self.pc["err"], env.n)) * self.infl

    def init_weights(self):
        return self._measure()

    def update(self, t, obs):
        return self._measure()


class PeerFlow(CentralWeights):
    variant = "peerflow"

    def init_weights(self):
        env = self.env
        self.kappa = env.cw0 * self.infl     # bootstrapped from the scanner's weights
        self.sigma = env.c0 * self.infl      # self-reported capacity (honest relays report the truth; a MirageFlow
                                             # cluster reports the whole link)
        return self.kappa.copy()

    def update(self, t, obs):
        env, pc = self.env, self.pc
        y = self.y_sum / max(self.nr, 1)
        rho = y + self.r.laplace(0.0, pc["laplace_frac"] * y.mean(), env.n)    # peers' noisy traffic reports
        tt = max(y.sum() / env.c.sum(), 1e-3)                                    # target utilisation
        k, s = self.kappa, self.sigma
        kp = np.minimum(np.maximum(rho / tt, k), s)
        om = np.minimum(np.maximum((1 + pc["eps_inc"]) * k, kp), s)
        prob = (rho < (1 - pc["eps_dec"]) * k * tt) & (rho / tt < s)
        kp = np.where(prob, np.minimum(np.maximum(rho, 0) / tt, s), kp)
        om = np.where(prob, np.minimum((1 + pc["eps_inc"]) * kp, s), om)
        self.kappa = np.maximum(kp, 1e-9)
        return np.maximum(om, 1e-9)


class CAR(Scheme):
    name = "car"

    def __init__(self, sim):
        super().__init__(sim)
        self.pc = {**DEFAULTS["car"], **self.cfg.get("car", {})}
        env = self.env
        env.directory(0)
        self.tc = np.zeros(env.n)            # per-relay congestion estimate (s)
        self.qd_last = np.zeros(env.n)
        self.r = rng_for(self.cfg["seed"], "scheme", 32)
        self.n_rebuild = 0

    def _pick(self, w, N):
        pc = self.pc
        k = pc["n_cand"]
        cand = sample_vector(w, self.rng.random(N * k)).reshape(N, k)
        sc = 1.0 / (pc["alpha"] + self.tc[cand])
        cdf = np.cumsum(sc, 1)
        u = self.rng.random(N) * cdf[:, -1]
        j = np.minimum((cdf < u[:, None]).sum(1), k - 1)
        return cand[np.arange(N), j]

    def choose(self, t, m, gl, dry=False):
        env = self.env
        mids = self._pick(env.wm, m.N)
        exits = self._pick(env.we, m.N)
        # instant response: a circuit whose measured congestion exceeds drop_s is rebuilt once
        cong = self.qd_last[m.guard] + self.qd_last[mids] + self.qd_last[exits] - 3 * self.cfg["queue"]["base_ms"] / 1000
        bad = cong > self.pc["drop_s"]
        if bad.any():
            nb = int(bad.sum())
            mids[bad] = self._pick(env.wm, nb)
            exits[bad] = self._pick(env.we, nb)
            if not dry:
                self.n_rebuild += nb
        return mids, exits

    def observe(self, t, obs, m, mids, exits):
        pc = self.pc
        qd = obs.qdelay
        self.qd_last = qd
        if not m.N:
            return
        k = min(pc["sample"], m.N)
        i = self.r.choice(m.N, size=k, replace=False)
        g, mi, ex = m.guard[i], mids[i], exits[i]
        b0 = self.cfg["queue"]["base_ms"] / 1000
        Tc = (qd[g] - b0) + (qd[mi] - b0) + (qd[ex] - b0) + pc["gamma"]
        # §4.4: split the circuit's congestion over its hops in proportion to their current estimates
        e1, e2, e3 = self.tc[g] + 1e-3, self.tc[mi] + 1e-3, self.tc[ex] + 1e-3
        den = 2 * e1 + 2 * e2 + e3
        a = 1.0 / pc["L"]
        for r_, sh in ((g, Tc * 2 * e1 / den), (mi, Tc * 2 * e2 / den), (ex, Tc * e3 / den)):
            s = np.bincount(r_, weights=sh, minlength=self.env.n)
            c = np.bincount(r_, minlength=self.env.n)
            upd = c > 0
            self.tc[upd] = (1 - a) ** c[upd] * self.tc[upd] + (1 - (1 - a) ** c[upd]) * s[upd] / c[upd]

    def final_stats(self):
        return {"n_rebuild": self.n_rebuild}


class PredicTor(Scheme):
    name = "predictor"
    needs_latency = True

    def __init__(self, sim):
        super().__init__(sim)
        self.pc = {**DEFAULTS["predictor"], **self.cfg.get("predictor", {})}
        env = self.env
        env.directory(0)
        self.period = max(1, int(round(self.pc["period_h"] * 3600 / env.delta)))
        self.model = None
        self.buf_X, self.buf_y = [], []
        self.r = rng_for(self.cfg["seed"], "scheme", 33)
        self.n_redraw = 0
        self.acc = []

    def _feat(self, g, mi, ex):
        env = self.env
        lw = np.log(np.maximum(env.cw, 1e-9))
        return np.column_stack([lw[g], env.lat[g], env.lon[g], lw[mi], env.lat[mi], env.lon[mi],
                                lw[ex], env.lat[ex], env.lon[ex]]).astype(np.float32)

    def choose(self, t, m, gl, dry=False):
        env = self.env
        N = m.N
        mids = sample_vector(env.wm, self.rng.random(N))
        exits = sample_vector(env.we, self.rng.random(N))
        if self.model is None or N == 0:
            return mids, exits
        slow = self.model.predict(self._feat(m.guard, mids, exits)).astype(bool)
        for _ in range(self.pc["max_draws"] - 1):
            if not slow.any():
                break
            idx = np.flatnonzero(slow)
            mids[idx] = sample_vector(env.wm, self.rng.random(len(idx)))
            exits[idx] = sample_vector(env.we, self.rng.random(len(idx)))
            if not dry:
                self.n_redraw += len(idx)
            slow[idx] = self.model.predict(self._feat(m.guard[idx], mids[idx], exits[idx])).astype(bool)
        return mids, exits

    def observe(self, t, obs, m, mids, exits):
        if obs.lat is not None and m.N:
            k = min(200, m.N)
            i = self.r.choice(m.N, size=k, replace=False)
            self.buf_X.append(self._feat(m.guard[i], mids[i], exits[i]))
            self.buf_y.append(obs.lat[i])
        if (t + 1) % self.period == 0 and self.buf_X:
            from sklearn.ensemble import HistGradientBoostingClassifier
            X = np.concatenate(self.buf_X)
            y = np.concatenate(self.buf_y)
            if len(X) > self.pc["train_max"]:
                j = self.r.choice(len(X), self.pc["train_max"], replace=False)
                X, y = X[j], y[j]
            lab = (y > np.median(y)).astype(int)
            mdl = HistGradientBoostingClassifier(max_iter=100, random_state=int(self.cfg["seed"]) % 2 ** 31)
            mdl.fit(X, lab)
            self.acc.append(float(mdl.score(X, lab)))
            self.model = mdl
            self.buf_X, self.buf_y = [], []

    def final_stats(self):
        return {"n_redraw": self.n_redraw, "train_acc": self.acc}


SCHEMES = {"sbws": Sbws, "flashflow": FlashFlow, "peerflow": PeerFlow, "car": CAR, "predictor": PredicTor}
