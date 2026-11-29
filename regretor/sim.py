"""Round-based discrete simulator."""
import time
from dataclasses import dataclass

import numpy as np

from .env import Env
from .geo import prop_latency_s
from .metrics import Recorder, fullness_spread, lat_bin, per_hop_slowdown, queue_delay_s, social_cost
from .waterfill import optimum


@dataclass
class Msgs:
    cid: np.ndarray      # client id
    guard: np.ndarray    # guard relay
    loc: np.ndarray      # client country index
    dest: np.ndarray     # destination site
    byz: np.ndarray      # sent by a Byzantine client
    epoch: np.ndarray    # client epoch (changes on churn)

    @property
    def N(self):
        return len(self.cid)


@dataclass
class Obs:
    t: int
    rho: np.ndarray       # offered fullness y/c this round
    rho_read: np.ndarray  # congestion signal (q + y)/c
    qdelay: np.ndarray    # per-relay queueing delay (s)
    lat: np.ndarray       # per-message end-to-end latency (s)
    c: np.ndarray


class Sim:
    def __init__(self, cfg):
        from .schemes import make_scheme
        self.cfg = cfg
        self.env = Env(cfg)
        self.T = cfg["time"]["rounds"]
        lc = cfg["latency"]
        self.infl, self.hop_ms = lc["inflation"], lc["per_hop_ms"]
        self.scheme = make_scheme(cfg["scheme"], self)
        self.rec = Recorder(self.env, cfg)
        self.q = np.zeros(self.env.n)
        qc = cfg["queue"]
        self.base_s = qc["base_ms"] / 1000.0
        self.rho_cap = qc["rho_cap"]
        self.limit = qc["backlog_limit_rounds"]
        self.qmodel = None
        if qc.get("model") == "shadow":
            self.qmodel = (np.asarray(qc["w_rho"], float), np.asarray(qc["w_s"], float))
        lc = cfg["latency"]
        self.infl, self.hop_ms = lc["inflation"], lc["per_hop_ms"]
        self.extra_load = np.zeros(self.env.n)
        self.drop_kind = cfg["adversary"]["kind"] if cfg["adversary"]["kind"] in ("drop_fraction", "selective_dos") else None
        self.failed = []  # per round: fraction of user circuits killed by a dropping adversary
        # opt-in metric: joint optimum (guard, middle and exit loads all optimised) every round, and per-relay counts of
        # rounds with ρ > 1 from metrics.lat_hist_from (or round 0)
        self.joint = bool(cfg["metrics"].get("joint_opt", False))
        if self.joint:
            self.Fjoint = np.full(self.T, np.nan)
            self._jx = None
            self.over_from = int(cfg["metrics"].get("lat_hist_from") or 0)
            self.over_cnt = np.zeros(self.env.n)
            self.y_late = np.zeros(self.env.n)
            self.n_late = 0
        # opt-in metric (round 7): total queueing delay D = Σ_u y_u·w(ρ_u) on the simulator's curve (w extended linearly above
        # ρ = 1 with its last slope; the backlog wait is not part of D — it shows in the RTT tails) against
        # D* = Σ_u y*_u·w(y*_u/c_u) at the joint optimum y*. With w strictly increasing, the marginal delay
        # w(ρ) + ρ w'(ρ) depends on ρ only, so the KKT conditions are the quadratic problem's (equal ρ within each position):
        # the joint water-fill is also the delay optimum (validated against a cvxpy epigraph LP, r8 R2).
        self.delay = bool(cfg["metrics"].get("delay_opt", False)) and self.joint
        if self.delay:
            self.D = np.full(self.T, np.nan)
            self.Dstar = np.full(self.T, np.nan)
        self.state_hook = None  # optional callable(dict) invoked every round (theory checks)  # e.g. Byzantine client floods, filled by schemes/adversary

    def _msgs(self, t):
        env = self.env
        act = env.active_clients(t)
        cid = np.repeat(act, env.rate)
        byz = env.byz_client[cid]
        rate = self.cfg["adversary"]["byz_client_rate"]
        if rate > 1 and byz.any():
            extra = np.repeat(cid[byz], rate - 1)
            cid = np.concatenate([cid, extra])
            byz = env.byz_client[cid]
        return Msgs(cid, env.c_guard[cid], env.c_country[cid], env.c_dest[cid], byz, env.c_epoch[cid])

    def _prop_tables(self):
        env = self.env
        f = lambda a1, o1, a2, o2: prop_latency_s(a1[:, None], o1[:, None], a2[None, :], o2[None, :], self.infl, self.hop_ms)
        self._rr = f(env.lat, env.lon, env.lat, env.lon).astype(np.float32)
        self._cr = f(env.cl_lat, env.cl_lon, env.lat, env.lon).astype(np.float32)
        self._rd = f(env.lat, env.lon, env.dest_lat, env.dest_lon).astype(np.float32)

    def w_of(self, rho, c, ext=False):
        """Queueing delay at utilisation rho without backlog (the curve the simulator uses); ext: linear above ρ = 1."""
        if self.qmodel is None:
            return queue_delay_s(rho, np.zeros_like(c), c, self.base_s, self.env.delta, self.rho_cap)
        wr, ws = self.qmodel
        w = np.interp(np.minimum(rho, 1.0), wr, ws)
        if ext:
            w = w + np.maximum(rho - 1.0, 0.0) * (ws[-1] - ws[-2]) / (wr[-1] - wr[-2])
        return w

    def latency(self, m, g, mid, ex, qdelay):
        env = self.env
        if env.n <= 4000:
            if not hasattr(self, "_rr"):
                self._prop_tables()
            p = self._cr[m.loc, g] + self._rr[g, mid] + self._rr[mid, ex] + self._rd[ex, m.dest]
            return p + qdelay[g] + qdelay[mid] + qdelay[ex]
        cl_lat, cl_lon = env.cl_lat[m.loc], env.cl_lon[m.loc]
        p = (prop_latency_s(cl_lat, cl_lon, env.lat[g], env.lon[g], self.infl, self.hop_ms)
             + prop_latency_s(env.lat[g], env.lon[g], env.lat[mid], env.lon[mid], self.infl, self.hop_ms)
             + prop_latency_s(env.lat[mid], env.lon[mid], env.lat[ex], env.lon[ex], self.infl, self.hop_ms)
             + prop_latency_s(env.lat[ex], env.lon[ex], env.dest_lat[m.dest], env.dest_lon[m.dest], self.infl, self.hop_ms))
        return p + qdelay[g] + qdelay[mid] + qdelay[ex]

    def _apply_drops(self, t, m, mids, exits, y):
        """Adversaries that kill circuits (opt-in kinds only). drop_fraction: an adversarial relay drops a
        fraction φ of the circuits through it (their load at it is not carried). selective_dos: an
        adversarial exit kills every circuit whose guard is not adversarial."""
        A = self.env.A
        n = self.env.n
        if self.drop_kind == "drop_fraction":
            phi = self.cfg["adversary"].get("phi", 0.05)
            r = np.random.default_rng([int(self.cfg["seed"]), 991, t]).random((2, m.N))
            dm = A[mids] & (r[0] < phi)
            de = A[exits] & (r[1] < phi) & ~dm
            y = y - np.bincount(mids[dm], minlength=n) - np.bincount(exits[de | dm], minlength=n)
            self.failed.append(float((dm | de).mean()) if m.N else 0.0)
        else:
            kill = A[exits] & ~A[m.guard]
            y = y - np.bincount(exits[kill], minlength=n)
            self.failed.append(float(kill.mean()) if m.N else 0.0)
        return np.maximum(y, 0.0)

    def run(self, verbose=False):
        env, sch, rec = self.env, self.scheme, self.rec
        S = rec.series
        t0 = time.time()
        n = env.n
        lat_on = self.cfg["metrics"]["latency"]
        mi_on = self.cfg["metrics"]["mi"]
        for t in range(self.T):
            need = env.step(t)
            env.directory(t)
            sch.on_round_start(t)
            if len(need):
                env.c_guard[need] = sch.assign_guards(t, need)
            m = self._msgs(t)
            gl = np.bincount(m.guard, minlength=n).astype(float)
            self.last_gl = gl
            mids, exits = sch.choose(t, m, gl)
            ml = np.bincount(mids, minlength=n)
            el = np.bincount(exits, minlength=n)
            dummy = sch.dummy_load(t, m, mids, exits)
            y = gl + ml + el + env.bg + self.extra_load
            if dummy is not None:
                y = y + dummy
            if self.drop_kind is not None:
                y = self._apply_drops(t, m, mids, exits, y)
            c = env.c
            work = self.q + y
            q_new = np.maximum(0.0, work - c)
            drops = np.maximum(0.0, q_new - self.limit * c)
            q_new -= drops
            rho = y / c
            rho_read = (self.q + y) / c
            if self.qmodel is None:
                qdelay = queue_delay_s(rho, self.q, c, self.base_s, env.delta, self.rho_cap)
            else:
                # opt-in queue_model "shadow": a monotone piecewise-linear w(ρ) fitted to real tor (Shadow) below saturation,
                # plus the same wait for the carried backlog above it
                qdelay = np.interp(np.minimum(rho, 1.0), self.qmodel[0], self.qmodel[1]) + self.q / c * env.delta
            N = m.N
            F = social_cost(y, c)
            xm_s, xe_s, Fs, _ = optimum(c, gl + env.bg, N, N, env.exit)
            if self.joint:
                from .waterfill import joint_optimum
                Fj, self._jx, _ = joint_optimum(c, env.bg, float(N), env.guard, env.exit, x0=self._jx)
                self.Fjoint[t] = Fj
                if self.delay:
                    ys = env.bg + self._jx[0] + self._jx[1] + self._jx[2]
                    self.D[t] = float(np.sum(y * self.w_of(rho, c, ext=True)))
                    self.Dstar[t] = float(np.sum(ys * self.w_of(ys / c, c, ext=True)))
                if t >= self.over_from:
                    self.over_cnt += rho > 1.0
                    self.y_late += y
                    self.n_late += 1
            lat = self.latency(m, m.guard, mids, exits, qdelay) if lat_on or sch.needs_latency else None
            obs = Obs(t, rho, rho_read, qdelay, lat, c)
            sch.observe(t, obs, m, mids, exits)
            if self.state_hook is not None:
                self.state_hook(dict(t=t, y=y, c=c, gl=gl, ml=ml, el=el, bg=env.bg, dummy=dummy, N=N, F=F, Fstar=Fs,
                                     exit_mask=env.exit, scheme=sch))
            # ---- record
            S["F"][t] = F
            S["Fstar"][t] = Fs
            S["N"][t] = N
            S["spread"][t] = fullness_spread(rho, c)
            hops = np.concatenate([m.guard, mids, exits])
            S["slowdown"][t] = per_hop_slowdown(rho[hops], self.rho_cap).mean()
            pool_hops = np.concatenate([mids, exits])
            S["slowdown_pool"][t] = per_hop_slowdown(rho[pool_hops], self.rho_cap).mean()
            S["mean_rho_used"][t] = np.minimum(rho[hops], self.rho_cap).mean()
            S["backlog"][t] = q_new.sum()
            S["drops"][t] = drops.sum()
            S["rho_bar"][t] = y.sum() / c.sum()
            S["rho_max"][t] = rho.max()
            S["pad"][t], S["probe"][t], S["audit"][t] = sch.dummy_counts()
            if env.A.any():
                S["att_mid"][t] = env.A[mids].mean()
                S["att_exit"][t] = env.A[exits].mean()
                S["att_load"][t] = (y[env.A]).sum() / y.sum()
                S["compromise"][t] = np.mean(env.A[m.guard] & env.A[exits])
                S["att_guard"][t] = env.A[m.guard].mean()
            if lat is not None:
                S["lat_mean"][t] = lat.mean()
                if lat_on:
                    rec.latency(lat, m.loc)
                    if rec.lat_from is not None and t >= rec.lat_from:
                        rec.lat_hist_late += np.bincount(lat_bin(lat), minlength=len(rec.lat_hist_late))
            if mi_on:
                rec.leakage(m.loc, m.guard, mids, exits, n)
            h = t // rec.H
            rec.exit_counts[h] += el
            rec.mid_counts[h] += ml
            if t >= rec.snap_from:
                rec.rho_sum += rho
                rec.pool_sum += (xm_s + xe_s) > 0
                rec.rho_hist += np.bincount(np.clip((rho * 100).astype(np.int64), 0, 399), weights=c, minlength=400)
                rec.c_sum += c
                rec.y_sum += y
                rec.n_snap += 1
            if dummy is not None and t >= rec.snap_from:
                rec.pad_recv += sch.last_pad_recv if sch.last_pad_recv is not None else 0
            self.q = q_new
            if verbose and (t % max(1, self.T // 10) == 0):
                print(f"t={t} F/F*={F / Fs:.4f} rho_bar={y.sum() / c.sum():.3f} N={N} "
                      f"elapsed={time.time() - t0:.1f}s", flush=True)
        out = rec.summary()
        if mi_on:
            out.update(self.leakage_probe())
        out["scheme_stats"] = sch.final_stats()
        if self.joint:
            out["Fjoint"] = self.Fjoint
            out["excess_joint"] = out["F"] / self.Fjoint - 1
            out["over_frac_late"] = self.over_cnt / max(self.n_late, 1)
            out["y_late"] = self.y_late / max(self.n_late, 1)
            if self.delay:
                out["D"], out["Dstar"] = self.D, self.Dstar
                out["excess_delay"] = self.D / self.Dstar - 1
        out["runtime_s"] = time.time() - t0
        out["n_relays"] = n
        out["A"] = env.A
        out["last_gl"] = self.last_gl
        out["c0"] = env.c0
        out["synthetic"] = env.synthetic
        if self.drop_kind is not None:
            out["failed"] = np.array(self.failed)
        return out


    def leakage_probe(self, n_per_loc=None):
        """I(client location; chain) from fresh i.i.d. probe clients drawn from the schemes' final state
        (persistent guards make per-message samples dependent, which biases plug-in estimates)."""
        from .env import rng_for
        from .metrics import mutual_info_bits
        env, rec = self.env, self.rec
        r = rng_for(self.cfg["seed"], "metrics", 2)
        n_per_loc = n_per_loc or self.cfg["metrics"].get("mi_probe", 20000)
        L = rec.n_loc
        # location clusters as in the recorder: top-15 countries + "other" (drawn by user share)
        locs = []
        for l in range(L):
            members = np.flatnonzero(rec.cc_map == l)
            p = env.cl_share[members] / env.cl_share[members].sum()
            locs.append(r.choice(members, size=n_per_loc, p=p))
        country = np.concatenate(locs)
        cl = np.repeat(np.arange(L), n_per_loc)
        N = len(country)
        local = r.random(N) < env.p_local
        dest = np.where(local, env.local_site[country], r.choice(len(env.dest_remote_p), size=N, p=env.dest_remote_p))
        g = self.scheme.guards_for(country, r.random(N))
        m = Msgs(np.arange(N), g, country, dest, np.zeros(N, bool), np.zeros(N, np.int64))
        mids, exits = self.scheme.choose(self.T, m, self.last_gl, dry=True)
        n = env.n
        rc = rec.relay_cc
        chain = (rc[g] * 21 + rc[mids]) * 21 + rc[exits]
        def mi(x, k):
            """Miller–Madow plug-in minus the mean of 3 label-shuffled replicates (residual bias)."""
            est = mutual_info_bits(np.bincount(cl * k + x, minlength=L * k).reshape(L, k))
            sh = [mutual_info_bits(np.bincount(r.permutation(cl) * k + x, minlength=L * k).reshape(L, k))
                  for _ in range(3)]
            return max(0.0, est - float(np.mean(sh)))
        return {"mi_guard": mi(g, n), "mi_middle": mi(mids, n), "mi_exit": mi(exits, n),
                "mi_chain": mi(chain, 21 ** 3), "mi_probe_n": N}


def run_config(cfg, verbose=False):
    return Sim(cfg).run(verbose=verbose)
