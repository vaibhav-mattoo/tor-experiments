"""The scheme of the paper "Decentralized No-Regret Routing for Anonymity Networks" (regretor_paper).

Per chooser and window (paper Algorithm 1): probe relays of the pool with probability
q(u) = min(1, max(B·π̄(u), q_min)); reading X = round-trip cost-to-go through u (and, for a guard,
through an exit drawn from u's current list), capped at X_max; unbiased estimate ℓ̂ = X/(X_max q).
Constant-step Hedge σ̃ ∝ σ·exp(-η ℓ̂), earned-share budget c ← min(Γ, c + γ − e), committee reference
(seat-weighted median of a sortition sample of lists), and KL projection onto the box
[e^-θ π̄, π̄(1 + min(e^θ − 1, c + γ))]. Every list clients use is certified (inside its box) unless the
chooser's witnesses are captured. Guards are chosen as in Tor (vanilla) in every arm.

Readings never use self-reported quantities: they are computed from the true queueing state.
Every option is a key in PAPER_DEFAULTS (schemes/__init__.py) so it can be switched off for ablations.
"""
import numpy as np

from ..band import kl_project_bounds, median_reference, normalize, weighted_median_reference
from ..env import rng_for
from ..geo import prop_latency_s
from ..metrics import per_hop_slowdown
from ..sampling import StackedSampler, sample_vector
from .base import Scheme


def probe_estimate(X, q, X_max):
    """Unbiased loss estimate of a probed relay: X/(X_max q) (0 for unprobed relays)."""
    return np.minimum(X, X_max) / (X_max * q)


def budget_upper(ref, credit, theta, gamma):
    """Upper limit of the box under the earned-share budget: π̄(1 + min(e^θ − 1, c + γ))."""
    return ref * (1.0 + np.minimum(np.exp(theta) - 1.0, credit + gamma))


def budget_step(sigma, ref, credit, gamma, Gamma):
    """Credit update after a window: c ← min(Γ, c + γ − e), e = (σ/π̄ − 1)^+. Returns (credit, e)."""
    e = np.maximum(0.0, np.divide(sigma, ref, out=np.ones_like(sigma), where=ref > 0) - 1.0)
    return np.clip(credit + gamma - e, 0.0, Gamma), e


class PaperPool:
    def __init__(self, sch, name, choosers, succs, prior, theta):
        self.sch, self.name = sch, name
        pc = sch.pc
        env = sch.env
        self.ch = np.asarray(choosers)
        self.su = np.asarray(succs)
        self.C, self.m = len(self.ch), len(self.su)
        self.row_of = np.full(env.n, -1)
        self.row_of[self.ch] = np.arange(self.C)
        self.col_of = np.full(env.n, -1)
        self.col_of[self.su] = np.arange(self.m)
        self.theta = theta
        self.band = pc["band"]
        if pc["prior"] == "uniform":
            prior = np.ones(self.m)
        self.ref = normalize(np.asarray(prior, float))
        self.sigma = np.tile(self.ref, (self.C, 1))
        self.credit = np.full((self.C, self.m), float(pc["budget_Gamma"]))
        self.byz = np.zeros(self.C, bool)
        self.captured = np.zeros(self.C, bool)
        self.colluder_cols = np.flatnonzero(env.A[self.su])
        self.posted = self.sigma
        self.client = self.sigma
        self.sampler = StackedSampler(self.client)
        self.win = 0
        self.base = np.zeros((self.C, self.m))   # control-variate baseline b(u): own last reading (estimator="baseline")
        self.n_clip = 0
        self.n_est = 0
        self.ref_hist = []
        self.ref_max = self.ref
        self.agg = bool(sch.pc.get("aggregate", False))
        self.note_ref()
        self._reset()

    def _reset(self):
        C, m = self.C, self.m
        self.lsum = np.zeros(C * m)       # Σ ℓ̂ contributions (probes) or Σ X (user traffic)
        self.lcnt = np.zeros(C * m)
        self.K = np.zeros(C)              # user circuits per chooser this window
        self.qd_sum = np.zeros(self.sch.env.n)
        self.rho_sum = np.zeros(self.sch.env.n)
        self.nr = 0
        self.n_probe = 0
        self.err_abs = []                 # |X - Q| for probed entries (reading error)

    # ---------------------------------------------------------------- lists
    def skewed(self):
        s = np.zeros(self.m)
        if len(self.colluder_cols):
            s[self.colluder_cols] = 1.0 / len(self.colluder_cols)
        return s

    def bounds(self, ref, credit):
        lo = np.exp(-self.theta) * ref
        if self.sch.pc["budget"]:
            hi = budget_upper(ref[None, :], credit, self.theta, self.sch.pc["budget_gamma"])
        else:
            hi = np.broadcast_to(np.exp(self.theta) * ref, credit.shape)
        return lo, hi

    def project(self, P, ref, credit):
        if not self.band:
            return normalize(P)
        lo, hi = self.bounds(ref, credit)
        return kl_project_bounds(P, lo, hi)

    def probe_q(self):
        pc = self.sch.pc
        if self.sch.cp:
            # opt-in committee-only probing: per-member budget B_c, or every successor every window ("all")
            B = pc.get("cp_budget", 250)
            if B == "all":
                return np.ones(self.m)
            return np.minimum(1.0, np.maximum(float(B) * self.ref, pc["q_min"]))
        if pc["probe_alloc"] == "uniform":
            return np.full(self.m, min(1.0, pc["probe_budget"] / self.m))
        q = np.maximum(pc["probe_budget"] * self.ref, pc["q_min"])
        if pc.get("probe_floor") == "max_ref" and self.ref_hist:
            # opt-in floor from the long-run share: q(u) >= frac * B * max reference share over the last H hours,
            # so a relay whose share collapsed (e.g. after a capacity dip) is still re-checked
            q = np.maximum(q, float(pc.get("probe_floor_frac", 1.0)) * pc["probe_budget"] * self.ref_max)
        return np.minimum(1.0, q)

    def note_ref(self):
        """Keep the reference shares of the last probe_floor_h hours (only with probe_floor='max_ref')."""
        pc = self.sch.pc
        if pc.get("probe_floor") != "max_ref":
            return
        keep = max(1, int(round(float(pc.get("probe_floor_h", 24)) * 3600 / self.sch.env.delta / int(pc["ref_period"]))))
        self.ref_hist.append(self.ref.copy())
        if len(self.ref_hist) > keep:
            self.ref_hist.pop(0)
        self.ref_max = np.max(self.ref_hist, axis=0)

    def sample(self, rows, u):
        if self.agg:
            rows = np.zeros(len(u), np.int64)
        return self.su[self.sampler.sample(rows, u)]


class PaperRegreTor(Scheme):
    name = "regretor_paper"

    def __init__(self, sim):
        super().__init__(sim)
        self.pc = pc = self.cfg["paper"]
        env = self.env
        env.directory(0)
        self.cp = bool(pc.get("committee_probe", False))
        self.loss_kind = pc.get("loss", "delay")
        self.w = pc["w"]
        self.X_max = pc["X_max"]
        self.eta = float(pc["eta"])
        self.ps = pc["probe_size"] if pc["probe_size"] is not None else self.cfg["regretor"]["dummy_size"]
        ex_ids = np.flatnonzero(env.exit)
        self.mid = PaperPool(self, "mid", np.flatnonzero(env.guard), np.arange(env.n), env.wm, pc["theta_guard"])
        self.ex = PaperPool(self, "exit", np.arange(env.n), ex_ids, env.we[ex_ids], pc["theta_middle"])
        self.pools = (self.mid, self.ex)
        self.rng_p = rng_for(self.cfg["seed"], "probe")
        self.rng_c = rng_for(self.cfg["seed"], "committee")
        adv = self.cfg["adversary"]
        self.adv_kind = adv["kind"]
        self._t = 0
        r = rng_for(self.cfg["seed"], "adv", 1)
        for p, share in ((self.mid, env.wg), (self.ex, env.wm)):
            if adv["beta_ch"] > 0:
                tw = share[p.ch] / max(share[p.ch].sum(), 1e-12)
                order = r.permutation(p.C)
                k = int(np.searchsorted(np.cumsum(tw[order]), adv["beta_ch"])) + 1
                p.byz[order[:k]] = True
                byz_rows = np.flatnonzero(p.byz)
                nc = int(round(pc["witnesses_captured_frac"] * len(byz_rows)))
                p.captured[byz_rows[:nc]] = True
            self._publish(p)
        # propagation tables (s, one way); client→guard computed per sample
        f = lambda a1, o1, a2, o2: prop_latency_s(a1[:, None], o1[:, None], a2[None, :], o2[None, :],
                                                  sim.infl, sim.hop_ms)
        self.rr = f(env.lat, env.lon, env.lat, env.lon)
        if pc["probe_loss"] == "queueing_only":
            self.rr = np.zeros_like(self.rr)
        if pc["probe_loss"] == "geo_residual":
            # the chooser subtracts the round trip it predicts from the relays' public coordinates; the prediction
            # has a persistent per-pair multiplicative error exp(N(0, geo_err))
            ge = float(pc.get("geo_err", 0.3))
            self.rr_hat = self.rr * np.exp(rng_for(self.cfg["seed"], "probe", 5).normal(0.0, ge, self.rr.shape))
            sp = float(self.cfg["adversary"].get("geo_spoof_ms", 0.0))
            if sp and env.A.any():
                # opt-in geolocation spoofing: adversarial relays advertise coordinates that make every predicted
                # round trip to or from them sp ms too long, so their measured residual looks that much faster
                self.rr_hat[:, env.A] += sp / 2000.0
                self.rr_hat[env.A, :] += sp / 2000.0
        self.base_s = self.cfg["queue"]["base_ms"] / 1000.0
        self.rho_cap = self.cfg["queue"]["rho_cap"]
        self.pending = []
        self.sched = {}
        self.wlog = []              # per-window records
        self.sel_mid = []           # per-window middle selection counts
        self.lists_mid = []         # per-window guards' lists (list_log)
        self.ml_win = np.zeros(env.n)
        self.rtt = []
        self.snap = []              # theory snapshots
        self.track_rows = {p.name: None for p in self.pools}
        self.track = {p.name: [] for p in self.pools}
        if pc["theory_log"]:
            rt = rng_for(self.cfg["seed"], "metrics")
            for p in self.pools:
                hon = np.flatnonzero(~p.byz)
                self.track_rows[p.name] = rt.choice(hon, size=min(8, len(hon)), replace=False)
        self.dummy_last = (0.0, 0.0, 0.0)
        # ---- opt-in design fixes and logs (absent keys: old behaviour, bit for bit)
        self.timing = pc.get("probe_timing", "first_exchange")
        self.deferred = {}                      # probe_timing="lifetime": due round -> readings
        self.rng_life = rng_for(self.cfg["seed"], "probe", 9)
        self.rng_fav = rng_for(self.cfg["seed"], "probe", 10)
        self._round = 0
        self.geo_cap = bool(pc.get("geo_cap", False)) and pc["probe_loss"] == "geo_residual"
        if self.geo_cap:
            # minimum raw reading per (chooser, successor) over the last geo_cap_h hours, in hourly buckets
            self.gc_H = max(1, int(round(float(pc.get("geo_cap_h", 24)))))
            self.gc_R = int(round(3600.0 / env.delta))
            for p in self.pools:
                p.gmin = np.full((self.gc_H, p.C * p.m), np.inf)
            self.gc_bucket = 0
            self.gc_hour = 0
            self.gc_mode = pc.get("geo_cap_mode", "pair")
        if pc.get("drift_log", False):
            rd = rng_for(self.cfg["seed"], "metrics", 3)
            for p in self.pools:
                others = np.setdiff1d(np.arange(p.m), p.colluder_cols)
                p.drift_cols = np.concatenate([p.colluder_cols, rd.choice(others, size=min(20, len(others)), replace=False)])
                p.drift_nA = len(p.colluder_cols)
        self.att_lat = bool(pc.get("att_lat_log", False))
        self.ref_avg = np.zeros(env.n) if pc.get("ref_avg_log", False) else None
        self.n_ref_avg = 0
        self.ref_avg_from = int(pc.get("ref_avg_from", 0))   # opt-in: average the middle reference from this round on
        # ---- round-3 opt-in keys (absent: old behaviour, bit for bit)
        self.mom_k = pc.get("mom_k")                         # median-of-means: k probe slots per member, relay and window
        self.rho_floor = float(pc.get("rho_floor", 0.02))    # logutil: lower clip of ρ̂
        self.rho_over = pc.get("rho_over")                   # logutil: ρ̂ > 1 for backlogged relays, None = off
        self.load_from = pc.get("load_log_from")             # per-relay load split (guard/middle/exit) from this round on
        if self.load_from is not None:
            self._ld = {k: np.zeros(env.n) for k in ("gl", "ml", "el", "bg", "dummy", "rho", "over", "qd", "c")}
            self._ld_n = 0
        self.pos_log = bool(pc.get("pos_log", False))        # per-window position split, TV to the optimum, potential Ψ
        if self.pos_log:
            self._pl = {k: np.zeros(env.n) for k in ("gl", "ml", "el", "bg", "dummy")}
            self._pl_n = 0
        self._dummy_vec = None
        self.implied_from = pc.get("implied_log_from")
        self.mom_group = pc.get("mom_group")                 # grouped median-of-means: members pool readings in groups of g
        self.rng_grp = rng_for(self.cfg["seed"], "committee", 7)
        # ---- final-round opt-in keys (absent: old behaviour, bit for bit)
        self.guard_rule = pc.get("guard_rule")               # None | "learn" | "avg_ref" | "oracle"
        self.cover_r = pc.get("cover_r")                     # readers-only median + coverage by r members
        self.ref_clip = bool(pc.get("ref_clip", False))      # validity rule: new reference within e^θp of the old
        self.step_log = bool(pc.get("step_log", False))
        self.regret_log = bool(pc.get("regret_log", False))
        self.geo_correct = bool(pc.get("geo_correct", True)) # False: the residual keeps the full propagation delay
        self.readers_log = bool(pc.get("readers_log", False))  # per update: readers per relay and true queueing delay
        self.share_floor = bool(pc.get("share_floor", False))  # C5b: π̄(u) ≥ e^{-θp} × its share when last well read
        self.cp_eligible = bool(pc.get("cp_eligible", False))  # C6: seats only for relays with client > probe circuits
        # ---- round-5 opt-in keys: path-minimum reading with the Shadow queue model's inverse, new attacks, logs
        self.pathmin = pc.get("reading") in ("pathmin", "anchored")      # anchored keeps the path-minimum probes (hot-relay rule)
        qc = self.cfg["queue"]
        self.w_rho = np.asarray(qc.get("w_rho", pc.get("w_rho", [0.0, 1.0])), float)
        self.w_s = np.asarray(qc.get("w_s", pc.get("w_s", [0.0, 1.0])), float)
        self.idle_log = bool(pc.get("idle_log", False))
        if self.idle_log:
            self._il_rho = np.zeros(env.n)
            self._il_n = 0
        # opt-in: averages for guard-weight candidates g1 (expected total load from public shares) and g2 (capacity
        # estimate = expected total load / committee ρ̂), accumulated from ref_avg_from on
        self.gavg = bool(pc.get("guard_avg_log", False))
        if self.gavg:
            self.g1_acc = np.zeros(env.n); self.g2_acc = np.zeros(env.n); self.n_gavg = 0      # committee's implied loss vs the true loss, from this round on
        gw = pc.get("guard_weights")
        # opt-in: clients draw guards from these weights (e.g. a time average of the middle reference, the design's
        # guard weight), restricted to relays with the Guard flag
        self.gw = None if gw is None else np.asarray(gw, float) * env.guard
        if self.guard_rule is not None:
            # opt-in guard position: guard weights start from the consensus (oracle: true capacity) and are updated
            # every guard_period rounds until guard_warm; clients re-draw their guards at each update
            base_w = env.c0 if self.guard_rule == "oracle" else env.wg
            self.gw = np.asarray(base_w, float) * env.guard
            self.gw = self.gw / self.gw.sum()
            self.g_period = int(pc.get("guard_period", 360))
            self.g_warm = int(pc.get("guard_warm", 2160))
            self.g_avg = np.zeros(env.n)
            self.g_navg = 0
            self.g_log = []
        if self.cp:
            assert pc.get("aggregate", False), "committee_probe needs the aggregate mode (version (c))"
            for p in self.pools:
                p.cp_acc = np.zeros((p.C, p.m))
                p.cp_nw = 0
                p.cp_rho = np.full((p.C, p.m), np.nan)     # logutil: last utilisation estimate per (member, successor)
                p.cp_arrived = [0, 0]                      # readings used / probes sent (late readings are lost)
                self._cp_draw(p)
        self._al = np.zeros(4)                  # Σ qd at A hops, # A hops, Σ qd all hops, # hops (users, mid+exit)
        if self.pathmin:
            # per (member, successor) path: hourly buckets of the minimum raw reading and the reading count, kept for
            # pm_E hours; the exit of a guard member's probe through u is fixed per (member, u) so the path is stable
            self.pm_H = max(1, int(round(float(pc.get("pm_E", 24)))))
            self.pm_R = int(round(3600.0 / env.delta))
            self.pm_hour, self.pm_bucket = 0, 0
            for p in self.pools:
                p.pm_min = np.full((self.pm_H, p.C, p.m), np.inf, np.float32)
                p.pm_cnt = np.zeros((self.pm_H, p.C, p.m), np.int16)
            self.mid.pm_exit = np.full((self.mid.C, self.mid.m), -1, np.int64)
        # ---- round-7 opt-in (EXPLORATORY): spare-capacity reading. Once per reference period, in a synchronised random round,
        # the members send bursts to every relay; the measured spare rate is s = max(c − y, 0) (a relay that recognises the
        # bursts gives them its whole link: s = c, never more); ρ̂ = ŷ/(s + ŷ) with ŷ the expected load from the public guard
        # weights and references (background traffic is not known to members).
        self.spare_mode = pc.get("reading") == "spare"
        if self.spare_mode:
            self.sp_per = max(1, int(pc["ref_period"]))
            self.rng_sp = rng_for(self.cfg["seed"], "probe", 21)
            self.sp_slot = int(self.rng_sp.integers(0, self.sp_per))
            self.sp_s = getattr(env, "c", env.c0).copy()
            self.sp_N = 0.0
        # ---- final-round opt-in (A6): capacity-anchored utilisation. Expected load ŷ from public data (guard weights ×
        # client load + middle and exit references); capacity ĉ = s + ŷ from committee spare-capacity tests (each relay once
        # per an_period at a random, unannounced, staggered time, under its normal load; error LN(an_err)); hot-relay rule:
        # if the committee's median probe reading exceeds an_hot_q (= w(0.85) on the central curve), ĉ ← min(ĉ, ŷ/0.85) and
        # the relay is retested an_retest rounds later. ρ̂ = ŷ/ĉ replaces the probe reading in the learner; the rest unchanged.
        # MirageFlow: co-resident relays share one machine, a test sees the machine's spare capacity (sum over the cluster).
        # favor_tests (adversary key): the relay prioritises test traffic, so its test reads its true capacity s = c.
        self.anch = pc.get("reading") == "anchored"
        if self.anch:
            self.an_per = max(1, int(pc.get("an_period_rounds", int(round(86400.0 / env.delta)))))
            self.rng_an = rng_for(self.cfg["seed"], "probe", 23)
            self.an_off = self.rng_an.integers(0, self.an_per, env.n)
            self.an_err = float(pc.get("an_err", 0.056))
            self.an_hot = float(pc.get("an_hot_rho", 0.85))
            self.an_hot_q = float(pc["an_hot_q"])
            self.an_retest = int(pc.get("an_retest_rounds", 180))
            self.an_c = None
            self.an_due = np.full(env.n, -1, np.int64)
            self.an_N = 0.0
            self.an_ntests, self.an_nhot = 0, 0
            adv_ = self.cfg["adversary"]
            cn = adv_.get("cluster_n", 10) if adv_["kind"] == "mirageflow" else adv_.get("mirage_n")
            self.an_grp = None
            if cn:
                ia = np.flatnonzero(env.A)
                self.an_grp = np.full(env.n, -1, np.int64)
                self.an_grp[ia] = np.arange(len(ia)) // max(1, int(cn))
            self.an_favt = bool(adv_.get("favor_tests", False))
            # ---- final round, Douceur-style test options (user, 2026-11-29 ~21:30 CT; absent: old behaviour bit for bit).
            # Co-resident relays tested in the SAME slot share their machine: each reads its own share (capacity-proportional).
            # (a) an_group24: relays sharing a /24 are tested in the same slot (scheduled tests and retests: the whole /24).
            #     Only the MirageFlow clusters share a /24 here, under placement (i) (adversary key subnet absent); with
            #     subnet = "spread" no two attacker relays share one. Honest relays' /24s are not in the data; as separate
            #     machines, a shared slot would not change their readings.
            # (b) an_sync: no staggered tests; once per 24 h, at a random round revealed as it starts, every relay is tested in
            #     the same 10-s round by an_sync_k peer testers drawn ∝ consensus weight from the public seed (never itself),
            #     idealised to saturate it; each tester reads the relay's spare capacity under its user load (its whole share
            #     when it prioritises tests) with error LN(an_err); ĉ = median report + ŷ. The window adds the test traffic
            #     (each relay's capacity) as load for that round: the users' 10-s capacity loss. Dishonest testers (adversary
            #     key dishonest_testers: the attacker relays, A) report 3× for accomplices (A) and 0.3× for honest relays.
            #     Hot-relay retests are unchanged but cannot raise ĉ above the last synchronised value. The first test at
            #     round 0 is a synchronised test without window load. an_sync_first: force the first window's round.
            self.an_g24 = bool(pc.get("an_group24", False))
            self.an_sync = bool(pc.get("an_sync", False))
            self.an_sg = None
            if self.an_g24 and self.an_grp is not None and adv_.get("subnet") != "spread":
                self.an_sg = self.an_grp
                ia = np.flatnonzero(self.an_grp >= 0)
                first = {}
                for i in ia:
                    first.setdefault(int(self.an_grp[i]), int(self.an_off[i]))
                self.an_off[ia] = [first[int(g)] for g in self.an_grp[ia]]
            if self.an_sync:
                self.an_sync_k = int(pc.get("an_sync_k", 3))
                self.rng_sync = rng_for(self.cfg["seed"], "probe", 61)
                self.rng_win = rng_for(self.cfg["seed"], "probe", 62)
                f0 = pc.get("an_sync_first")
                self.an_win = int(f0) if f0 is not None else int(self.rng_win.integers(0, self.an_per))
                self.an_capc = None
                self.an_dt = bool(adv_.get("dishonest_testers", False))
                w = np.asarray(env.cw0, float)
                self.an_tw = w / w.sum()
                self.an_sync_stats = dict(windows=0, win_t=[], framed=0, boosted=0, honest_tested=0, acc_tested=0, win_load=0.0)
                # synctest-r (user, 2026-11-29 ~22:20 CT): FlashFlow's reservation rule in the window. Honest relays limit user traffic
                # to r·c (the test gets c − min(y, r·c)); a relay that prioritises tests (favor_tests) drops its users (the test gets
                # its whole share). ĉ = median over testers of (test rate ÷ (1 − r)), no ŷ term. Window load: (1 − r)·c per honest
                # relay, c per test-favouring relay. r = 0: synctest as before.
                self.an_sync_r = float(pc.get("an_sync_r", 0.0))
                self.an_win_dummy = None
                # feasible testing model (user, 2026-11-29 ~22:50 CT; key an_sync_feas): the window has two half-rounds; a random half
                # of relays (public seed, redrawn each window) is tested by the other half, then roles swap. Each testee splits its
                # test traffic over its k testers (drawn from the other half ∝ remaining test capacity, without replacement); a tester
                # delivers at most its own available capacity c − min(y, r·c), shared pro rata among the streams it serves; each
                # tester reports k × its stream's rate (with error LN(an_err)); ĉ = median ÷ (1 − r). Co-resident relays share their
                # machine within each half-round: the cluster's testees in that half split the machine's test capacity (its members'
                # c − min(y, r·c), or the whole machine when they prioritise tests); siblings in the other half are free (their
                # tester traffic is not counted against the machine), so a cluster split across halves claims the machine once per half.
                # Testers are assigned from the public seed in proportion to their remaining test capacity (balanced assignment).
                self.an_sync_feas = bool(pc.get("an_sync_feas", False))
                # synctest-cc (user, 2026-11-29 ~23:10 CT; key an_sync_cc = r): the feasible window without user throttling. Honest
                # relays carry test traffic at the lowest priority (users first): the test reads spare capacity s = c − y and users
                # see no test load; an attacker that prioritises tests drops its users (s up to its whole share, window load c).
                # ĉ = median over the k testers of [s + min(ŷ, r/(1 − r)·s)], ŷ from the public lists (K̂ scale).
                self.an_sync_cc = pc.get("an_sync_cc")
                self.an_thr_hist = []
                if self.an_sync_feas:
                    st_ = self.an_sync_stats
                    st_.update(coref=[], att_chat_over_c=[], tester_short=0, tester_n=0)
            # ---- final-round opt-in (A6s, "anchored, simple"): the committee lowers ĉ when the MEDIAN over members that read u
            # finds u hot by its probe check (reading > w(0.85)) or by its own-traffic check (share of the member's own carried
            # bytes through u ÷ u's list share < an_ot_thr, skipped when the member's expected circuits to u < an_ot_min);
            # ĉ ← min(ĉ, ŷ/r) with r = max(w⁻¹(median q̂), 0.85 / median ratio) clipped to [0.85, an_rmax]; retest at
            # U(an_retest_lo, an_retest_hi) rounds after any lowering
            self.an_simple = bool(pc.get("an_simple", False))
            if self.an_simple:
                self.an_ot_thr = float(pc.get("an_ot_thr", 0.9))
                self.an_ot_min = float(pc.get("an_ot_min", 50.0))
                self.an_rmax = float(pc.get("an_rmax", 5.0))
                self.an_use_probe = bool(pc.get("an_probe_check", True))
                self.an_use_ot = bool(pc.get("an_ot_check", True))
                self.an_rt = (int(pc.get("an_retest_lo", 150)), int(pc.get("an_retest_hi", 210)))
                for p in self.pools:
                    p.ot_b = np.zeros((p.C, p.m)); p.ot_tot = np.zeros(p.C); p.ot_cnt = np.zeros(p.C)
                self.an_frame = None
                fn = int(adv_.get("frame_n", 0))
                if fn:
                    hon = np.flatnonzero(~env.A)
                    self.an_frame = np.sort(rng_for(self.cfg["seed"], "adv", 27).choice(hon, min(fn, len(hon)), replace=False))
                self.an_ots = dict(pairs=0, pairs_flag=0, pairs_flag_notover=0, relay_evals=0, relay_ot_hot=0, relay_ot_fp=0,
                                   relay_hot=0, relay_hot_fp=0, relay_hot_honest=0)
        # ---- final-round opt-in adversary "favor_members": the attacker identifies seated members with rate tpr per period and
        # serves their probes (and their own client traffic) ahead of its queue
        self.fm_on = self.cfg["adversary"]["kind"] == "favor_members"
        if self.fm_on:
            self.rng_fm = rng_for(self.cfg["seed"], "probe", 25)
            for p in self.pools:
                p.fm_id = self.rng_fm.random(p.C) < float(self.cfg["adversary"].get("tpr", 0.5))
        # ---- round-6 opt-in: capacity cap from staggered committee speed tests (absent: old behaviour, bit for bit)
        self.cap_mode = pc.get("cap_mode")
        if self.cap_mode == "speedtest":
            self.cap_theta = float(pc.get("cap_theta", 0.25))
            self.st_period = max(1, int(round(float(pc.get("cap_period_h", 24.0)) * 3600.0 / env.delta)))
            self.st_off = rng_for(self.cfg["seed"], "scheme", 41).integers(0, self.st_period, env.n)
            self.rng_st = rng_for(self.cfg["seed"], "scheme", 42)
            self.st_err = float(pc.get("cap_err", 0.056))
            adv_ = self.cfg["adversary"]
            cn = adv_.get("cluster_n", 10) if adv_["kind"] == "mirageflow" else adv_.get("mirage_n")
            # MirageFlow: a co-resident cluster gives the tested relay the whole shared link; no other lever (a relay
            # cannot send more than its capacity in a test, and recognising the test does not help)
            self.st_infl = np.where(env.A, float(cn), 1.0) if cn else np.ones(env.n)
            self.cap_sync = bool(pc.get("cap_sync", False))
            self.cap_underload = bool(pc.get("cap_underload", False))
            if self.cap_underload:
                # opt-in (A5u): unsynchronised staggered test under the relay's normal load: it reads the spare capacity of the
                # relay's machine (co-resident MirageFlow cluster: the whole cluster's spare) plus the relay's own load
                self.st_infl = np.ones(env.n)
                self.cap_grp = None
                if cn:
                    ia = np.flatnonzero(env.A)
                    self.cap_grp = np.full(env.n, -1, np.int64)
                    self.cap_grp[ia] = np.arange(len(ia)) // max(1, int(cn))
            if self.cap_sync:
                # opt-in (round 7): every relay is tested in the same randomly timed slot of each test period, so a co-resident
                # cluster shares its machine during the test (MirageFlow gives no inflation); a relay that recognises the test
                # still cannot exceed its true capacity. The cap uses exp(mean log) of the last cap_avg_n tests.
                self.st_infl = np.ones(env.n)
                self.st_period = max(1, int(pc.get("cap_period_rounds", self.st_period)))
                self.st_hist = []
                self.st_next = int(self.rng_st.integers(0, self.st_period)) + self.st_period
            self.st_meas = self._speedtest(np.arange(env.n))
            if self.cap_sync:
                self.st_hist.append(np.log(self.st_meas))
            self.st_bww = None
            self._cap_weights()
            self.cap_viol = {p.name: [0, 0, 0.0] for p in self.pools}     # updates with a violation, updates, max ratio
            if pc.get("cap_init_ref", False):
                for p in self.pools:
                    p.ref = normalize(self.st_w[p.name].copy())
                    p.sigma = np.tile(p.ref, (p.C, 1))
                    p.posted = p.sigma
                    p.client = p.sigma
                    p.sampler = StackedSampler(p.client)
                    p.ref_max = p.ref

    def guards_for(self, country, u):
        if self.gw is not None:
            return sample_vector(self.gw, u)
        return super().guards_for(country, u)

    # ---------------------------------------------------------------- publication
    def _byz_on(self):
        """Dishonest choosers steer unless they play bait-and-switch and the switch round has not come yet."""
        adv = self.cfg["adversary"]
        if adv.get("byz_strategy", "persistent") != "bait_switch":
            return True
        return self._t >= int(adv.get("byz_switch_round", 360))

    def _publish(self, p):
        """Posted lists (what witnesses certify) and the lists clients sample from."""
        if p.agg:
            # opt-in "aggregate everywhere": lists are proposals to the committee only; every client samples the
            # reference. No witnesses: a dishonest chooser may propose any list ("extreme", "bait_switch": all weight
            # on accomplices; "persistent": the skewed list projected into its band).
            prop = getattr(p, "prop", None)
            posted = (prop if prop is not None else p.sigma).copy()
            if self._byz_on() and p.byz.any() and len(p.colluder_cols):
                k = int(p.byz.sum())
                sk = np.broadcast_to(p.skewed(), (k, p.m))
                if self.cfg["adversary"].get("byz_strategy", "persistent") == "persistent":
                    th = p.theta if prop is None else float(self.pc["ref_theta_guard" if p is self.mid else "ref_theta_middle"])
                    posted[p.byz] = kl_project_bounds(sk, np.exp(-th) * p.ref, np.broadcast_to(np.exp(th) * p.ref, sk.shape))
                else:
                    posted[p.byz] = sk
                if prop is None:
                    p.sigma[p.byz] = posted[p.byz]
            if prop is not None:
                p.prop = posted
            p.posted = posted
            p.client = np.broadcast_to(p.ref, posted.shape)
            p.sampler = StackedSampler(p.ref[None, :])
            return
        posted = p.sigma.copy()
        client = posted
        if self._byz_on() and p.byz.any() and len(p.colluder_cols):
            sk = np.broadcast_to(p.skewed(), (int(p.byz.sum()), p.m))
            enf = p.byz & ~p.captured
            if enf.any():
                posted[enf] = p.project(sk[: int(enf.sum())], p.ref, p.credit[enf])
            client = posted.copy()
            if p.captured.any():
                k = int(p.captured.sum())
                posted[p.captured] = sk[:k]
                # captured witnesses certify anything; clients still clip each leaf to e^θ π̄
                client[p.captured] = normalize(np.minimum(sk[:k], np.exp(p.theta) * p.ref))
            p.sigma[p.byz] = posted[p.byz]
        p.posted = posted
        p.client = client
        p.sampler = StackedSampler(client)

    # ---------------------------------------------------------------- path selection
    def choose(self, t, m, gl, dry=False):
        u = self.rng.random((2, m.N))
        rg = self.mid.row_of[m.guard]
        mids = self.mid.sample(rg, u[0])
        # exit hop: k points under path rules; the simulator models no path rules, so the first point is used
        rm = self.ex.row_of[mids]
        exits = self.ex.sample(rm, u[1])
        if not dry and self.pc.get("capture_log", False):
            # opt-in: circuits to the accomplices at the middle position, from dishonest and from honest guards
            inA = self.env.A[mids]
            bz = self.mid.byz[rg]
            self._capD = getattr(self, "_capD", 0) + int((inA & bz).sum())
            self._capH = getattr(self, "_capH", 0) + int((inA & ~bz).sum())
        if not dry:
            self.mid.K += np.bincount(rg, minlength=self.mid.C)
            self.ex.K += np.bincount(rm, minlength=self.ex.C)
            self.ml_win += np.bincount(mids, minlength=self.env.n)
        return mids, exits

    # ---------------------------------------------------------------- probes
    def _schedule(self, p):
        """Draw this window's probes: Bernoulli(q(u)) per (honest chooser, relay), random round in window."""
        q = p.probe_q()
        hon = np.flatnonzero(~p.byz & (p.cp_seats > 0)) if self.cp else np.flatnonzero(~p.byz)
        if self.cover_r and self.cp:
            # coverage: every relay is assigned to r seated members (public seed); slot probability max(q'(u), assigned),
            # q' from a reduced budget so the expected probes per member stay about the same. Dishonest members' schedules
            # are drawn too (they may claim the readings they are scheduled for) but send no probes.
            seated = np.flatnonzero(p.cp_seats > 0)
            qe = np.maximum(p.cp_qp[None, :], p.cp_assign[seated].astype(float))
            cnt_all = self.rng_p.binomial(int(self.mom_k or 1), qe)
            p.cp_sched = np.zeros((p.C, p.m), bool)
            p.cp_sched[seated] = cnt_all > 0
            keep = ~p.byz[seated]
            hon = seated[keep]
            cnt = cnt_all[keep]
            q = p.cp_qp
            r, c = np.nonzero(cnt)
            k_ = cnt[r, c]
            r, c = np.repeat(r, k_), np.repeat(c, k_)
            rows = hon[r]
            off = self.rng_p.integers(0, self.w, size=len(rows))
            o = np.argsort(off, kind="stable")
            rows, c, off = rows[o], c[o], off[o]
            bnd = np.searchsorted(off, np.arange(self.w + 1))
            self.sched[p.name] = (rows, c, q[c], bnd)
            p.n_probe += len(rows)
            return
        if self.mom_k is not None:
            # opt-in median-of-means: k independent probe slots per (member, successor), each taken with probability q
            cnt = self.rng_p.binomial(int(self.mom_k), np.broadcast_to(q[None, :], (len(hon), p.m)))
            r, c = np.nonzero(cnt)
            k_ = cnt[r, c]
            r, c = np.repeat(r, k_), np.repeat(c, k_)
        else:
            mask = self.rng_p.random((len(hon), p.m)) < q[None, :]
            r, c = np.nonzero(mask)
        rows = hon[r]
        off = self.rng_p.integers(0, self.w, size=len(rows))
        o = np.argsort(off, kind="stable")
        rows, c, off = rows[o], c[o], off[o]
        bnd = np.searchsorted(off, np.arange(self.w + 1))
        self.sched[p.name] = (rows, c, q[c], bnd)
        p.n_probe += len(rows)

    def dummy_load(self, t, m, mids, exits):
        if self.pc["feedback"] != "probes":
            self.dummy_last = (0.0, 0.0, 0.0)
            return None
        ph = t % self.w
        if ph == 0:
            for p in self.pools:
                self._schedule(p)
        load = np.zeros(self.env.n)
        self.pending = []
        n = 0
        for p in self.pools:
            rows, cols, q, bnd = self.sched[p.name]
            sl = slice(bnd[ph], bnd[ph + 1])
            r, c, qq = rows[sl], cols[sl], q[sl]
            u = p.su[c]
            e = None
            np.add.at(load, u, 1.0)
            if p is self.mid:
                # the probe follows u's own committed list to an exit
                e = self.ex.sample(self.ex.row_of[u], self.rng_p.random(len(u)))
                if self.pathmin:
                    fx = p.pm_exit[r, c]
                    new_ = fx < 0
                    p.pm_exit[r[new_], c[new_]] = e[new_]
                    e = np.where(new_, e, fx)
                np.add.at(load, e, 1.0)
            n += len(r)
            if self.timing == "lifetime" and len(r):
                # the probe circuit is held for a lifetime L ~ U(lo, hi) s and the echo is sent at a uniform point in
                # it; the reading arrives then (in whatever window that is)
                lo, hi = self.pc.get("probe_life_s", (60.0, 600.0))
                L = self.rng_life.uniform(lo, hi, len(r))
                d = np.floor(self.rng_life.random(len(r)) * L / self.env.delta).astype(np.int64)
                for dd in np.unique(d):
                    k = d == dd
                    self.deferred.setdefault(t + int(dd), []).append(
                        (p, r[k], c[k], qq[k], u[k], None if e is None else e[k]))
            else:
                self.pending.append((p, r, c, qq, u, e))
        if self.pc.get("readings") == "self_report":
            # self-reports: the same sampling of (chooser, successor) pairs, but no probe traffic
            self.dummy_last = (0.0, 0.0, 0.0)
            return None
        self.dummy_last = (0.0, float(load.sum()) * self.ps, 0.0)  # probe load = relays crossed × probe_size
        self._dummy_vec = load * self.ps
        if self.anch and self.an_sync and t == self.an_win:
            # the daily synchronised window: every relay saturated by test traffic for this round
            cw_ = np.asarray(self.env.c, float)
            if getattr(self, "an_sync_cc", None) is not None:
                cw_ = np.where(self.env.A & self.an_favt, cw_, 0.0)
            elif self.an_sync_r > 0:
                cw_ = np.where(self.env.A & self.an_favt, cw_, (1.0 - self.an_sync_r) * cw_)
            self.an_win_dummy = cw_
            self.an_sync_stats["win_load"] += float(cw_.sum())
            return load * self.ps + cw_
        return load * self.ps

    def dummy_counts(self):
        return self.dummy_last

    def _readings(self, p, v, u, e, qd, r=None, c=None):
        """Round-trip cost-to-go of a probe from chooser v through u (and exit e), capped at X_max."""
        if self.adv_kind == "favor_new" and self.timing == "lifetime":
            # opt-in: the attacker fast-tracks a fraction f of users' cells; the echo sits at a random point of the
            # probe circuit's life, so it is fast-tracked with probability f, and otherwise waits behind the queue,
            # which (work conservation) is qd/(1-f) for the cells that are not fast-tracked
            f = float(self.cfg["adversary"]["favor_f"])
            A = self.env.A
            def qa(x):
                skip = self.rng_fav.random(len(x)) < f
                return np.where(A[x], np.where(skip, 0.0, qd[x] / (1.0 - f)), qd[x])
            qu = qa(u)
            qe = qa(e) if e is not None else None
        elif self.adv_kind == "favor_probes":
            # opt-in: the attacker recognises probe circuits with true-positive rate tpr (and client circuits with
            # false-positive rate fpr) and serves recognised circuits ahead of its queue; the others wait qd/(1-fpr)
            # (work conservation; client traffic dominates)
            adv = self.cfg["adversary"]
            tpr, fpr = float(adv.get("tpr", 0.8)), float(adv.get("fpr", 0.1))
            A = self.env.A
            def qa(x):
                skip = self.rng_fav.random(len(x)) < tpr
                return np.where(A[x], np.where(skip, 0.0, qd[x] / (1.0 - fpr)), qd[x])
            qu = qa(u)
            qe = qa(e) if e is not None else None
        elif self.adv_kind == "favor_members":
            A = self.env.A
            idn = p.fm_id[r] if r is not None else np.zeros(len(u), bool)
            def qa(x):
                return np.where(A[x] & idn, 0.0, qd[x])
            qu = qa(u)
            qe = qa(e) if e is not None else None
        elif self.pc.get("readings") == "self_report":
            # opt-in reference arm: the same learner fed each relay's self-reported queueing delay instead of a probe;
            # honest relays report the truth, an internal-buffer attacker the delay at its claimed utilisation
            if self.adv_kind == "internal_buffer":
                fake = self.base_s / (1.0 - float(self.cfg["adversary"]["buffer_reading"]))
                qd = np.where(self.env.A, fake, qd)
            qu = qd[u]
            qe = qd[e] if e is not None else None
        else:
            if self.adv_kind == "favor_new":
                # opt-in adversary kind: relays favour new circuits: the first exchange (all a probe measures) skips
                # their queue, while later cells of users' circuits still wait in it (the limitation after the probe
                # theorem). ("internal_buffer" keeps its old meaning here: no effect on readings, since the reply
                # comes from the last relay and a relay cannot acknowledge first and queue later.)
                qd = np.where(self.env.A, 0.0, qd)
            qu = qd[u]
            qe = qd[e] if e is not None else None
        if self.adv_kind == "inflate_baseline":
            # opt-in: the attacker adds D ms to everything through its relays until round 'until', then stops
            adv = self.cfg["adversary"]
            if self._round < int(adv.get("until", 720)):
                D = float(adv.get("D_ms", 50.0)) / 1000.0
                A = self.env.A
                qu = qu + D * A[u]
                if qe is not None:
                    qe = qe + D * A[e]
        if self.pathmin:
            return self._pathmin(p, v, u, e, qu, qe, r, c)
        if self.loss_kind in ("util", "logutil"):
            return self._util_readings(p, v, u, e, qu, qe)
        X = 2.0 * self.rr[v, u] + qu
        if e is not None:
            X = X + 2.0 * self.rr[u, e] + qe
        raw = None
        if self.pc["probe_loss"] == "geo_residual":
            if self.geo_cap and r is not None:
                # opt-in: never subtract more than the smallest raw reading of this (chooser, successor) pair over
                # the last geo_cap_h hours (starts at the prediction)
                keys = r * p.m + c
                if self.gc_mode == "leg" and e is not None:
                    # per leg: the chooser's leg v->u is capped by the smallest reading less the predicted u->e leg,
                    # so the exit that a middle probe happens to take does not enter the cap
                    pe = 2.0 * self.rr_hat[u, e]
                    pred = np.minimum(2.0 * self.rr_hat[v, u], p.gmin[:, keys].min(0)) + pe
                    raw = X - pe
                else:
                    pred = 2.0 * self.rr_hat[v, u] + (2.0 * self.rr_hat[u, e] if e is not None else 0.0)
                    pred = np.minimum(pred, p.gmin[:, keys].min(0))
                    raw = X
                X = X - pred
            else:
                X = X - 2.0 * self.rr_hat[v, u] - (2.0 * self.rr_hat[u, e] if e is not None else 0.0)
            X = np.maximum(X, 0.0)
        A = self.env.A
        kind, adv = self.adv_kind, self.cfg["adversary"]
        ok = np.ones(len(u), bool)           # probes that returned a reading (geo cap only)
        if kind == "drop_fraction":
            phi = adv.get("phi", 0.05)
            drop = A[u] & (self.rng_p.random(len(u)) < phi)
            if e is not None:
                drop |= A[e] & (self.rng_p.random(len(u)) < phi)
            X = np.where(drop, self.X_max, X)
            if raw is not None:
                ok = ~drop
        elif kind == "selective_dos":
            # an adversarial exit kills every circuit whose first hop (the prober) is not adversarial
            last = e if e is not None else u
            X = np.where(A[last] & ~A[v], self.X_max, X)
            if raw is not None:
                ok = ~(A[last] & ~A[v])
        if raw is not None and ok.any():
            # a failed probe has no round trip; the others update this hour's minimum
            keys = (r * p.m + c)[ok]
            np.minimum.at(p.gmin[self.gc_bucket], keys, raw[ok])
        return np.minimum(X, self.X_max)

    def _util_readings(self, p, v, u, e, qu, qe):
        """opt-in loss "util" / "logutil": per probed hop, the geo-corrected queueing residual q̂ gives a utilisation
        estimate ρ̂ = clip(1 − d0/max(q̂, d0), 0, 1) (d0 = base service time × util_d0_mult). "util" returns the sum
        over the remaining hops; "logutil" returns ρ̂ of the chooser's own next hop. Scaled by X_max (the estimator
        divides by it). A failed probe reads ρ̂ = 1 on every hop."""
        d0 = self.base_s * float(self.pc.get("util_d0_mult", 1.0))
        geo = self.pc["probe_loss"] == "geo_residual"
        rh = self._rho_hat
        if geo and not self.geo_correct:
            qhu = qu + 2.0 * self.rr[v, u]
        else:
            qhu = qu + (2.0 * (self.rr[v, u] - self.rr_hat[v, u]) if geo else 0.0)
        ru = rh(qhu)
        re = None
        if e is not None:
            if geo and not self.geo_correct:
                qhe = qe + 2.0 * self.rr[u, e]
            else:
                qhe = qe + (2.0 * (self.rr[u, e] - self.rr_hat[u, e]) if geo else 0.0)
            re = rh(qhe)
        A = self.env.A
        kind, adv = self.adv_kind, self.cfg["adversary"]
        fail = np.zeros(len(u), bool)
        if kind == "drop_fraction":
            phi = adv.get("phi", 0.05)
            fail = A[u] & (self.rng_p.random(len(u)) < phi)
            if e is not None:
                fail |= A[e] & (self.rng_p.random(len(u)) < phi)
        elif kind == "selective_dos":
            last = e if e is not None else u
            fail = A[last] & ~A[v]
        ru = np.where(fail, 1.0, ru)
        if self.loss_kind == "logutil" and self.mom_k is not None:
            # median-of-means: the member averages the raw geo-corrected residuals; ρ̂ is formed from the average
            # (a failed probe counts as a residual of X_max, the cap of a delay reading)
            return np.where(fail, self.X_max, np.maximum(qhu, 0.0)) * self.X_max
        if self.loss_kind == "logutil":
            return ru * self.X_max
        L = ru + (np.where(fail, 1.0, re) if re is not None else 0.0)
        return L * self.X_max

    def _rho_hat(self, qh):
        """Utilisation estimate from a geo-corrected queueing residual: clip(1 − d0/max(q̂, d0), 0, 1). With the opt-in
        rho_over = T (s): a residual above the capped processor-sharing delay d0/(1−ρ_cap) is read as a backlog wait,
        ρ̂ = 1 + (q̂ − d0/(1−ρ_cap))/T, capped at rho_over_cap (4)."""
        d0 = self.base_s * float(self.pc.get("util_d0_mult", 1.0))
        r = np.clip(1.0 - d0 / np.maximum(qh, d0), 0.0, 1.0)
        if self.rho_over is None:
            return r
        dcap = d0 / (1.0 - self.rho_cap)
        over = 1.0 + np.maximum(qh - dcap, 0.0) / float(self.rho_over)
        return np.where(qh > dcap, np.minimum(over, float(self.pc.get("rho_over_cap", 4.0))), r)

    # ---------------------------------------------------------------- committee-only probing (opt-in)
    def _cp_draw(self, p):
        """Draw the committee for the next reference period; its members probe during the period and propose at its end."""
        pc = self.pc
        if p is self.mid:
            wts = (self.gw if self.gw is not None else self.env.wg)[p.ch]
        else:
            wts = self.mid.ref[self.mid.col_of[p.ch]]
        wts = wts / wts.sum()
        if getattr(self, "cp_eligible", False):
            wts = self._eligible(p, wts)
        p.cp_seats = np.bincount(self.rng_c.choice(p.C, size=int(pc["committee_size"]), p=wts), minlength=p.C)
        if getattr(self, "cover_r", None):
            self._cover_draw(p)
        if getattr(self, "mom_group", None):
            # opt-in: seated members (honest and dishonest) are split at random into groups of mom_group
            sel = self.rng_grp.permutation(np.flatnonzero(p.cp_seats > 0))
            p.cp_group = np.full(p.C, -1, np.int64)
            p.cp_group[sel] = np.arange(len(sel)) // int(self.mom_group)

    def _cp_step(self, p, rec):
        """One window of committee-only probing at pool p: members' losses this window are added up; at the end of the
        reference period each member proposes ref·exp(−η·mean loss), projected into the band θ_p around the
        reference, and the seat-weighted median (or trimmed mean) of the proposals is the new reference."""
        pc = self.pc
        C, mm = p.C, p.m
        mem = (p.cp_seats > 0) & ~p.byz
        cnt = p.lcnt.reshape(C, mm)
        X = np.divide(p.lsum.reshape(C, mm), cnt, out=np.full((C, mm), np.nan), where=cnt > 0) / self.X_max
        p.cp_arrived[0] += int((cnt[mem] > 0).sum())
        B = pc.get("cp_budget", 250)
        if self.loss_kind == "logutil":
            if self.mom_group and self.mom_k is not None:
                X = self._group_pool(p, cnt)
            if self.guard_rule == "learn" and self.mom_k is not None:
                if not hasattr(p, "cp_res"):
                    p.cp_res = np.full((C, mm), np.nan)
                p.cp_res = np.where(np.isnan(X), p.cp_res, X * self.X_max)
            if self.mom_k is not None:
                orc = pc.get("oracle_reading")                      # round-7 opt-in diagnostics (R3 oracle ladder)
                if orc == "rho":
                    # (a) the learner is fed the relay's exact mean utilisation over the window (members that read it)
                    v_ = p.rho_sum[p.su] / max(p.nr, 1)
                    X = np.where(np.isnan(X), np.nan, np.clip(v_, 0.02, 1.0)[None, :])
                elif orc == "qdelay":
                    # (b) the exact (noise-free) mean queueing delay over the window, through w⁻¹
                    v_ = p.qd_sum[p.su] / max(p.nr, 1)
                    X = np.where(np.isnan(X), np.nan, np.clip(np.interp(v_, self.w_s, self.w_rho), 0.02, 1.0)[None, :])
                elif self.spare_mode:
                    X = np.where(np.isnan(X), np.nan, np.clip(self._spare_rho(p), 0.02, 1.0)[None, :])
                elif self.anch:
                    X = np.where(np.isnan(X), np.nan, np.clip(self._anch_rho(p, X), 0.02, self.an_rmax if getattr(self, "an_simple", False) else 1.0)[None, :])
                elif self.pathmin and pc.get("logdelay", False):
                    # opt-in loss "logdelay": no inversion; the loss is ln((q̂ + q0)/(q̄ + q0)), q0 = w(0)
                    X = np.where(np.isnan(X), np.nan, np.nan_to_num(X) * self.X_max + float(self.w_s[0]))
                elif self.pathmin:
                    off = float(self.w_s[0]) if self.pc.get("pm_offset", False) else 0.0   # opt-in: add back the low-load floor w(0)
                    X = np.where(np.isnan(X), np.nan, np.clip(np.interp(np.nan_to_num(X) * self.X_max + off, self.w_s, self.w_rho), 0.02, 1.0))
                else:
                    X = np.where(np.isnan(X), np.nan, self._rho_hat(np.nan_to_num(X) * self.X_max))
            p.cp_rho = np.where(np.isnan(X), p.cp_rho, X)
            if pc.get("logdelay", False) and pc.get("oracle_reading") is None and not self.spare_mode and not self.anch:
                rho = p.cp_rho
            else:
                rho = np.clip(p.cp_rho, self.rho_floor, (self.an_rmax if getattr(self, "an_simple", False) else 1.0) if self.rho_over is None
                              else float(self.pc.get("rho_over_cap", 4.0)))
            rbar = np.nansum(rho * p.ref[None, :], 1, keepdims=True) / np.maximum(
                np.sum(np.where(np.isnan(rho), 0.0, p.ref[None, :]), 1, keepdims=True), 1e-300)
            L = np.log(rho / rbar)
        elif B == "all" or pc["feedback"] == "users":
            L = X                                           # plain reading: no importance weighting, no control variate
        else:
            # control variate with the member's own last reading of the relay (or, before it has one, the
            # reference-weighted mean of its readings this window); η·ℓ̂ clipped at −1
            q = p.probe_q()[None, :]
            if not hasattr(p, "cp_base"):
                p.cp_base = np.full((C, mm), np.nan)
            rowm = np.nansum(X * p.ref[None, :], 1, keepdims=True) / np.maximum(
                np.sum(np.where(np.isnan(X), 0.0, p.ref[None, :]), 1, keepdims=True), 1e-300)
            b = np.where(np.isnan(p.cp_base), rowm, p.cp_base)
            L = np.where(np.isnan(X), b, b + (X - b) / q)
            L = np.maximum(L, -1.0 / self.eta)
            hl = pc.get("baseline_halflife")
            if hl is None:
                p.cp_base = np.where(np.isnan(X), p.cp_base, X)
            else:
                # the C8 lever: b = EWMA of the member's past readings, half-life hl windows
                if not hasattr(p, "cp_base_last"):
                    p.cp_base_last = np.full((C, mm), -1, np.int64)
                a = np.where(p.cp_base_last < 0, 1.0, 1.0 - 2.0 ** (-(p.win - p.cp_base_last) / float(hl)))
                upd = ~np.isnan(X)
                p.cp_base = np.where(upd, np.where(np.isnan(p.cp_base), X, (1 - a) * p.cp_base + a * np.nan_to_num(X)), p.cp_base)
                p.cp_base_last = np.where(upd, p.win, p.cp_base_last)
        # relays with no reading yet (late readings under lifetime timing): neutral loss, the row's reference mean
        neutral = np.nansum(L * p.ref[None, :], 1, keepdims=True) / np.maximum(
            np.sum(np.where(np.isnan(L), 0.0, p.ref[None, :]), 1, keepdims=True), 1e-300)
        L = np.where(np.isnan(L), neutral, L)
        p.cp_acc[mem] += L[mem]
        p.cp_nw += 1
        per = max(1, int(pc["ref_period"]) // self.w)
        if (p.win + 1) % per == 0:
            thp = float(pc.get("ref_theta_guard" if p is self.mid else "ref_theta_middle"))
            lo, hi = np.exp(-thp) * p.ref, np.exp(thp) * p.ref
            tilde = normalize(p.ref[None, :] * np.exp(-self.eta * p.cp_acc / max(p.cp_nw, 1)))
            prop = np.broadcast_to(p.ref, (C, mm)).copy()
            prop[mem] = kl_project_bounds(tilde[mem], lo, np.broadcast_to(hi, (int(mem.sum()), mm)))
            byzm = (p.cp_seats > 0) & p.byz
            if self._byz_on() and byzm.any() and len(p.colluder_cols):
                k = int(byzm.sum())
                sk = np.broadcast_to(p.skewed(), (k, mm))
                if self.cfg["adversary"].get("byz_strategy", "persistent") == "persistent":
                    prop[byzm] = kl_project_bounds(sk, lo, np.broadcast_to(hi, sk.shape))
                else:
                    prop[byzm] = sk                         # extreme / bait-and-switch: unprojected
            p.prop = prop
            new, full = self._committee(p, seats=p.cp_seats)
            if self.cover_r:
                new = self._readers_median(p, prop, cnt, thp, rec)
            if self.share_floor and self.cover_r:
                thr_ = int(np.ceil(int(self.cover_r) / 2.0))
                if not hasattr(p, "good_share"):
                    p.good_share = p.ref.copy()
                nr_ = getattr(p, "_nread", np.zeros(mm))
                floor = np.exp(-thp) * p.good_share
                p._floor = floor
                new = np.maximum(new, floor)
                new = new / new.sum()
                p.good_share = np.where(nr_ >= thr_, new, p.good_share)
            if self.ref_clip:
                new = kl_project_bounds(new[None, :], (np.exp(-thp) * p.ref)[None, :], (np.exp(thp) * p.ref)[None, :])[0]
            if self.cap_mode == "speedtest":
                new = self._apply_cap(p, new, rec)
            if self.step_log:
                okr = (p.ref > 0) & (new > 0)
                rec[f"step_{p.name}"] = (float(np.max(np.abs(np.log(new[okr] / p.ref[okr])))), float(np.max(np.abs(new - p.ref))))
            if self.regret_log:
                rec[f"rg_{p.name}"] = (p.ref.astype(np.float32), self._true_loss(p).astype(np.float32))
            if self.readers_log:
                qd_ = p.qd_sum / max(p.nr, 1)
                rec[f"rd_{p.name}"] = (getattr(p, "_nread", np.full(mm, -1)).astype(np.int16), qd_[p.su].astype(np.float32))
            if self.pos_log:
                rec[f"psi_{p.name}"] = self._psi_pair(p, new)
            if self.implied_from is not None and self._round >= self.implied_from:
                self._implied(p, new, thp)
            if pc.get("tv_log", False):
                hon = mem
                mean = prop[hon].mean(0) if hon.any() else p.ref
                rec[f"tv_ref_{p.name}"] = 0.5 * float(np.abs(new - mean).sum())
            if pc.get("drift_log", False) and getattr(self, "_drift", None) is not None:
                dl = self._drift
                rec[f"drift_{p.name}"] = dict(cols=p.drift_cols, nA=p.drift_nA, pibar=p.ref[p.drift_cols].copy(),
                                              pinext=new[p.drift_cols].copy(), d=dl["d"], theta=thp,
                                              hon_seats=dl["hon_seats"], maj_fail=dl["maj_fail"])
                if getattr(p, "_floor", None) is not None:
                    rec[f"drift_{p.name}"]["floor"] = p._floor[p.drift_cols].copy()
                self._drift = None
            p.ref = new
            p.note_ref()
            p.cp_acc[:] = 0.0
            p.cp_nw = 0
            self._cp_draw(p)
        p.win += 1
        p.posted = p.prop if getattr(p, "prop", None) is not None else p.posted
        p.client = np.broadcast_to(p.ref, (C, mm))
        p.sampler = StackedSampler(p.ref[None, :])

    # ---------------------------------------------------------------- feedback
    def observe(self, t, obs, m, mids, exits):
        pc = self.pc
        qd = obs.qdelay
        if self.spare_mode and t % self.sp_per == self.sp_slot:
            y_ = obs.rho * obs.c
            s_ = np.maximum(obs.c - y_, 0.0)
            if self.adv_kind == "favor_probes":
                rec_ = self.env.A & (self.rng_sp.random(self.env.n) < float(self.cfg["adversary"].get("tpr", 0.8)))
                s_ = np.where(rec_, obs.c, s_)
            self.sp_s, self.sp_N = s_, float(m.N)
        if self.spare_mode and t % self.sp_per == self.sp_per - 1:
            self.sp_slot = int(self.rng_sp.integers(0, self.sp_per))
        if self.anch:
            self.an_N = float(m.N) if not pc.get("an_khat") else self._khat(obs)
            if self.an_c is None:
                self.an_c = np.zeros(self.env.n)
                if self.an_sync:
                    self._anch_sync(obs, window=False)
                else:
                    self._anch_test(np.arange(self.env.n), obs, simul=self.an_sg is not None)
            else:
                if self.an_sync:
                    c_ = np.asarray(obs.c, float)
                    if t == self.an_win:
                        dmw = self.an_win_dummy if self.an_win_dummy is not None else 0.0
                        yu = np.maximum(obs.rho * c_ - dmw, 0.0)
                        thr_w = float(np.sum(np.minimum(yu, np.maximum(c_ - dmw, 0.0))))
                        if self.an_thr_hist if hasattr(self, "an_thr_hist") else False:
                            self.an_sync_stats.setdefault("thr_ratio", []).append(thr_w / max(np.mean(self.an_thr_hist), 1e-300))
                    elif hasattr(self, "an_thr_hist"):
                        self.an_thr_hist.append(float(np.sum(np.minimum(obs.rho * c_, c_))))
                        del self.an_thr_hist[:-60]
                    if t == self.an_win:
                        self._anch_sync(obs, window=True)
                        self.an_win = (t // self.an_per + 1) * self.an_per + int(self.rng_win.integers(0, self.an_per))
                    due = np.flatnonzero(self.an_due == t)
                else:
                    due = np.flatnonzero(((t - self.an_off) % self.an_per == 0) | (self.an_due == t))
                if len(due):
                    if self.an_sg is not None:
                        gd = np.unique(self.an_sg[due])
                        gd = gd[gd >= 0]
                        if len(gd):
                            due = np.union1d(due, np.flatnonzero(np.isin(self.an_sg, gd)))
                    self._anch_test(due, obs, simul=self.an_sg is not None)
                    self.an_due[due] = -1
            if self.pc.get("an_relshare") and t >= int(self.pc.get("an_fp_from", 0)):
                if not hasattr(self, "an_rel"):
                    self.an_rel = {p.name: np.zeros(self.env.n) for p in self.pools}
                    self.an_rel_n = 0
                for p in self.pools:
                    self.an_rel[p.name][p.su] += p.ref
                self.an_rel_n += 1
        if self.fm_on and t > 0 and t % int(pc["ref_period"]) == 0:
            for p in self.pools:
                p.fm_id = self.rng_fm.random(p.C) < float(self.cfg["adversary"].get("tpr", 0.5))
        if self.anch and self.an_simple:
            fac = np.minimum(1.0, 1.0 / np.maximum(obs.rho, 1e-9))
            g = m.guard
            fg, fm_, fe = fac[g], fac[mids], fac[exits]
            for p, v, u, others in ((self.mid, g, mids, np.minimum(fg, fe)), (self.ex, mids, exits, np.minimum(fg, fm_))):
                r = p.row_of[v]
                ok = r >= 0
                ok[ok] &= p.cp_seats[r[ok]] > 0
                if not ok.any():
                    continue
                f = np.minimum(others, fac[u])
                if self.fm_on:
                    fav = self.env.A[u] & ok
                    fav[fav] &= p.fm_id[r[fav]]
                    f = np.where(fav, others, f)
                rr = r[ok]
                p.ot_tot += np.bincount(rr, weights=f[ok], minlength=p.C)
                p.ot_cnt += np.bincount(rr, minlength=p.C)
                c = p.col_of[u]
                k2 = ok & (c >= 0)
                p.ot_b += np.bincount(r[k2] * p.m + c[k2], weights=f[k2], minlength=p.C * p.m).reshape(p.C, p.m)
        if self.cap_mode == "speedtest" and t > 0 and self.cap_sync:
            if t == self.st_next:
                self.st_hist.append(np.log(self._speedtest(np.arange(self.env.n))))
                del self.st_hist[:-max(1, int(pc.get("cap_avg_n", 1)))]
                self.st_meas = np.exp(np.mean(self.st_hist, axis=0))
                self._cap_weights()
                self.st_next = (t // self.st_period + 1) * self.st_period + int(self.rng_st.integers(0, self.st_period))
        elif self.cap_mode == "speedtest" and t > 0:
            due = np.flatnonzero((t - self.st_off) % self.st_period == 0)    # staggered re-tests, once per period each
            if len(due):
                self.st_meas[due] = self._speedtest_load(due, obs) if self.cap_underload else self._speedtest(due)
                self._cap_weights()
        for p in self.pools:
            p.qd_sum += qd
            p.rho_sum += obs.rho
            p.nr += 1
        self._round = t
        if self.pathmin:
            h = t // self.pm_R
            if h != self.pm_hour:
                self.pm_hour = h
                self.pm_bucket = b = h % self.pm_H
                for p in self.pools:
                    p.pm_min[b] = np.inf
                    p.pm_cnt[b] = 0
        if self.idle_log:
            self._il_rho += obs.rho
            self._il_n += 1
        if self.load_from is not None and t >= self.load_from:
            L = self._ld
            L["gl"] += self.sim.last_gl
            L["ml"] += np.bincount(mids, minlength=self.env.n)
            L["el"] += np.bincount(exits, minlength=self.env.n)
            L["bg"] += self.env.bg
            if self._dummy_vec is not None:
                L["dummy"] += self._dummy_vec
            L["rho"] += obs.rho
            L["over"] += obs.rho > 1.0
            L["qd"] += qd
            L["c"] += obs.c
            self._ld_n += 1
        if self.pos_log:
            L = self._pl
            L["gl"] += self.sim.last_gl
            L["ml"] += np.bincount(mids, minlength=self.env.n)
            L["el"] += np.bincount(exits, minlength=self.env.n)
            L["bg"] += self.env.bg
            if self._dummy_vec is not None:
                L["dummy"] += self._dummy_vec
            self._pl_n += 1
        if self.geo_cap:
            h = t // self.gc_R
            if h != self.gc_hour:
                # a new hour: its bucket replaces the one from geo_cap_h hours ago
                self.gc_hour = h
                self.gc_bucket = b = h % self.gc_H
                for p in self.pools:
                    p.gmin[b] = np.inf
        if self.att_lat:
            A = self.env.A
            hq = np.concatenate([qd[mids], qd[exits]])
            ha = np.concatenate([A[mids], A[exits]])
            self._al += (hq[ha].sum(), ha.sum(), hq.sum(), len(hq))
        if pc["feedback"] == "probes":
            todo = self.deferred.pop(t, []) if self.timing == "lifetime" else self.pending
            for p, r, c, qq, u, e in todo:
                if not len(r):
                    continue
                X = self._readings(p, p.ch[r], u, e, qd, r, c)
                if self.pathmin:
                    ok = np.isfinite(X)
                    X, r, c = X[ok], r[ok], c[ok]
                keys = r * p.m + c
                if pc.get("estimator", "iw") == "baseline":
                    p.lsum[keys] += X          # raw reading; the estimate is formed at window end
                else:
                    p.lsum[keys] += probe_estimate(X, qq, self.X_max)
                p.lcnt[keys] += 1
        elif pc["feedback"] == "users":
            # opt-in (exploratory): no probes; every user circuit is read like a probe by the relay that chose its
            # next hop (guard -> middle and exit; middle -> exit). Tor has no clean primitive for this today.
            g = m.guard
            for p, v, u, e in ((self.mid, g, mids, exits), (self.ex, mids, exits, None)):
                r = p.row_of[v]
                c = p.col_of[u]
                ok = (r >= 0) & (c >= 0)
                if self.cp:
                    ok &= p.cp_seats[np.maximum(r, 0)] > 0
                if not ok.any():
                    continue
                r, c, vv, uu = r[ok], c[ok], v[ok], u[ok]
                ee = None if e is None else e[ok]
                X = self._readings(p, vv, uu, ee, qd, r, c)
                keys = r * p.m + c
                p.lsum += np.bincount(keys, weights=X, minlength=p.C * p.m)
                p.lcnt += np.bincount(keys, minlength=p.C * p.m)
        elif pc["feedback"] == "real_only_iw":
            # bandit feedback from users' circuits: cost-to-go of the hops they actually took
            g = m.guard
            Xm = 2.0 * (self.rr[g, mids] + self.rr[mids, exits]) + qd[mids] + qd[exits]
            Xe = 2.0 * self.rr[mids, exits] + qd[exits]
            for p, key, X in ((self.mid, self.mid.row_of[g] * self.mid.m + self.mid.col_of[mids], Xm),
                              (self.ex, self.ex.row_of[mids] * self.ex.m + self.ex.col_of[exits], Xe)):
                p.lsum += np.bincount(key, weights=np.minimum(X, self.X_max), minlength=p.C * p.m)
                p.lcnt += np.bincount(key, minlength=p.C * p.m)
        if pc["rtt_log"] and m.N:
            k = min(50, m.N)
            i = self.rng_p.choice(m.N, size=k, replace=False)
            env = self.env
            g = m.guard[i]
            cg = prop_latency_s(env.cl_lat[m.loc[i]], env.cl_lon[m.loc[i]], env.lat[g], env.lon[g],
                                self.sim.infl, self.sim.hop_ms)
            rr = prop_latency_s(env.lat[g], env.lon[g], env.lat[mids[i]], env.lon[mids[i]], self.sim.infl, self.sim.hop_ms) \
                + prop_latency_s(env.lat[mids[i]], env.lon[mids[i]], env.lat[exits[i]], env.lon[exits[i]], self.sim.infl, self.sim.hop_ms)
            self.rtt.append(2.0 * (cg + rr) + qd[g] + qd[mids[i]] + qd[exits[i]])
        if (t + 1) % self.w == 0:
            self._window_end(t, m)

    # ---------------------------------------------------------------- the update (Algorithm 1)
    def _true_q(self, p, qd):
        """True cost-to-go Q_v(u) (s) for every (chooser, relay) at window-average queueing delays."""
        if p is self.ex:
            return 2.0 * self.rr[np.ix_(p.ch, p.su)] + qd[p.su][None, :]
        ex = self.ex
        # expected exit part through each middle u under u's client list
        sig = ex.client  # (n, E) rows indexed by relay id (every relay is an exit-pool chooser)
        tail = (sig * (2.0 * self.rr[np.ix_(ex.ch, ex.su)] + qd[ex.su][None, :])).sum(1)
        tail_u = tail[ex.row_of[p.su]]
        return 2.0 * self.rr[np.ix_(p.ch, p.su)] + qd[p.su][None, :] + tail_u[None, :]

    def _potential(self, gl, c):
        """Position potential Φ (per round): Σ_u ∫ delay + fixed latencies, from expected loads of the lists."""
        env = self.env
        k = gl[self.mid.ch]
        ym = np.zeros(env.n)
        ym[self.mid.su] = k @ self.mid.client
        ye = np.zeros(env.n)
        ye[self.ex.su] = ym[self.ex.ch] @ self.ex.client
        y = gl + ym + ye + env.bg
        # ∫ delay dy with the delay the readings measure: base/(1-ρ) up to the cap, its tangent beyond, plus
        # the backlog wait Δ·(ρ-1)^+ of overloaded relays; fixed part = round-trip propagation (as in the loss)
        rho = y / c
        cap, b = self.rho_cap, self.base_s
        r1 = np.minimum(rho, cap)
        over = np.maximum(rho - cap, 0.0)
        integ = -b * np.log1p(-r1) + b / (1 - cap) * over + b / (1 - cap) ** 2 * over ** 2 / 2 \
            + env.delta * np.maximum(rho - 1.0, 0.0) ** 2 / 2
        cong = float(np.sum(c * integ))
        fixed = 2.0 * float(k @ (self.mid.client * self.rr[np.ix_(self.mid.ch, self.mid.su)]).sum(1)
                            + ym[self.ex.ch] @ (self.ex.client * self.rr[np.ix_(self.ex.ch, self.ex.su)]).sum(1))
        return cong + fixed

    def _eta_max(self, p, rho, c, K):
        """Proposition 5.5 bound 2 X_max/(K D') at current loads; D' = Σ over remaining hops of max dd/dy."""
        w = self.w
        slope = self.base_s / (np.maximum(1.0 - np.minimum(rho, self.rho_cap), 1.0 - self.rho_cap) ** 2 * w * c)
        def hop_max(pool):
            s = slope[pool.su[pool.ref > 0]]
            return float(s.max()) if len(s) else 0.0
        def hop_wavg(pool):
            wts = pool.ref
            return float(np.sum(wts * slope[pool.su]))
        Dp = hop_max(self.mid) + hop_max(self.ex) if p is self.mid else hop_max(self.ex)
        Dw = hop_wavg(self.mid) + hop_wavg(self.ex) if p is self.mid else hop_wavg(self.ex)
        return 2.0 * self.X_max / max(K * Dp, 1e-300), 2.0 * self.X_max / max(K * Dw, 1e-300)

    def _committee(self, p, seats=None):
        pc = self.pc
        # opt-in "ref_theta_guard": the committee takes the median of the guards' proposals (Hedge step projected
        # into a wider band) while clients sample from lists in the θ1 band (θ1 = 0: the reference itself)
        posted = p.prop if getattr(p, "prop", None) is not None else p.posted
        full = median_reference(posted)
        if pc["reference"] == "full_median" or pc["committee_size"] == "all":
            return full, full
        if p is self.mid:
            wts = (self.gw if self.gw is not None else self.env.wg)[p.ch]
        else:
            wts = np.zeros(p.C)
            wts = self.mid.ref[self.mid.col_of[p.ch]]
        if seats is None:
            wts = wts / wts.sum()
            seats = np.bincount(self.rng_c.choice(p.C, size=int(pc["committee_size"]), p=wts), minlength=p.C)
        sel = np.flatnonzero(seats)
        if pc.get("drift_log", False):
            # d(u): smallest value such that honest members holding more than half of ALL seats list u at most
            # max(d, e^{-θ} π̄(u)); nan (and a failure) if honest members hold at most half of the seats
            cols = p.drift_cols
            hon = sel[~p.byz[sel]]
            S = float(seats.sum())
            x = posted[hon][:, cols]
            o = np.argsort(x, axis=0, kind="stable")
            cum = np.cumsum(seats[hon][o], axis=0)
            ok = cum[-1] > S / 2 if len(hon) else np.zeros(len(cols), bool)
            k = np.argmax(cum > S / 2, axis=0) if len(hon) else np.zeros(len(cols), np.int64)
            d = np.where(ok, np.take_along_axis(x, o, 0)[k, np.arange(len(cols))] if len(hon) else np.nan, np.nan)
            self._drift = dict(d=d, maj_fail=float(~ok.any()) if len(cols) else 0.0,
                               hon_seats=float(seats[hon].sum() / S))
        if pc.get("capture_log", False) and p is self.mid and len(p.colluder_cols):
            # Prop. 6.3 quantities: median sum before rescaling, dishonest seat fraction, and the honest members'
            # seat-weighted excess over the current reference on each accomplice
            from ..band import weighted_median_raw
            raw = weighted_median_raw(posted[sel], seats[sel])
            sw = seats / seats.sum()
            hon = ~p.byz
            eA = np.maximum(posted[:, p.colluder_cols] / np.maximum(p.ref[p.colluder_cols], 1e-300) - 1.0, 0.0)
            self._cap_comm = dict(S=float(raw.sum()), byz=float(sw[p.byz].sum()),
                                  ebarA=(sw[hon][:, None] * eA[hon]).sum(0), muA=raw[p.colluder_cols].copy())
        if pc.get("aggregate_rule", "median") == "trimmed_mean":
            from ..band import weighted_trimmed_mean_reference
            return weighted_trimmed_mean_reference(posted[sel], seats[sel], float(pc.get("trim", 0.25))), full
        return weighted_median_reference(posted[sel], seats[sel]), full

    def _window_end(self, t, m):
        pc = self.pc
        env = self.env
        rec = {"t": t}
        self._t = t + 1
        gl = self.sim.last_gl
        c = env.c
        Phi0 = self._potential(gl, c) if pc["stability_log"] else np.nan
        qd = None
        for p in self.pools:
            qd = p.qd_sum / max(p.nr, 1)
            rho = p.rho_sum / max(p.nr, 1)
            C, mm = p.C, p.m
            if self.cp:
                self._cp_step(p, rec)
                K = float(p.K.sum())
                rec[f"K_{p.name}"] = K
                rec[f"probes_per_chooser_{p.name}"] = p.n_probe / max(int((~p.byz).sum()), 1)
                rec[f"probes_per_member_{p.name}"] = p.n_probe / max(int(((p.cp_seats > 0) & ~p.byz).sum()), 1)
                p.cp_arrived[1] += p.n_probe
                rec[f"cp_arrived_{p.name}"] = p.cp_arrived[0] / max(p.cp_arrived[1], 1)
                if len(p.colluder_cols):
                    rec[f"KD_{p.name}"] = float(p.K[p.byz].sum())
                    rec[f"refA_{p.name}"] = p.ref[p.colluder_cols].copy()
                if p is self.mid:
                    rec["kl_guard"] = np.zeros(int((~p.byz).sum()))   # clients sample the reference itself
                if p is self.mid and pc.get("capture_log", False):
                    rec["capD_mid"], rec["capH_mid"] = getattr(self, "_capD", 0), getattr(self, "_capH", 0)
                    cc = getattr(self, "_cap_comm", None)
                    if cc is not None:
                        rec.update({f"comm_{k}_mid": v for k, v in cc.items()})
                        self._cap_comm = None
                    self._capD = self._capH = 0
                p._reset()
                continue
            # ---- loss estimates
            if self.loss_kind == "logutil":
                # opt-in "logutil" for per-chooser lists: keep each chooser's last ρ̂ of every successor (neutral until
                # first read); loss ln(ρ̂/ρ̄), ρ̄ the reference-weighted mean, ρ̂ clipped to [0.02, 1]; the update below is
                # one step from the reference (not cumulative Hedge)
                cnt = p.lcnt.reshape(C, mm)
                Xr = np.divide(p.lsum.reshape(C, mm), cnt, out=np.full((C, mm), np.nan), where=cnt > 0) / self.X_max
                if not hasattr(p, "rho_last"):
                    p.rho_last = np.full((C, mm), np.nan)
                p.rho_last = np.where(np.isnan(Xr), p.rho_last, Xr)
                rho_ = np.clip(p.rho_last, 0.02, 1.0)
                wref = np.where(np.isnan(rho_), 0.0, p.ref[None, :])
                rbar = np.nansum(rho_ * p.ref[None, :], 1, keepdims=True) / np.maximum(wref.sum(1, keepdims=True), 1e-300)
                lhat = np.log(np.where(np.isnan(rho_), rbar, rho_) / rbar)
            elif pc["feedback"] == "probes" and pc.get("estimator", "iw") == "baseline":
                # control variate: ℓ̂ = [b + 1{probed}(X − b)/q]/X_max, still unbiased given the past; ηℓ̂ clipped at −1
                probed = p.lcnt.reshape(C, mm) > 0
                Xr = p.lsum.reshape(C, mm)
                if self.timing == "lifetime":
                    # delayed readings: a pair can receive more than one reading in a window; use their mean
                    Xr = Xr / np.maximum(p.lcnt.reshape(C, mm), 1.0)
                q = p.probe_q()[None, :]
                raw = (p.base + np.where(probed, (Xr - p.base) / q, 0.0)) / self.X_max
                lo_clip = -1.0 / self.eta
                clipped = raw < lo_clip
                p.n_clip += int(clipped[~p.byz].sum()); p.n_est += int((~p.byz).sum() * mm)
                rec[f"clip_frac_{p.name}"] = float(clipped[~p.byz].mean())
                lhat = np.maximum(raw, lo_clip)
                hl = pc.get("baseline_halflife")
                if hl is not None:
                    # opt-in: b = EWMA of the chooser's past readings with a half-life of hl windows (time-based; the
                    # first reading of a pair sets b)
                    if not hasattr(p, "base_last"):
                        p.base_last = np.full((C, mm), -1, np.int64)
                    dt = p.win - p.base_last
                    a = np.where(p.base_last < 0, 1.0, 1.0 - 2.0 ** (-dt / float(hl)))
                    p.base = np.where(probed, (1 - a) * p.base + a * Xr, p.base)
                    p.base_last = np.where(probed, p.win, p.base_last)
                else:
                    a = pc.get("baseline_alpha", 1.0)
                    p.base = np.where(probed, (1 - a) * p.base + a * Xr, p.base)
                p.lsum = lhat.ravel().copy()   # so the accuracy log below sees ℓ̂
            elif pc["feedback"] == "probes":
                lhat = p.lsum.reshape(C, mm)
            elif pc["feedback"] == "exact":
                # diagnostic ceiling: every chooser sees the true cost-to-go of every successor (no probes)
                lhat = np.minimum(self._true_q(p, qd), self.X_max) / self.X_max
            else:
                cnt = p.lcnt.reshape(C, mm)
                avg = np.divide(p.lsum.reshape(C, mm), cnt, out=np.zeros((C, mm)), where=cnt > 0)
                o = np.maximum(1.0 - (1.0 - p.client) ** p.K[:, None], pc["iw_omin"])
                lhat = np.where(cnt > 0, avg / (self.X_max * o), 0.0)
            # ---- reading error / theory logs against the true cost-to-go
            if pc["theory_log"] or pc["accuracy_log"]:
                Q = self._true_q(p, qd)
                hon = ~p.byz
                if pc["feedback"] == "probes":
                    q = p.probe_q()
                    probed = p.lcnt.reshape(C, mm) > 0
                    X = lhat * self.X_max * q[None, :]
                    rec[f"read_mae_{p.name}"] = float(np.abs(X - np.minimum(Q, self.X_max))[probed & hon[:, None]].mean()) if probed.any() else np.nan
                    rec[f"est_mae_{p.name}"] = float(np.abs(lhat * self.X_max - np.minimum(Q, self.X_max))[hon].mean())
                    rec[f"Q_mean_{p.name}"] = float(np.minimum(Q, self.X_max)[hon].mean())
                rows = self.track_rows[p.name]
                if rows is not None:
                    lo, hi = p.bounds(p.ref, p.credit[rows])
                    self.track[p.name].append(dict(sigma=p.client[rows].copy(), loss=np.minimum(Q[rows], self.X_max) / self.X_max,
                                                   lhat=lhat[rows].copy(), lo=np.broadcast_to(lo, hi.shape).copy(), hi=hi.copy()))
            # ---- Hedge step
            prev = np.broadcast_to(p.ref, p.sigma.shape) if self.loss_kind == "logutil" else p.sigma
            lw = np.log(np.maximum(prev, 1e-300)) - self.eta * lhat
            lw -= lw.max(1, keepdims=True)
            tilde = normalize(np.exp(lw) * (prev > 0))
            # ---- budget
            p.credit, e = budget_step(p.sigma, p.ref, p.credit, pc["budget_gamma"], pc["budget_Gamma"])
            # ---- reference (committee of current certified lists)
            per = max(1, int(pc["ref_period"]) // self.w)
            stalled = pc["stall_start"] is not None and pc["stall_start"] <= t < pc["stall_start"] + pc["stall_windows"] * self.w
            if (p.win + 1) % per == 0 and not stalled and pc["band"]:
                new, full = self._committee(p)
                sup = full > 0
                rec[f"comm_l1_{p.name}"] = float(np.abs(new - full).sum())
                rec[f"comm_relerr_{p.name}"] = float(np.median(np.abs(new[sup] - full[sup]) / full[sup]))
                if pc.get("tv_log", False):
                    # TV distance between the committee median and the traffic-weighted mean of the honest lists
                    lists = p.prop if getattr(p, "prop", None) is not None else p.posted
                    hon = ~p.byz
                    wt = p.K[hon] if p.K[hon].sum() > 0 else np.ones(int(hon.sum()))
                    mean = (wt[:, None] * lists[hon]).sum(0) / wt.sum()
                    rec[f"tv_ref_{p.name}"] = 0.5 * float(np.abs(new - mean).sum())
                if pc.get("drift_log", False) and getattr(self, "_drift", None) is not None:
                    dl = self._drift
                    thp_ = pc.get("ref_theta_guard") if p is self.mid else pc.get("ref_theta_middle")
                    th_ = float(thp_) if (thp_ is not None and getattr(p, "prop", None) is not None) else float(p.theta)
                    rec[f"drift_{p.name}"] = dict(cols=p.drift_cols, nA=p.drift_nA, pibar=p.ref[p.drift_cols].copy(),
                                                  pinext=new[p.drift_cols].copy(), d=dl["d"], theta=th_,
                                                  hon_seats=dl["hon_seats"], maj_fail=dl["maj_fail"])
                    self._drift = None
                p.ref = new
                p.note_ref()
            p.win += 1
            # ---- projection onto the box
            p.sigma = p.project(tilde, p.ref, p.credit)
            thp = pc.get("ref_theta_guard") if p is self.mid else pc.get("ref_theta_middle")
            if thp is not None:
                # opt-in: the committee takes the median of Hedge proposals projected into a band thp around the
                # reference (ref_theta_guard at guards, ref_theta_middle at middles)
                thp = float(thp)
                lo_p = np.exp(-thp) * p.ref
                hi_p = budget_upper(p.ref[None, :], p.credit, thp, pc["budget_gamma"]) if pc["budget"] else \
                    np.broadcast_to(np.exp(thp) * p.ref, p.credit.shape)
                prop = kl_project_bounds(tilde, lo_p, hi_p)
                if self._byz_on() and p.byz.any() and len(p.colluder_cols):
                    k = int(p.byz.sum())
                    prop[p.byz] = kl_project_bounds(np.broadcast_to(p.skewed(), (k, p.m)), lo_p, hi_p[p.byz])
                p.prop = prop
            self._publish(p)
            # ---- logs
            K = float(p.K.sum())
            em, ew = self._eta_max(p, rho, c, K)
            rec[f"eta_max_{p.name}"] = em
            rec[f"eta_max_wavg_{p.name}"] = ew
            rec[f"K_{p.name}"] = K
            rec[f"probes_per_chooser_{p.name}"] = p.n_probe / max(int((~p.byz).sum()), 1)
            if len(p.colluder_cols):
                rec[f"KD_{p.name}"] = float(p.K[p.byz].sum())
                rec[f"refA_{p.name}"] = p.ref[p.colluder_cols].copy()
            if p is self.mid:
                hon = ~p.byz
                ref = p.ref
                sup = ref > 0
                s = p.client[hon][:, sup]
                kl = np.sum(np.where(s > 0, s * np.log(np.maximum(s, 1e-300) / ref[sup]), 0.0), 1)
                rec["kl_guard"] = kl
                if pc.get("capture_log", False):
                    rec["capD_mid"], rec["capH_mid"] = getattr(self, "_capD", 0), getattr(self, "_capH", 0)
                    cc = getattr(self, "_cap_comm", None)
                    if cc is not None:
                        rec.update({f"comm_{k}_mid": v for k, v in cc.items()})
                        self._cap_comm = None
                    self._capD = self._capH = 0
                rec["excess_e_mean_mid"] = float(e[hon].mean())
            p._reset()
        if self.guard_rule is not None:
            self._guard_step(t, rec)
        if self.idle_log and (t + 1) % int(round(3600.0 / env.delta)) == 0:
            R = getattr(self.mid, "cp_rho", None)
            med = np.full(env.n, np.nan)
            if R is not None:
                import warnings
                with warnings.catch_warnings():
                    warnings.simplefilter("ignore")
                    med[self.mid.su] = np.nanmedian(R, axis=0)
            rec["idle_h"] = ((self._il_rho / max(self._il_n, 1)).astype(np.float32), med.astype(np.float32))
            self._il_rho[:] = 0.0
            self._il_n = 0
        if self.pos_log:
            rec.update(self._pos_rec())
        if self.gavg and t >= self.ref_avg_from:
            self._gavg_step()
        if self.ref_avg is not None and t >= self.ref_avg_from:
            self.ref_avg += self._mid_ref_full()
            self.n_ref_avg += 1
        if self.att_lat:
            a = self._al
            rec["userlat_A"] = a[0] / a[1] if a[1] else np.nan
            rec["userlat_all"] = a[2] / a[3] if a[3] else np.nan
            self._al = np.zeros(4)
        if pc["stability_log"]:
            rec["dPhi"] = self._potential(gl, c) - Phi0
            rec["Phi"] = Phi0
        if pc.get("list_log", False):
            self.lists_mid.append(self.mid.client.astype(np.float32))
        self.sel_mid.append(self.ml_win.copy())
        self.ml_win[:] = 0
        if pc["theory_log"] and (len(self.wlog) % 6 == 0):
            self.snap.append(dict(t=t, sig_mid=self.mid.client.copy(), sig_ex=self.ex.client.copy(), gl=gl.copy(),
                                  qd=qd.copy(), ref_mid=self.mid.ref.copy(), ref_ex=self.ex.ref.copy()))
        self.wlog.append(rec)

    def _mid_ref_full(self):
        v = np.zeros(self.env.n)
        v[self.mid.su] = self.mid.ref
        return v

    def final_stats(self):
        if self.ref_avg is not None and self.wlog:
            self.wlog[-1]["ref_mid_avg"] = (self.ref_avg / max(self.n_ref_avg, 1)).astype(np.float64)
        out = {"wlog": self.wlog, "sel_mid": np.array(self.sel_mid), "n_choosers": self.mid.C + self.ex.C,
               "C_mid": self.mid.C, "C_exit": self.ex.C, "su_mid": self.mid.su, "su_exit": self.ex.su,
               "eta": self.eta, "track": self.track, "snap": self.snap,
               "lists_mid": np.array(self.lists_mid) if self.lists_mid else None, "guards": self.mid.ch,
               "rtt": np.concatenate(self.rtt) if self.rtt else np.array([])}
        for p in self.pools:
            out[f"ref_{p.name}"] = p.ref
            out[f"sigma_{p.name}"] = p.client
            out[f"byz_{p.name}"] = p.byz
            out[f"colluders_{p.name}"] = p.su[p.colluder_cols]
        out["rr_ch_mid"] = None
        if self.gavg and self.wlog:
            n = max(self.n_gavg, 1)
            self.wlog[-1]["g1_avg"] = self.g1_acc / n
            self.wlog[-1]["g2_avg"] = self.g2_acc / n
        if self.implied_from is not None and self.wlog:
            for p in self.pools:
                if hasattr(p, "imp"):
                    self.wlog[-1][f"implied_{p.name}"] = {k: v.copy() for k, v in p.imp.items()}
        if self.load_from is not None and self.wlog:
            # stored in the last window record (slimmed pickles keep only the window log)
            n = max(self._ld_n, 1)
            ld = {k: v / n for k, v in self._ld.items()}
            ld["gw"] = None if self.gw is None else self.gw.copy()
            ld["wg"] = self.env.wg.copy()
            ld["ref_mid"] = self._mid_ref_full()
            self.wlog[-1]["load_log"] = ld
        if self.anch:
            out["anch_tests"] = int(self.an_ntests)
            out["anch_hot"] = int(self.an_nhot)
            if getattr(self, "an_simple", False):
                out["anch_ots"] = dict(self.an_ots)
            if getattr(self, "an_sync", False):
                out["anch_sync"] = dict(self.an_sync_stats)
            if hasattr(self, "an_rel"):
                out["anch_rel"] = {k_: v_ / max(self.an_rel_n, 1) for k_, v_ in self.an_rel.items()}
                out["anch_rel"]["A"] = np.asarray(self.env.A, bool).copy()
                out["anch_rel"]["c0"] = np.asarray(self.env.c0, float).copy()
        return out

    def _group_pool(self, p, cnt):
        """Grouped median-of-means: each group pools its members' raw residual readings per relay (sum / count); every honest
        member of the group then uses the pooled value. A dishonest member injects fake readings into its group's pool
        (k per relay: residual 0 on the accomplices, X_max elsewhere) while the dishonest side steers."""
        C, mm = p.C, p.m
        S = p.lsum.reshape(C, mm).copy()
        N = cnt.astype(float).copy()
        if self._byz_on() and len(p.colluder_cols):
            bz = p.byz & (p.cp_group >= 0)
            if bz.any():
                fake = np.full(mm, self.X_max * self.X_max)
                fake[p.colluder_cols] = 0.0
                k = float(self.mom_k)
                S[bz] = fake[None, :] * k
                N[bz] = k
        g = p.cp_group
        out = np.full((C, mm), np.nan)
        ok = g >= 0
        if ok.any():
            G = int(g[ok].max()) + 1
            GS = np.zeros((G, mm)); GN = np.zeros((G, mm))
            np.add.at(GS, g[ok], S[ok]); np.add.at(GN, g[ok], N[ok])
            pooled = np.divide(GS, GN, out=np.full((G, mm), np.nan), where=GN > 0) / self.X_max
            out[ok] = pooled[g[ok]]
        return out

    # ---------------------------------------------------------------- round-5 reading (opt-in)
    def _spare_rho(self, p):
        env = self.env
        gw = self.gw if self.gw is not None else env.wg
        g = gw / max(gw.sum(), 1e-300)
        mid = self._mid_ref_full()
        ex = np.zeros(env.n); ex[self.ex.su] = self.ex.ref
        yh = self.sp_N * (g + mid + ex)
        rh = yh / np.maximum(self.sp_s + yh, 1e-300)
        return rh[p.su]

    def _khat(self, obs):
        """Opt-in (amendment 1): K̂ = seat-weighted median over seated members of (member's own carried bytes ÷ its share in the
        public lists, guard + middle + exit)."""
        env = self.env
        gw = self.gw if self.gw is not None else env.wg
        sh = gw / max(gw.sum(), 1e-300) + self._mid_ref_full()
        ex = np.zeros(env.n); ex[self.ex.su] = self.ex.ref
        sh = sh + ex
        rel, wt = [], []
        for p in self.pools:
            rows = np.flatnonzero(p.cp_seats > 0)
            rel.append(np.asarray(p.ch)[rows]); wt.append(p.cp_seats[rows].astype(float))
        rel, wt = np.concatenate(rel), np.concatenate(wt)
        carried = np.minimum(obs.rho, 1.0) * np.asarray(obs.c, float)
        ok = sh[rel] > 0
        if not ok.any():
            return float(getattr(self, "an_N", 0.0))
        v, w = carried[rel[ok]] / sh[rel[ok]], wt[ok]
        o = np.argsort(v)
        cw = np.cumsum(w[o])
        return float(v[o][np.searchsorted(cw, 0.5 * cw[-1])])

    def _anch_yhat(self):
        env = self.env
        gw = self.gw if self.gw is not None else env.wg
        g = gw / max(gw.sum(), 1e-300)
        ex = np.zeros(env.n); ex[self.ex.su] = self.ex.ref
        return self.an_N * (g + self._mid_ref_full() + ex)

    def _anch_read(self, idx, obs, simul=False, window=False):
        """Raw spare-capacity reading of relays idx under their current load (no error). simul: the relays in idx are tested in
        the same slot, so co-resident ones share their machine (capacity-proportional). window: this round carries the
        synchronised test load (each relay's capacity), which the reading excludes."""
        c = np.asarray(obs.c, float)
        y_ = obs.rho * c - ((c if getattr(self, "an_win_dummy", None) is None else self.an_win_dummy) if window else 0.0)
        sp = np.maximum(c - y_, 0.0)
        s = sp[idx].copy()
        cc = c[idx].copy()
        if self.an_grp is not None:
            g = self.an_grp[idx]
            k = g >= 0
            if k.any():
                ga = self.an_grp >= 0
                gs = np.bincount(self.an_grp[ga], weights=sp[ga])
                gc = np.bincount(self.an_grp[ga], weights=c[ga])
                if simul:
                    ct = np.bincount(g[k], weights=c[idx][k], minlength=len(gs))
                    fr = c[idx][k] / np.maximum(ct[g[k]], 1e-300)
                    s[k] = gs[g[k]] * fr
                    cc[k] = gc[g[k]] * fr
                else:
                    s[k] = gs[g[k]]
                    cc[k] = gc[g[k]]
        if self.an_favt:
            s = np.where(self.env.A[idx], cc, s)
        return s

    def _anch_test(self, idx, obs, simul=False):
        """Spare-capacity test of relays idx under their current load: ĉ = s + ŷ."""
        s = self._anch_read(idx, obs, simul=simul)
        s = s * np.exp(self.rng_an.normal(0.0, self.an_err, len(idx)))
        self.an_c[idx] = s + self._anch_yhat()[idx]
        if getattr(self, "an_sync", False) and self.an_capc is not None:
            self.an_c[idx] = np.minimum(self.an_c[idx], self.an_capc[idx])
        self.an_ntests += len(idx)

    def _anch_read_r(self, obs, window, r_):
        """synctest-r test rate of every relay in the synchronised window: c − min(y_user, r·c); co-resident relays share their
        machine's test rate (capacity-proportional, all tested at once); a test-favouring attacker relay gets its whole share."""
        c = np.asarray(obs.c, float)
        dm = (c if self.an_win_dummy is None else self.an_win_dummy) if window else 0.0
        y_ = np.maximum(obs.rho * c - dm, 0.0)
        tr = c - np.minimum(y_, r_ * c)
        cc = c.copy()
        if self.an_grp is not None:
            ga = self.an_grp >= 0
            if ga.any():
                g = self.an_grp[ga]
                gt = np.bincount(g, weights=tr[ga])
                gc = np.bincount(g, weights=c[ga])
                fr = c[ga] / np.maximum(gc[g], 1e-300)
                tr[ga] = gt[g] * fr
                cc[ga] = gc[g] * fr
        if self.an_favt:
            tr = np.where(self.env.A, cc, tr)
        return tr

    def _anch_sync_feas(self, obs, window, r_):
        """Feasible synchronised window (two half-rounds, k testers from the other half, tester capacity binds)."""
        env = self.env
        n = env.n
        A = env.A
        k = self.an_sync_k
        st = self.an_sync_stats
        c = np.asarray(obs.c, float)
        dm = (c if self.an_win_dummy is None else self.an_win_dummy) if window else 0.0
        y_ = np.maximum(obs.rho * c - dm, 0.0)
        cc_r = getattr(self, "an_sync_cc", None)
        if cc_r is not None:
            avail = np.maximum(c - y_, 0.0)                  # synctest-cc: lowest-priority test reads the spare capacity
        else:
            avail = c - np.minimum(y_, r_ * c)               # honest available test capacity (users limited to r·c)
        fav = A & bool(self.an_favt)
        half = self.rng_sync.random(n) < 0.5                 # public seed, redrawn each window
        w = self.an_tw
        est = np.full((n, k), np.nan)
        for h in (True, False):
            te = np.flatnonzero(half == h)
            tr = np.flatnonzero(half != h)
            if len(te) == 0 or len(tr) < k:
                continue
            d = np.where(fav, c, avail).copy()
            if self.an_grp is not None:
                ga = self.an_grp >= 0
                gid = self.an_grp[ga]
                ng = int(gid.max()) + 1
                Mcap = np.bincount(gid, weights=np.where(fav[ga], c[ga], avail[ga]), minlength=ng)   # machine test capacity
                inte = np.zeros(n, bool)
                inte[te] = True
                gte = ga & inte
                cte = np.bincount(self.an_grp[gte], weights=c[gte], minlength=ng)           # testees' capacity this half
                Ctot = np.bincount(gid, weights=c[ga], minlength=ng)
                d[gte] = Mcap[self.an_grp[gte]] * c[gte] / np.maximum(cte[self.an_grp[gte]], 1e-300)
                for g_ in np.flatnonzero(cte > 0):
                    st["coref"].append(float(Ctot[g_] / cte[g_]))
            # balanced assignment from the public seed: each testee's k streams (d/k each) go to distinct testers drawn in proportion
            # to their remaining test capacity; a tester delivers min(stream, what it has left), so testers run short only when the
            # half's demand exceeds its testers' capacity
            rem = np.zeros(n)
            rem[tr] = avail[tr]
            T_ = np.empty((len(te), k), np.int64)
            fr = np.ones((len(te), k))
            short = np.zeros(n, bool)
            for i in self.rng_sync.permutation(len(te)):
                u = te[i]
                q = d[u] / k
                pr = rem[tr] + 1e-12 * w[tr]
                sel = tr[self.rng_sync.choice(len(tr), k, replace=False, p=pr / pr.sum())]
                dl = np.minimum(q, rem[sel])
                short[sel[dl < q * (1 - 1e-9)]] = True
                rem[sel] -= dl
                T_[i] = sel
                fr[i] = dl / max(q, 1e-300)
            st["tester_short"] += int(short.sum())
            st["tester_n"] += int(len(np.unique(T_)))
            e = d[te][:, None] * fr * np.exp(self.rng_an.normal(0.0, self.an_err, (len(te), k)))
            if self.an_dt:
                bad = A[T_]
                e = np.where(bad, np.where(A[te], 3.0, 0.3)[:, None] * d[te][:, None], e)
                maj = 2 * bad.sum(1) > k
                st["framed"] += int((maj & ~A[te]).sum())
                st["boosted"] += int((maj & A[te]).sum())
                st["honest_tested"] += int((~A[te]).sum())
                st["acc_tested"] += int(A[te].sum())
            est[te] = e
        if cc_r is not None:
            yh = self._anch_yhat()
            rr_ = float(cc_r)
            per = est + np.minimum(yh[:, None], rr_ / (1.0 - rr_) * est)
            self.an_c[:] = np.maximum(np.nanmedian(per, axis=1), 1e-9)
        else:
            self.an_c[:] = np.maximum(np.nanmedian(est, axis=1) / (1.0 - r_), 1e-9)
        if A.any():
            st["att_chat_over_c"].append([float(np.median(self.an_c[A] / c[A])), float(np.max(self.an_c[A] / c[A]))])
        self.an_capc = self.an_c.copy()
        self.an_ntests += n
        if window:
            st["windows"] += 1
            st["win_t"].append(int(obs.t))

    def _anch_sync(self, obs, window):
        """(b) an_sync: every relay tested in the same round by an_sync_k peer testers; ĉ = median report + ŷ."""
        n = self.env.n
        idx = np.arange(n)
        r_ = self.an_sync_r
        if getattr(self, "an_sync_feas", False):
            return self._anch_sync_feas(obs, window, r_)
        if r_ > 0:
            s = self._anch_read_r(obs, window, r_)
        else:
            s = self._anch_read(idx, obs, simul=True, window=window)
        k = self.an_sync_k
        T = self.rng_sync.choice(n, size=(n, k), p=self.an_tw)
        same = T == idx[:, None]
        while same.any():
            T[same] = self.rng_sync.choice(n, size=int(same.sum()), p=self.an_tw)
            same = T == idx[:, None]
        rep = s[:, None] * np.exp(self.rng_an.normal(0.0, self.an_err, (n, k)))
        st = self.an_sync_stats
        if self.an_dt:
            A = self.env.A
            bad = A[T]
            rep = np.where(bad, np.where(A, 3.0, 0.3)[:, None] * s[:, None], rep)
            maj = 2 * bad.sum(1) > k
            st["framed"] += int((maj & ~A).sum())
            st["boosted"] += int((maj & A).sum())
            st["honest_tested"] += int((~A).sum())
            st["acc_tested"] += int(A.sum())
        if r_ > 0:
            self.an_c[:] = np.maximum(np.median(rep, axis=1) / (1.0 - r_), 1e-9)
        else:
            self.an_c[:] = np.median(rep, axis=1) + self._anch_yhat()
        self.an_capc = self.an_c.copy()
        self.an_ntests += n
        if window:
            st["windows"] += 1
            st["win_t"].append(int(obs.t))

    def _anch_rho(self, p, X):
        """ρ̂ = ŷ/ĉ for the pool's successors, after the hot-relay rule on the committee's median probe reading."""
        import warnings
        if getattr(self, "an_simple", False):
            return self._anch_simple(p, X)
        q = np.where(np.isnan(X), np.nan, X * self.X_max)
        rows = p.cp_seats > 0
        with warnings.catch_warnings():
            warnings.simplefilter("ignore", category=RuntimeWarning)
            med = np.nanmedian(q[rows], axis=0) if rows.any() else np.full(p.m, np.nan)
        yh = self._anch_yhat()
        hot = np.isfinite(med) & (med > self.an_hot_q)
        md = self.pc.get("an_mdec")
        if hot.any():
            u = p.su[hot]
            if md:
                # opt-in (A6b fix b): multiplicative decrease while hot, once per period per relay; the 30-min retest is
                # scheduled only in the first hot period; ĉ rises only through a test
                if not hasattr(self, "an_lasthot"):
                    self.an_lasthot = np.full(self.env.n, -10 ** 9, np.int64)
                rp = int(self.pc.get("ref_period", 15))
                already = self.an_lasthot[u] == self._round
                first = self.an_lasthot[u] < self._round - rp
                dec = u[~already]
                self.an_c[dec] = self.an_c[dec] * np.exp(-float(md))
                self.an_due[u[first & ~already]] = self._round + self.an_retest
                self.an_lasthot[u] = self._round
            else:
                self.an_c[u] = np.minimum(self.an_c[u], yh[u] / self.an_hot)
                self.an_due[u] = self._round + self.an_retest
            self.an_nhot += int(hot.sum())
        rh = yh[p.su] / np.maximum(self.an_c[p.su], 1e-300)
        if self.pc.get("an_gate"):
            # opt-in (A6b fix a): for a hot relay this period, ρ̂ = max(ŷ/ĉ, w⁻¹(committee median reading))
            inv = np.clip(np.interp(np.nan_to_num(med), self.w_s, self.w_rho), 0.02, 1.0)
            rh = np.where(hot, np.maximum(rh, inv), rh)
        return rh

    def _anch_simple(self, p, X):
        """A6s: committee lowers ĉ when the median over the members that read u finds u hot by its probe check or its
        own-traffic check; ρ̂ = ŷ/ĉ."""
        import warnings
        env = self.env
        q = np.where(np.isnan(X), np.nan, X * self.X_max)
        rows = (p.cp_seats > 0)
        ref = np.maximum(p.ref, 1e-300)
        W = int(self.pc.get("an_ot_win", 1))
        if W > 1:
            # opt-in (amendment 2): own-traffic over the last W periods
            if not hasattr(p, "ot_hist"):
                p.ot_hist = []
            p.ot_hist.append((p.ot_b.copy(), p.ot_tot.copy(), p.ot_cnt.copy(), p.rho_sum[p.su] / max(p.nr, 1)))
            del p.ot_hist[:-W]
            Bw = sum(h[0] for h in p.ot_hist); Tw = sum(h[1] for h in p.ot_hist); Cw = sum(h[2] for h in p.ot_hist)
            trw = np.mean([h[3] for h in p.ot_hist], axis=0)
        else:
            Bw, Tw, Cw, trw = p.ot_b, p.ot_tot, p.ot_cnt, None
        tot = np.maximum(Tw, 1e-300)
        ratio = (Bw / tot[:, None]) / ref[None, :]
        expn = Cw[:, None] * p.ref[None, :]
        elig = rows[:, None] & (expn >= self.an_ot_min) & (Cw[:, None] > 0) & self.an_use_ot
        probe_ok = rows[:, None] & np.isfinite(q) & self.an_use_probe
        hp = probe_ok & (q > self.an_hot_q)
        ho = elig & (ratio < self.an_ot_thr)
        byz = rows & p.byz
        if self.an_frame is not None and byz.any():
            fr = np.isin(p.su, self.an_frame)
            acc = env.A[p.su]
            rb = byz[:, None]
            tgt = rb & (fr | acc)[None, :]
            probe_ok = probe_ok | tgt
            elig = elig | tgt
            q = np.where(rb & fr[None, :], self.X_max, np.where(rb & acc[None, :], 0.0, q))
            ratio = np.where(rb & fr[None, :], 0.5, np.where(rb & acc[None, :], 1.0, ratio))
            hp = np.where(rb & fr[None, :], True, np.where(rb & acc[None, :], False, hp))
            ho = np.where(rb & fr[None, :], True, np.where(rb & acc[None, :], False, ho))
        reader = probe_ok | elig
        with warnings.catch_warnings():
            warnings.simplefilter("ignore", category=RuntimeWarning)
            mq = np.nanmedian(np.where(probe_ok, q, np.nan), axis=0)
            mr = np.nanmedian(np.where(elig, ratio, np.nan), axis=0)
        if W > 1:
            # committee-level own-traffic decision: ≥ an_ot_minc contributors, on their seat-weighted median ratio; the probe
            # check by the median over probe readers
            minc = int(self.pc.get("an_ot_minc", 3))
            wseat = np.where(elig, p.cp_seats[:, None].astype(float), 0.0)
            rv = np.where(elig, ratio, np.inf)
            o = np.argsort(rv, axis=0)
            rs = np.take_along_axis(rv, o, 0)
            cw = np.cumsum(np.take_along_axis(wseat, o, 0), 0)
            half = 0.5 * cw[-1]
            idx = np.minimum((cw < half[None, :]).sum(0), rs.shape[0] - 1)
            mr = np.where(cw[-1] > 0, rs[idx, np.arange(rs.shape[1])], np.nan)
            nc = elig.sum(0)
            ot_hot = (nc >= minc) & np.isfinite(mr) & (mr < self.an_ot_thr)
            mr = np.where(nc >= minc, mr, np.nan)
            npr = probe_ok.sum(0)
            pr_hot = (npr > 0) & (2 * (hp & probe_ok).sum(0) >= npr)
            hot = pr_hot | ot_hot
            nread = reader.sum(0)
            if self._round >= int(self.pc.get("an_fp_from", 0)):
                honA = ~env.A[p.su]
                S = self.an_ots
                ev = (nc >= minc) & honA
                S["win_evals"] = S.get("win_evals", 0) + int(ev.sum())
                S["win_fire"] = S.get("win_fire", 0) + int((ot_hot & honA).sum())
                S["win_fp"] = S.get("win_fp", 0) + int((ot_hot & honA & (trw < 0.9)).sum())
                S["win_relay_periods"] = S.get("win_relay_periods", 0) + int(honA.sum())
        else:
            hot_m = (hp | ho) & reader
            nread = reader.sum(0)
            hot = (nread > 0) & (2 * hot_m.sum(0) >= nread)
        r1 = np.where(np.isfinite(mq), np.interp(np.nan_to_num(mq), self.w_s, self.w_rho), 0.0)
        r2 = np.where(np.isfinite(mr) & (mr > 0), 0.85 / np.where(np.isfinite(mr) & (mr > 0), mr, 1.0), 0.0)
        ru = np.clip(np.maximum(r1, r2), 0.85, self.an_rmax)
        yh = self._anch_yhat()
        if hot.any():
            u = p.su[hot]
            new = np.minimum(self.an_c[u], yh[u] / ru[hot])
            low = new < self.an_c[u] * (1 - 1e-9)
            self.an_c[u] = new
            ul = u[low]
            nd = ul[self.an_due[ul] <= self._round]
            if len(nd):
                self.an_due[nd] = self._round + self.rng_an.integers(self.an_rt[0], self.an_rt[1] + 1, len(nd))
            self.an_nhot += int(hot.sum())
        # false-positive bookkeeping (honest relays; true mean utilisation over the period)
        tr = p.rho_sum[p.su] / max(p.nr, 1)
        hon = ~env.A[p.su]
        hm = ~p.byz[:, None]
        S = self.an_ots
        e_h = elig & hm & hon[None, :]
        S["pairs"] += int(e_h.sum())
        S["pairs_flag"] += int((e_h & (ratio < self.an_ot_thr)).sum())
        S["pairs_flag_notover"] += int((e_h & (ratio < self.an_ot_thr) & (tr < 0.9)[None, :]).sum())
        ne = elig.sum(0)
        ot_hot = (ne > 0) & (2 * (ho & elig).sum(0) >= ne)
        S["relay_evals"] += int(((ne > 0) & hon).sum())
        S["relay_ot_hot"] += int((ot_hot & hon).sum())
        S["relay_ot_fp"] += int((ot_hot & hon & (tr < 0.9)).sum())
        S["relay_hot_honest"] += int((hon & (nread > 0)).sum())
        S["relay_hot"] += int((hot & hon).sum())
        S["relay_hot_fp"] += int((hot & hon & (tr < 0.85)).sum())
        p.ot_b[:] = 0.0; p.ot_tot[:] = 0.0; p.ot_cnt[:] = 0.0
        return yh[p.su] / np.maximum(self.an_c[p.su], 1e-300)

    def _speedtest_load(self, idx, obs):
        c = np.asarray(obs.c, float)
        y = obs.rho * c
        sp = np.maximum(c - y, 0.0)
        s = sp[idx].copy()
        if self.cap_grp is not None:
            g = self.cap_grp[idx]
            k = g >= 0
            if k.any():
                ga = self.cap_grp >= 0
                s[k] = np.bincount(self.cap_grp[ga], weights=sp[ga])[g[k]]
        return (s + y[idx]) * np.exp(self.rng_st.normal(0.0, self.st_err, len(idx)))

    def _speedtest(self, idx):
        env = self.env
        c = getattr(env, "c", env.c0)[idx]
        return c * np.exp(self.rng_st.normal(0.0, self.st_err, len(idx))) * self.st_infl[idx]

    def _cap_weights(self):
        """Tor position weights from the speed-tested capacities (as for FlashFlow's own weights), per pool, normalised."""
        from ..torweights import position_weights
        env = self.env
        try:
            wg, wm, we, self.st_bww = position_weights(self.st_meas, env.guard, env.exit)
        except (ValueError, UnboundLocalError):
            wg, wm, we, _ = position_weights(self.st_meas, env.guard, env.exit, self.st_bww if self.st_bww is not None else env.bww)
        self.st_w = {self.mid.name: normalize(np.asarray(wm, float)[self.mid.su]), self.ex.name: normalize(np.asarray(we, float)[self.ex.su])}

    def _apply_cap(self, p, new, rec):
        """π̄(u) ≤ e^{θ_cap} × u's position-weighted share of measured capacity, then renormalise (capped water-fill:
        the uncapped relays are scaled up until the shares sum to one; exact, so the bound holds after renormalising)."""
        capu = np.exp(self.cap_theta) * self.st_w[p.name]
        x = np.asarray(new, float).copy()
        fixed = np.zeros(len(x), bool)
        for _ in range(len(x) + 1):
            free = ~fixed
            rest = 1.0 - capu[fixed].sum()
            sf = x[free].sum()
            y = np.where(fixed, capu, x * (rest / sf if sf > 0 else 0.0))
            over = free & (y > capu)
            if not over.any():
                x = y
                break
            fixed |= over
        ratio = float(np.max(np.where(capu > 0, x / np.maximum(capu, 1e-300), np.where(x > 0, np.inf, 0.0))))
        v = self.cap_viol[p.name]
        v[0] += int(ratio > 1.0 + 1e-9); v[1] += 1; v[2] = max(v[2], ratio)
        rec[f"capchk_{p.name}"] = ratio
        return x

    def _pathmin(self, p, v, u, e, qu, qe, r, c):
        """Path-minimum reading: X = the probe's full round trip; b = min(the member's running minimum on this path over the
        last pm_E hours, predicted RTT × e^{pm_cap_log}) (no cap with pm_cap False); q̂ = max(0, X − b); paths with fewer
        than pm_min_n earlier readings give no reading (NaN). Returns q̂ × X_max (the median-of-means path averages it and
        maps it through w⁻¹). Failed probes read X_max and do not update the minimum."""
        pc = self.pc
        X = 2.0 * self.rr[v, u] + qu
        pred = 2.0 * self.rr_hat[v, u]
        if e is not None and not pc.get("pm_leg_only", False):      # opt-in: time only the member→u leg (extend echo)
            X = X + 2.0 * self.rr[u, e] + qe
            pred = pred + 2.0 * self.rr_hat[u, e]
        A = self.env.A
        kind, adv = self.adv_kind, self.cfg["adversary"]
        fail = np.zeros(len(u), bool)
        if kind == "drop_fraction":
            phi = adv.get("phi", 0.05)
            fail = A[u] & (self.rng_p.random(len(u)) < phi)
            if e is not None:
                fail |= A[e] & (self.rng_p.random(len(u)) < phi)
        elif kind == "selective_dos":
            last = e if e is not None else u
            fail = A[last] & ~A[v]
        mn = p.pm_min[:, r, c].min(0).astype(float)
        n = p.pm_cnt[:, r, c].sum(0)
        b = mn if not pc.get("pm_cap", True) else np.minimum(mn, pred * np.exp(float(pc.get("pm_cap_log", 0.6))))
        qh = np.maximum(0.0, X - b)
        valid = n >= int(pc.get("pm_min_n", 8))
        out = np.where(fail, self.X_max, np.where(valid, qh, np.nan))
        okm = ~fail
        if okm.any():
            np.minimum.at(p.pm_min[self.pm_bucket], (r[okm], c[okm]), X[okm].astype(np.float32))
            np.add.at(p.pm_cnt[self.pm_bucket], (r[okm], c[okm]), 1)
        return out * self.X_max

    # ---------------------------------------------------------------- final-round mechanisms (opt-in)
    @staticmethod
    def _spread(y, pool, c):
        use = pool > 0.01 * max(pool.mean(), 1e-300)
        r = y[use] / c[use]
        return float(r.std() / max(r.mean(), 1e-300)) if use.any() else np.nan

    def _rho_hat_over(self, qh, T=10.0, cap=4.0):
        d0 = self.base_s * float(self.pc.get("util_d0_mult", 1.0))
        r = np.clip(1.0 - d0 / np.maximum(qh, d0), 0.0, 1.0)
        dcap = d0 / (1.0 - self.rho_cap)
        return np.where(qh > dcap, np.minimum(1.0 + np.maximum(qh - dcap, 0.0) / T, cap), r)

    def _guard_step(self, t, rec):
        """Guard position (opt-in guard_rule). Every guard_period rounds until guard_warm: update the guard weights and
        re-draw every client's guard from them (each client keeps its random number).
        learn: w_u <- w_u (ρ̄/ρ̂_u)^η_g, clipped to e^{±band}, ρ̂_u = utilisation from the median over committee members of
        their latest median-of-means residual of u (total load, backlog option ρ̂ ≤ 4); avg_ref: the running average of
        the middle reference; oracle: true capacity (fixed)."""
        env, pc = self.env, self.pc
        if self.guard_rule == "avg_ref":
            self.g_avg += self._mid_ref_full()
            self.g_navg += 1
        if (t + 1) % self.g_period != 0 or t >= self.g_warm:
            return
        gw = self.gw
        if self.guard_rule == "learn":
            R = getattr(self.mid, "cp_res", None)
            if R is not None and np.isfinite(R).any():
                import warnings
                with warnings.catch_warnings():
                    warnings.simplefilter("ignore")
                    med = np.nanmedian(R, axis=0)
                rh = np.full(env.n, np.nan)
                rh[self.mid.su] = med
                ok = ~np.isnan(rh) & env.guard & (gw > 0)
                if ok.any():
                    rho = np.maximum(self._rho_hat_over(rh[ok]), self.rho_floor)
                    rbar = float(np.sum(gw[ok] * rho) / np.sum(gw[ok]))
                    band = float(pc.get("guard_band", 0.25))
                    f = np.clip((rbar / rho) ** float(pc.get("guard_eta", 0.3)), np.exp(-band), np.exp(band))
                    gw = gw.copy()
                    gw[ok] *= f
        elif self.guard_rule == "avg_ref" and self.g_navg:
            gw = self.g_avg / self.g_navg * env.guard
        self.gw = gw / gw.sum()
        have = np.flatnonzero(env.c_guard >= 0)
        if len(have):
            env.c_guard[have] = sample_vector(self.gw, env.c_uguard[have])
        rec["gw_tv_cap"] = 0.5 * float(np.abs(self.gw - env.c * env.guard / (env.c * env.guard).sum()).sum())

    def _eligible(self, p, wts):
        """C6: seats only for choosers whose expected client circuits to a typical successor per period exceed their probe
        circuits to it. Client circuits = N (circuits per round) × chooser's share at this position × rounds per period ×
        s_typ, with s_typ = Σ π̄(u)² (the share of a successor drawn by the reference); probe circuits = k × q_eff(s_typ),
        q_eff = q(s_typ) + (1 − q(s_typ)) r/100. Falls back to all choosers if none is eligible or N is unknown."""
        pc = self.pc
        gl = getattr(self.sim, "last_gl", None)
        if gl is None:
            return wts
        N = float(gl.sum())
        per = max(1, int(pc["ref_period"]))
        s_typ = float(np.sum(p.ref ** 2))
        q = min(1.0, max(float(pc.get("cp_budget", 1000)) * s_typ, pc["q_min"]))
        if self.cover_r:
            q = q + (1 - q) * int(self.cover_r) / float(pc["committee_size"])
        probe = float(self.mom_k or 1) * q
        client = N * wts * per * s_typ
        ok = client >= probe
        p.cp_elig_frac = float(ok.mean())
        if not ok.any():
            return wts
        w2 = np.where(ok, wts, 0.0)
        return w2 / w2.sum()

    def _cover_draw(self, p):
        """Coverage: assign every successor to r seated members (uniformly, public seed), and the reduced allocation q'
        so that Σ_u [q'(u) + (1 − q'(u)) r/S] ≈ Σ_u q(u) (S = seated members)."""
        r = int(self.cover_r)
        seated = np.flatnonzero(p.cp_seats > 0)
        S = len(seated)
        p.cp_assign = np.zeros((p.C, p.m), bool)
        if S == 0:
            p.cp_qp = p.probe_q()
            return
        rr = min(r, S)
        idx = np.argsort(self.rng_grp.random((S, p.m)), axis=0)[:rr]
        p.cp_assign[seated[idx], np.broadcast_to(np.arange(p.m), idx.shape)] = True
        pc = self.pc
        B = float(pc.get("cp_budget", 1000))
        target = float(np.minimum(1.0, np.maximum(B * p.ref, pc["q_min"])).sum())
        a = rr / S
        lo, hi = 0.0, B
        for _ in range(40):
            mid = 0.5 * (lo + hi)
            qp = np.minimum(1.0, np.maximum(mid * p.ref, pc["q_min"]))
            if (qp + (1 - qp) * a).sum() > target:
                hi = mid
            else:
                lo = mid
        p.cp_qp = np.minimum(1.0, np.maximum(lo * p.ref, pc["q_min"]))

    def _readers_median(self, p, prop, cnt, thp, rec):
        """Readers-only median: per relay, the seat-weighted median over members that read it this period (honest members
        with an arrived reading; dishonest members scheduled for it); fewer than ceil(r/2) readers: keep the previous
        share; renormalise. Also rewrites the drift-lemma record with the readers' honest majority."""
        sel = np.flatnonzero(p.cp_seats > 0)
        hon_read = (cnt > 0) & ~p.byz[:, None]
        byz_read = getattr(p, "cp_sched", np.zeros((p.C, p.m), bool)) & p.byz[:, None]
        R = (hon_read | byz_read)[sel]
        if not self._byz_on():
            R = R & ~p.byz[sel][:, None]
        W = p.cp_seats[sel][:, None] * R
        P = prop[sel]
        o = np.argsort(P, axis=0, kind="stable")
        Ps = np.take_along_axis(P, o, 0)
        cw = np.cumsum(np.take_along_axis(W, o, 0), axis=0)
        tot = cw[-1]
        k = np.argmax(cw >= tot / 2.0, axis=0)
        med = Ps[k, np.arange(p.m)]
        nread = R.sum(0)
        p._nread = nread
        thr = int(np.ceil(int(self.cover_r) / 2.0))
        new = np.where((nread >= thr) & (tot > 0), med, p.ref)
        new = new / new.sum()
        if self.pc.get("drift_log", False) and getattr(self, "_drift", None) is not None:
            cols = p.drift_cols
            hon = ~p.byz[sel]
            x = P[:, cols]
            Wh = (W[:, cols] * hon[:, None])
            oo = np.argsort(np.where(Wh > 0, x, np.inf), axis=0, kind="stable")
            ch = np.cumsum(np.take_along_axis(Wh, oo, 0), axis=0)
            totc = tot[cols]
            okc = ch[-1] > totc / 2.0
            kk = np.argmax(ch > totc / 2.0, axis=0)
            d = np.where(okc, np.take_along_axis(x, oo, 0)[kk, np.arange(len(cols))], np.nan)
            hs = np.where(totc > 0, ch[-1] / np.maximum(totc, 1e-300), 1.0)
            self._drift = dict(d=d, maj_fail=float(np.mean(~okc & (totc > 0))), hon_seats=float(np.min(hs)))
        return new

    def _true_loss(self, p):
        qd = p.qd_sum / max(p.nr, 1)
        cap = 1.0 if self.rho_over is None else float(self.pc.get("rho_over_cap", 4.0))
        rho = np.clip(self._rho_hat(qd[p.su]), self.rho_floor, cap)
        return np.log(rho / float(np.sum(p.ref * rho)))

    # ---------------------------------------------------------------- round-3 logs (opt-in)
    def _gavg_step(self):
        """Expected total load per relay from public shares: N·(guard share + middle reference + exit reference); and the
        capacity estimate ĉ = expected load / ρ̂, ρ̂ = median over the committee's latest readings of u (middle pool, which
        covers every relay), clipped to [rho_floor, cap]; unread relays use the median ρ̂ of all relays."""
        env = self.env
        N = float(self.sim.last_gl.sum())
        wg = (self.gw if self.gw is not None else env.wg) * env.guard
        wg = wg / max(wg.sum(), 1e-300)
        ym = np.zeros(env.n); ym[self.mid.su] = self.mid.ref
        ye = np.zeros(env.n); ye[self.ex.su] = self.ex.ref
        load = N * (wg + ym + ye)
        self.g1_acc += load
        cap = 1.0 if self.rho_over is None else float(self.pc.get("rho_over_cap", 4.0))
        R = getattr(self.mid, "cp_rho", None)
        if R is not None and np.isfinite(R).any():
            with np.errstate(all="ignore"):
                import warnings
                with warnings.catch_warnings():
                    warnings.simplefilter("ignore")
                    rh = np.nanmedian(R, axis=0)
            rh_full = np.full(env.n, np.nan); rh_full[self.mid.su] = rh
            rh_full = np.where(np.isnan(rh_full), np.nanmedian(rh_full), rh_full)
            rh_full = np.clip(rh_full, self.rho_floor, cap)
            self.g2_acc += load / rh_full
        self.n_gavg += 1

    def _implied(self, p, new, thp):
        """Committee's implied loss ℓ̃(u) = −(1/η) ln(π̄_{t+1}(u)/π̄_t(u)), centred (reference-weighted mean 0), against
        the true loss ℓ(u) = ln(ρ(u)/ρ̄) from the window-average true queueing delays (ρ = ρ̂ of the true delay, clipped
        as the members clip; centred), and against ℓ clipped to the proposals' band [−θ_p/η, θ_p/η]. Running sums."""
        ref = p.ref
        ok = (ref > 0) & (new > 0)
        lt = np.zeros(p.m)
        lt[ok] = -np.log(new[ok] / ref[ok]) / self.eta
        w = np.where(ok, ref, 0.0)
        w = w / max(w.sum(), 1e-300)
        lt -= float(np.sum(w * lt))
        qd = p.qd_sum / max(p.nr, 1)
        cap = 1.0 if self.rho_over is None else float(self.pc.get("rho_over_cap", 4.0))
        rho = np.clip(self._rho_hat(qd[p.su]), self.rho_floor, cap)
        lv = np.log(rho / float(np.sum(ref * rho)))
        lv -= float(np.sum(w * lv))
        b = thp / self.eta
        lc = np.clip(lv, -b, b)
        lc -= float(np.sum(w * lc))
        if not hasattr(p, "imp"):
            p.imp = {k: np.zeros(p.m) for k in ("lt", "lv", "lc", "abs", "absc", "n", "ref")}
        I = p.imp
        okf = ok.astype(float)
        I["lt"] += np.where(ok, lt, 0.0); I["lv"] += np.where(ok, lv, 0.0); I["lc"] += np.where(ok, lc, 0.0)
        I["abs"] += np.where(ok, np.abs(lt - lv), 0.0); I["absc"] += np.where(ok, np.abs(lt - lc), 0.0)
        I["n"] += okf; I["ref"] += ref
        if len(p.colluder_cols):
            I["A"] = p.colluder_cols


    def _psi(self, y, c):
        rho = np.maximum(y / c, 1e-300)
        return float(np.sum(c * (rho * np.log(rho) - rho)))

    def _expected_loads(self, ref_mid, ref_ex):
        env = self.env
        gl = self.sim.last_gl
        N = float(gl.sum())
        y = gl + env.bg
        ym = np.zeros(env.n); ym[self.mid.su] = ref_mid
        ye = np.zeros(env.n); ye[self.ex.su] = ref_ex
        return y + N * ym + N * ye

    def _psi_pair(self, p, new):
        """Ψ = Σ_u c_u (ρ_u ln ρ_u − ρ_u) at the expected loads before and after this position's reference update."""
        c = self.env.c
        before = self._expected_loads(self.mid.ref, self.ex.ref)
        after = self._expected_loads(new, self.ex.ref) if p is self.mid else self._expected_loads(self.mid.ref, new)
        return (self._psi(before, c), self._psi(after, c))

    def _pos_rec(self):
        """Window-average loads: excess split by position (water-fill one position, keep the other), the dummy share,
        and TV distances between the references and the water-filling optimum given guard load."""
        from ..waterfill import fill_level, optimum
        env = self.env
        n = max(self._pl_n, 1)
        L = {k: v / n for k, v in self._pl.items()}
        for v in self._pl.values():
            v[:] = 0.0
        self._pl_n = 0
        c = env.c
        gl, ml, el, bg, du = L["gl"], L["ml"], L["el"], L["bg"], L["dummy"]
        N = float(ml.sum())
        cost = lambda y: float(np.sum(y * y / c))
        Fa = cost(gl + bg + ml + el + du)
        xm_s, xe_s, Fs, _ = optimum(c, gl + bg, N, float(el.sum()), env.exit)
        a = gl + bg + el + du
        Lm = fill_level(a, c, N)
        Fm = cost(a + np.maximum(0.0, Lm * c - a))
        ex = env.exit
        a2 = gl + bg + ml + du
        Le = fill_level(a2[ex], c[ex], float(el.sum()))
        y2 = a2.copy(); y2[ex] += np.maximum(0.0, Le * c[ex] - a2[ex])
        Fe = cost(y2)
        opt_pool = (xm_s + xe_s) / max((xm_s + xe_s).sum(), 1e-300)
        ref_pool = np.zeros(env.n); ref_pool[self.mid.su] += self.mid.ref; ref_pool[self.ex.su] += self.ex.ref
        ref_pool /= ref_pool.sum()
        om = xm_s[self.mid.su] / max(xm_s.sum(), 1e-300)
        oe = xe_s[self.ex.su] / max(xe_s.sum(), 1e-300)
        return {"pos_excess": (Fa - Fs) / Fs, "pos_mid": (Fa - Fm) / Fs, "pos_exit": (Fa - Fe) / Fs,
                "pos_dummy": (Fa - cost(gl + bg + ml + el)) / Fs,
                "tv_opt_pool": 0.5 * float(np.abs(ref_pool - opt_pool).sum()),
                "tv_opt_mid": 0.5 * float(np.abs(self.mid.ref - om).sum()),
                "tv_opt_exit": 0.5 * float(np.abs(self.ex.ref - oe).sum()),
                "psi_real": self._psi(gl + bg + ml + el + du, c), "psi_star": self._psi(gl + bg + du + xm_s + xe_s, c),
                "util_spread": self._spread(gl + bg + ml + el + du, ml + el, c)}
