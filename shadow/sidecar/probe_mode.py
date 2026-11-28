"""Probe mode of the relay sidecar (``s_relay.py --loss probe``): the paper's Algorithm 1 with real probe circuits.

Design base: DELTA_AGENT_PROMPT_3.md §1; committee-only probing mirrors ``PaperRegreTor._cp_step`` in
regretor/schemes/paper.py. Every relay that is a guard (list over middles) and/or a middle (list over exits) runs one
learner per position. Window length = ``--window`` (use 150 s with ``--ref-period 300`` on the list host to match the
simulator's "ours" versions: w = 15 rounds of 10 s, reference period 30 rounds).

Allocation and probe circuits
  q(u) = min(1, max(B·π̄(u), q_min)) with π̄ the list host's current reference (B = ``--budget``); each successor is
  probed with probability q(u), at a uniform random time in the window. A probe is a circuit the relay's own tor
  builds through its ControlPort (``EXTENDCIRCUIT 0 path``, purpose general):
    guard probing middle u:  path [u, e], e drawn from u's posted list over exits (falls back to the middle reference,
                             then to consensus exit weights), as in the simulator ("the probe follows u's list");
    middle probing exit u:   path [u] with --probe-timing first_exchange,
                             path [u, y] with --probe-timing lifetime, y a fixed per-prober "anchor" relay (see below).
  ``__LeaveStreamsUnattached 1`` and ``__DisablePredictedCircuits 1`` are set on the relay's tor, so tor neither
  attaches its own streams to probe circuits nor pre-builds circuits for the echo's target port; streams the sidecar
  did not open are handed back to tor with ``ATTACHSTREAM <id> 0`` (tor chooses).

Readings (X, capped at X_max = ``--x-max``)
  --probe-timing first_exchange (default): X = time from the ``CIRC <id> LAUNCHED`` event to ``CIRC <id> BUILT``
      (stem's arrival time of each event; under Shadow this is simulated time). This is the circuit-construction
      round trip(s): CREATE2/CREATED2 to u (and EXTEND2/EXTENDED2 through u to e), including u's queueing of those
      cells AND u's (and e's) onionskin (cpuworker) processing. The circuit is closed after an idle time
      U(--idle-min, --idle-max) s. It is a proxy for the paper's hop echo, not the echo itself.
  --probe-timing lifetime: the circuit is held for a lifetime L ~ U(--life-min, --life-max) s (60-600 s; 600 s is
      Tor's MaxCircuitDirtiness bound, the longest a client circuit takes new streams) and the reading is taken at a
      uniform random point t ~ U(0, L) after launch (or at BUILT if that is later), with one short timed exchange
      on the held circuit (``--echo``):
        stream (default): the sidecar opens a SOCKS5 connection to its own tor (``SocksPort`` is enabled on
          127.0.0.1:--socks-port if the relay has none) and requests CONNECT to ``--echo-target`` (default
          127.0.0.1:1). The new stream is attached to the probe circuit with ATTACHSTREAM; tor sends RELAY_BEGIN to
          the circuit's LAST hop, which refuses it at once (private address: ExitPolicyRejectPrivate; non-exits
          reject everything) and answers RELAY_END. X = time from the ``STREAM <id> SENTCONNECT`` event (emitted
          when tor has queued the BEGIN cell on the circuit) to the stream's next terminal event (DETACHED for
          END reason EXITPOLICY, else FAILED/CLOSED; SUCCEEDED if the target unexpectedly accepted). What is timed:
          one round trip of a relay cell over the whole circuit -- the prober's own outbound scheduler, the
          prober-u link, u's circuit queue and KIST scheduler (both directions), the u-tail link, and the tail's
          BEGIN handling -- i.e. the same queues users' data cells cross, with no onionskin work, no DNS and no TCP
          connect. Limits: (i) a guard's reading for middle u also contains exit e (as in the simulator); a
          middle's reading for exit u also contains the anchor y (tor refuses ATTACHSTREAM on one-hop circuits,
          "551 Can't attach stream to one-hop circuit", so u cannot be the last hop of a one-hop probe). y is fixed
          per prober, so its share is common to every u up to the u-y link latency; (ii) the reading is a single
          small cell each way, so it sees queueing but not the transfer-rate share a bulk flow would get;
          (iii) BEGIN/END are relay cells on the probe's own circuit: a relay that recognises probe circuits (e.g.
          young circuits that carried no data, see E7 in DELTA_AGENT_PROMPT_4.md) could prioritise them;
          (iv) after an END with reason EXITPOLICY the prober's tor adds a reject rule for the target to its own
          view of the tail's exit policy; the prober never uses those views for path choice (paths are explicit),
          so this has no effect on the experiment; (v) if ``ClientRejectInternalAddresses`` were on, tor would
          refuse the SOCKS request locally (the sidecar sets it to 0; TestingTorNetwork also does).
        extend: ``EXTENDCIRCUIT <id> <y>`` on the held circuit; X = time from the command to ``CIRC <id> EXTENDED``.
          Times one EXTEND2/EXTENDED2 round trip through the circuit plus y's CREATE2 handling (onionskin) and, if u
          has no channel to y yet, a TLS connection set-up. Fallback if the stream echo does not work.
      A circuit that FAILS or is CLOSED (not by the sidecar) before its reading, a build that does not finish
      within X_max, and an echo without an answer within X_max all read X_max. Local errors (attach refused, SOCKS
      error, "no descriptor" on EXTENDCIRCUIT) give no reading and are counted. Readings that arrive after the
      window in which the probe was scheduled go into the window in which they arrive (as in the simulator).

Update per window (non-committee mode, paper Algorithm 1, no control variate)
  ℓ̂(u) = Σ_readings X/(X_max·q(u)) (0 if no reading); σ̃ ∝ σ·exp(−η ℓ̂); credit c ← clip(c + γ − e, 0, Γ),
  e = (σ/π̄ − 1)^+ (with the reference π̄ of the window); fetch the new reference; σ ← kl_project_bounds(σ̃,
  e^−θ π̄, π̄(1 + min(e^θ − 1, c + γ))) (``--no-budget``: upper bound e^θ π̄); POST /list (with the relay's own
  position weight ``w`` for the host's committee seats).

Committee-only probing (``--committee-probe``, needs ``listdir.py --committee N --committee-probe``)
  Windows are aligned to the list host's period clock (t0, --ref-period). At the start of each window the relay asks
  ``GET /committee?pos=..&fp=..&w=..`` whether it holds seats in the current period (seats for period P+1 are drawn
  by the host at the start of P, so members know one period ahead). Only members probe. Per window a member forms
    --cp-budget all : q = 1 for every successor, L(u) = mean reading/X_max (no importance weighting, no control
                      variate, no clipping);
    --cp-budget B   : q(u) = min(1, max(B·π̄(u), q_min)), L(u) = b + (X̄ − b)/q for probed u, b otherwise, with b the
                      member's own last reading of u (before it has one: the reference-weighted mean of its readings
                      this window), η·L clipped at −1 (as _cp_step without baseline_halflife);
  successors with no reading (late readings under lifetime timing, never-probed relays, itself) get the neutral loss
  Σ π̄ L / Σ π̄ over the successors that have one. Losses are summed over the member's windows of the period; at the
  period's end it POSTs /proposal = kl_project_bounds(π̄·exp(−η·mean L) normalised, e^−θp π̄, e^θp π̄) (θp =
  ``--theta-p``) over the reference's successor set (including itself). Clients sample the reference.
"""
import heapq
import json
import random
import socket
import threading
import time
import zlib

import numpy as np

from regretor.band import kl_project_bounds, normalize
from stem import CircStatus, StreamStatus
from stem.control import EventType, Listener

TERMINAL_STREAM = (StreamStatus.SUCCEEDED, StreamStatus.FAILED, StreamStatus.CLOSED, StreamStatus.DETACHED)


def add_args(ap):
    g = ap.add_argument_group("probe mode (--loss probe)")
    g.add_argument("--loss", choices=["self_report", "probe"], default="self_report",
                   help="self_report: published utilisation (S2, default, unchanged); probe: probe circuits")
    g.add_argument("--probe-timing", choices=["first_exchange", "lifetime"], default="first_exchange")
    g.add_argument("--echo", choices=["stream", "extend"], default="stream", help="timed exchange under lifetime")
    g.add_argument("--echo-target", default="127.0.0.1:1", help="address:port the last hop refuses (stream echo)")
    g.add_argument("--socks-port", type=int, default=19050, help="SocksPort to open if the relay has none")
    g.add_argument("--life-min", type=float, default=60.0)
    g.add_argument("--life-max", type=float, default=600.0)
    g.add_argument("--idle-min", type=float, default=5.0, help="first_exchange: close after U(idle-min, idle-max)")
    g.add_argument("--idle-max", type=float, default=60.0)
    g.add_argument("--budget", type=float, default=250.0, help="B in q(u) = min(1, max(B·ref(u), q_min))")
    g.add_argument("--q-min", type=float, default=0.002)
    g.add_argument("--x-max", type=float, default=10.0, help="reading cap X_max (s)")
    g.add_argument("--eta", type=float, default=0.3)
    g.add_argument("--gamma", type=float, default=0.05, help="earned-share budget γ")
    g.add_argument("--Gamma", type=float, default=3.0, help="earned-share budget cap Γ")
    g.add_argument("--no-budget", action="store_true", help="box upper bound e^θ·ref instead of the budget")
    g.add_argument("--theta-guard", type=float, default=0.25, help="band of guards' lists (over middles)")
    g.add_argument("--theta-middle", type=float, default=0.5, help="band of middles' lists (over exits)")
    g.add_argument("--committee-probe", action="store_true", help="only committee members probe and propose")
    g.add_argument("--cp-budget", default="250", help="committee members' budget B, or 'all'")
    g.add_argument("--theta-p", type=float, default=0.25, help="band of committee proposals around the reference")
    g.add_argument("--sync-wait", type=float, default=60.0,
                   help="committee mode: max s to wait at a period start for the host's new reference")
    g.add_argument("--probe-seed", type=int, default=None, help="default: derived from the fingerprint")


def log(**kw):
    print(json.dumps(kw, separators=(",", ":"), default=float), flush=True)


class Sched:
    """One scheduler thread per sidecar (a heap of timed calls) instead of one thread per timer: with lifetime
    timing a relay holds hundreds of probe circuits, and Shadow runs every thread of every process. Calls must be
    short (control-port commands); the stream echo, which waits up to X_max, runs in its own short-lived thread."""

    def __init__(self):
        self.h, self.n = [], 0
        self.cv = threading.Condition()
        threading.Thread(target=self._loop, daemon=True).start()

    def at(self, delay, fn, *args):
        with self.cv:
            self.n += 1
            heapq.heappush(self.h, (time.time() + max(0.0, delay), self.n, fn, args))
            self.cv.notify()

    def _loop(self):
        while True:
            with self.cv:
                while not self.h or self.h[0][0] > time.time():
                    self.cv.wait(None if not self.h else max(0.0, self.h[0][0] - time.time()))
                _, _, fn, args = heapq.heappop(self.h)
            try:
                fn(*args)
            except Exception as ex:  # noqa: BLE001 - keep the scheduler alive
                log(ev="sched_error", fn=getattr(fn, "__name__", "?"), err=str(ex)[:120], t=time.time())


SCHED = None


def timer(delay, fn, *args):
    global SCHED
    if SCHED is None:
        SCHED = Sched()
    SCHED.at(delay, fn, *args)


def spawn(fn, *args):
    threading.Thread(target=fn, args=args, daemon=True).start()


class Pos:
    """Learner state for one position (guard: list over middles; middle: list over exits)."""

    def __init__(self, name, succ, prior, theta, a):
        self.name, self.succ = name, list(succ)
        self.idx = {u: i for i, u in enumerate(self.succ)}
        self.m = len(self.succ)
        self.theta = theta
        self.prior = normalize(np.asarray(prior, float))
        self.ref = self.prior.copy()
        self.ref_period = None
        self.sigma = self.ref.copy()
        self.credit = np.full(self.m, a.Gamma)
        self.reset_acc()
        self.cp_acc = np.zeros(self.m)
        self.cp_nw = 0
        self.cp_period = None
        self.cp_base = np.full(self.m, np.nan)
        self.lists = {}          # middle u -> (succ, p) of u's posted list (guard position, for the probe's exit)

    def reset_acc(self):
        self.est = np.zeros(self.m)      # Σ X/(X_max q)
        self.xs = np.zeros(self.m)       # Σ X
        self.qs = np.zeros(self.m)       # Σ q
        self.n = np.zeros(self.m)        # number of readings

    def set_ref(self, ref):
        """Reference from the list host, on this position's successor set (missing -> floor, as PosLearner)."""
        pm = dict(zip(ref["succ"], ref["p"]))
        r = np.array([float(pm.get(u, 0.0)) for u in self.succ])
        if r.sum() > 0:
            self.ref = np.maximum(r / r.sum(), 1e-9)
            self.ref /= self.ref.sum()
        self.ref_period = ref.get("period")


class Prober:
    def __init__(self, a, ctl, me, vc, http_json):
        self.a, self.ctl, self.me, self.vc, self.http = a, ctl, me, vc, http_json
        seed = a.probe_seed if a.probe_seed is not None else zlib.crc32(me.encode())
        self.rng = random.Random(seed)
        self.nrng = np.random.default_rng(seed)
        self.lock = threading.RLock()
        self.probes = {}         # circ id -> probe dict
        self.early = {}          # circ id -> [(status, t, reason)] for events that arrived before EXTENDCIRCUIT returned
        self.echo_port = {}      # SOCKS source port -> echo dict
        self.echo_sid = {}       # stream id -> echo dict
        self.pos = {}
        self.stats = self.new_stats()
        self.cp = a.committee_probe
        self.cp_all = str(a.cp_budget).lower() == "all"
        tgt, port = a.echo_target.rsplit(":", 1)
        self.echo_addr = (tgt, int(port))
        self.socks = None
        # middle-position anchors for lifetime timing (two, so one always differs from u)
        cand, cum = vc.pos["middle"]
        w = np.diff(np.concatenate([[0.0], cum]))
        keep = [i for i, fp in enumerate(cand) if fp != me]
        ww = w[keep] / w[keep].sum()
        pick = self.nrng.choice(len(keep), size=min(2, len(keep)), replace=False, p=ww)
        self.anchors = [cand[keep[i]] for i in pick]

    @staticmethod
    def new_stats():
        return {"sent": 0, "read": 0, "x_max": 0, "extend_err": 0, "echo_err": 0, "open": 0, "cells_est": 0}

    # ------------------------------------------------------------------ tor set-up
    def setup_tor(self):
        a = self.a
        opts = {"__LeaveStreamsUnattached": "1", "__DisablePredictedCircuits": "1"}
        if a.probe_timing == "lifetime" and a.echo == "stream":
            opts["ClientRejectInternalAddresses"] = "0"
            cur = [s for s in (self.ctl.get_conf("SocksPort", multiple=True) or []) if s and s.split()[0] != "0"]
            if not cur:
                opts["SocksPort"] = f"127.0.0.1:{a.socks_port}"
        self.ctl.set_options(opts)
        if a.probe_timing == "lifetime" and a.echo == "stream":
            lst = self.ctl.get_listeners(Listener.SOCKS, [])   # [(addr, port)]
            self.socks = lst[0] if lst else ("127.0.0.1", a.socks_port)
        self.ctl.add_event_listener(self.on_circ, EventType.CIRC)
        self.ctl.add_event_listener(self.on_stream, EventType.STREAM)
        return opts

    # ------------------------------------------------------------------ readings
    def record(self, pr, X, status):
        """Store one reading (caller holds the lock). The reading goes into the window in which it arrives."""
        if pr["read"]:
            return
        pr["read"] = True
        X = float(min(max(X, 0.0), self.a.x_max))
        P = self.pos[pr["pos"]]
        i = P.idx[pr["u"]]
        P.est[i] += X / (self.a.x_max * pr["q"])
        P.xs[i] += X
        P.qs[i] += pr["q"]
        P.n[i] += 1
        self.stats["read"] += 1
        self.stats["x_max"] += int(X >= self.a.x_max)
        log(ev="probe", pos=pr["pos"], u=pr["u"], path=pr["path"], circ=pr["cid"], q=pr["q"], X=round(X, 4),
            status=status, timing=self.a.probe_timing, t_req=pr["t_req"], t_launch=pr["t_launch"],
            t_built=pr["t_built"], t_echo=pr.get("t_echo"), t_done=time.time(), win_sched=pr["win"])

    # ------------------------------------------------------------------ probe life cycle
    def launch(self, pos, u, path, q, win):
        a = self.a
        pr = {"pos": pos, "u": u, "path": path, "q": q, "win": win, "cid": None, "t_req": time.time(),
              "t_launch": None, "t_built": None, "read": False, "ended": False, "ours_close": False,
              "built": threading.Event(), "ext": threading.Event(), "t_ext": None, "echo_busy": False}
        try:
            cid = self.ctl.extend_circuit("0", path, await_build=False)
        except Exception as ex:  # noqa: BLE001 - e.g. no descriptor yet: no reading, counted
            with self.lock:
                self.stats["extend_err"] += 1
            log(ev="probe_extend_error", pos=pos, u=u, path=path, err=str(ex)[:100], t=time.time())
            return
        h = len(path)
        with self.lock:
            pr["cid"] = cid
            self.probes[cid] = pr
            self.stats["sent"] += 1
            # analytic cells on the prober's links and beyond: build h(h+1), DESTROY h, echo 2h (lifetime)
            self.stats["cells_est"] += h * (h + 1) + h + (2 * h if a.probe_timing == "lifetime" else 0)
            for st, t, reason in self.early.pop(cid, []):
                self._circ(pr, st, t, reason)
        timer(a.x_max - (time.time() - pr["t_req"]), self.build_timeout, pr)
        if a.probe_timing == "lifetime":
            life = self.rng.uniform(a.life_min, a.life_max)
            pr["life"] = life
            timer(self.rng.uniform(0.0, life), spawn, self.echo, pr)
            timer(life, self.close, pr)

    def build_timeout(self, pr):
        with self.lock:
            if pr["t_built"] is not None or pr["ended"]:
                return
            self.record(pr, self.a.x_max, "build_timeout")
            pr["ours_close"] = True
        self._close_circ(pr)

    def close(self, pr):
        with self.lock:
            if pr["ended"]:
                return
            if pr["echo_busy"]:                       # never cut an echo in flight
                timer(self.a.x_max + 1.0, self.close, pr)
                return
            pr["ours_close"] = True
        self._close_circ(pr)

    def _close_circ(self, pr):
        try:
            self.ctl.close_circuit(pr["cid"])
        except Exception:  # noqa: BLE001 - already gone
            pass

    def on_circ(self, ev):
        t = getattr(ev, "arrived_at", None) or time.time()
        with self.lock:
            pr = self.probes.get(ev.id)
            if pr is None:
                if ev.status == CircStatus.LAUNCHED or ev.id in self.early:
                    self.early.setdefault(ev.id, []).append((ev.status, t, str(ev.reason)))
                return
            self._circ(pr, ev.status, t, str(ev.reason))

    def _circ(self, pr, status, t, reason):
        """Circuit event for a probe (caller holds the lock)."""
        a = self.a
        if status == CircStatus.LAUNCHED:
            if pr["t_launch"] is None:
                pr["t_launch"] = t
        elif status == CircStatus.BUILT:
            if pr["t_built"] is None:
                pr["t_built"] = t
                pr["built"].set()
                if a.probe_timing == "first_exchange":
                    self.record(pr, t - (pr["t_launch"] or pr["t_req"]), "built")
                    timer(self.rng.uniform(a.idle_min, a.idle_max), self.close, pr)
        elif status == CircStatus.EXTENDED:
            if pr.get("ext_pending") and pr["t_ext"] is None:
                pr["t_ext"] = t
                pr["ext"].set()
        elif status in (CircStatus.FAILED, CircStatus.CLOSED):
            if pr["ended"]:
                return
            pr["ended"] = True
            if not pr["read"] and not pr["ours_close"]:
                self.record(pr, a.x_max, f"{status}:{reason}")
            pr["built"].set()
            pr["ext"].set()
            self.probes.pop(pr["cid"], None)
            log(ev="probe_end", circ=pr["cid"], pos=pr["pos"], u=pr["u"], status=str(status), reason=reason,
                ours=pr["ours_close"], t_launch=pr["t_launch"], t_built=pr["t_built"], t_end=t)

    # ------------------------------------------------------------------ lifetime echo
    def echo(self, pr):
        a = self.a
        with self.lock:
            if pr["ended"] or pr["read"]:
                return
            pr["echo_busy"] = True
        try:
            if not pr["built"].wait(a.x_max + 1.0):
                return                                    # build_timeout records X_max
            with self.lock:
                if pr["ended"] or pr["read"]:
                    return
            if a.echo == "extend":
                self._echo_extend(pr)
            else:
                self._echo_stream(pr)
        finally:
            with self.lock:
                pr["echo_busy"] = False

    def _echo_extend(self, pr):
        a = self.a
        y = next((x for x in self.anchors + list(self.vc.pos["middle"][0]) if x not in pr["path"] and x != self.me),
                 None)
        if y is None:
            return
        with self.lock:
            pr["ext_pending"] = True
            pr["t_echo"] = t0 = time.time()
        try:
            self.ctl.extend_circuit(pr["cid"], [y], await_build=False)
        except Exception as ex:  # noqa: BLE001
            with self.lock:
                self.stats["echo_err"] += 1
            log(ev="echo_error", circ=pr["cid"], kind="extend", err=str(ex)[:100], t=time.time())
            return
        pr["ext"].wait(a.x_max)
        with self.lock:
            if pr["t_ext"] is not None:
                self.record(pr, pr["t_ext"] - t0, "echo_extend")
            elif not pr["ended"]:
                self.record(pr, a.x_max, "echo_extend_timeout")

    def _echo_stream(self, pr):
        a = self.a
        e = {"cid": pr["cid"], "sid": None, "t_sent": None, "t_done": None, "final": None, "rr": None, "err": None,
             "sent": threading.Event(), "done": threading.Event()}
        s = None
        try:
            s = socket.create_connection(self.socks, timeout=10.0)
            with self.lock:
                self.echo_port[s.getsockname()[1]] = e
            s.sendall(b"\x05\x01\x00")
            if s.recv(2) != b"\x05\x00":
                raise RuntimeError("SOCKS5 greeting refused")
            ip, port = self.echo_addr
            s.sendall(b"\x05\x01\x00\x01" + socket.inet_aton(ip) + int(port).to_bytes(2, "big"))
            if not e["sent"].wait(10.0) or e["t_sent"] is None:
                raise RuntimeError(e["err"] or "stream never sent BEGIN")
            with self.lock:
                pr["t_echo"] = e["t_sent"]
            if e["done"].wait(a.x_max) and e["t_done"] is not None:
                with self.lock:
                    self.record(pr, e["t_done"] - e["t_sent"], f"echo:{e['final']}:{e['rr']}")
            else:
                with self.lock:
                    self.record(pr, a.x_max, "echo_timeout")
        except Exception as ex:  # noqa: BLE001 - local failure: no reading
            with self.lock:
                self.stats["echo_err"] += 1
            log(ev="echo_error", circ=pr["cid"], kind="stream", err=str(ex)[:100], t=time.time())
        finally:
            with self.lock:
                for k in [k for k, v in self.echo_port.items() if v is e]:
                    del self.echo_port[k]
            if e["sid"] is not None and e["final"] not in (StreamStatus.CLOSED, StreamStatus.FAILED):
                try:
                    self.ctl.close_stream(e["sid"])
                except Exception:  # noqa: BLE001
                    pass
            if s is not None:
                try:
                    s.close()
                except OSError:
                    pass

    def on_stream(self, ev):
        t = getattr(ev, "arrived_at", None) or time.time()
        st = ev.status
        if st in (StreamStatus.NEW, StreamStatus.NEWRESOLVE, StreamStatus.DETACHED) and ev.circ_id is None:
            with self.lock:
                e = self.echo_port.pop(ev.source_port, None) if st != StreamStatus.DETACHED else None
                mine = ev.id in self.echo_sid
                if e is not None:
                    e["sid"] = ev.id
                    self.echo_sid[ev.id] = e
            if e is not None:
                try:
                    self.ctl.attach_stream(ev.id, e["cid"])
                except Exception as ex:  # noqa: BLE001
                    e["err"] = f"attach: {str(ex)[:80]}"
                    e["sent"].set()
                return
            if not mine:
                try:                                       # not ours: let tor choose (we set __LeaveStreamsUnattached)
                    self.ctl.attach_stream(ev.id, "0")
                except Exception:  # noqa: BLE001
                    pass
                return
        with self.lock:
            e = self.echo_sid.get(ev.id)
            if e is None:
                return
            if st == StreamStatus.SENTCONNECT and e["t_sent"] is None:
                e["t_sent"] = t
                e["sent"].set()
            elif st in TERMINAL_STREAM:
                if e["t_done"] is None and e["t_sent"] is not None:
                    e["t_done"], e["final"], e["rr"] = t, str(st), str(ev.remote_reason or ev.reason)
                    e["done"].set()
                elif e["t_sent"] is None:
                    e["err"] = f"stream {st} before SENTCONNECT ({ev.reason})"
                    e["final"] = str(st)
                    e["sent"].set()
                if st in (StreamStatus.CLOSED, StreamStatus.FAILED):
                    e["final"] = st
                    self.echo_sid.pop(ev.id, None)

    def purge_early(self, older=60.0):
        now = time.time()
        with self.lock:
            for cid in [c for c, v in self.early.items() if now - v[0][1] > older]:
                del self.early[cid]

    # ------------------------------------------------------------------ scheduling
    def exit_for(self, P, u, ex_ref):
        """Exit for a guard's probe through middle u: from u's posted list, else the middle reference, else consensus."""
        lst = P.lists.get(u)
        if lst is not None:
            succ, p = lst
        elif ex_ref is not None:
            succ, p = ex_ref
        else:
            cand, cum = self.vc.pos["exit"]
            succ, p = cand, np.diff(np.concatenate([[0.0], cum]))
        p = np.array([0.0 if s in (u, self.me) else float(x) for s, x in zip(succ, p)])
        if p.sum() <= 0:
            return None
        return succ[int(self.nrng.choice(len(succ), p=p / p.sum()))]

    def q_of(self, P):
        if self.cp and self.cp_all:
            return np.ones(P.m)
        B = float(self.a.cp_budget) if self.cp else self.a.budget
        return np.minimum(1.0, np.maximum(B * P.ref, self.a.q_min))

    def schedule(self, P, t_start, t_end, win, ex_ref):
        """Draw this window's probes for position P and launch each at a uniform time in [t_start, t_end)."""
        q = self.q_of(P)
        hit = self.nrng.random(P.m) < q
        n = 0
        for i in np.flatnonzero(hit):
            u = P.succ[i]
            if u == self.me:
                continue
            if P.name == "guard":
                e = self.exit_for(P, u, ex_ref)
                if e is None:
                    continue
                path = [u, e]
            elif self.a.probe_timing == "lifetime":
                y = next((x for x in self.anchors if x != u), None)
                if y is None:
                    continue
                path = [u, y]
            else:
                path = [u]
            when = self.rng.uniform(t_start, t_end)
            timer(when - time.time(), self.launch, P.name, u, path, float(q[i]), win)
            n += 1
        return n


# ---------------------------------------------------------------------- learner steps
def hedge_step(P, est, a):
    """Non-committee window end (Algorithm 1): returns σ̃ and updates the credit with the window's reference."""
    lw = np.log(np.maximum(P.sigma, 1e-300)) - a.eta * est
    lw -= lw.max()
    tilde = normalize(np.exp(lw) * (P.sigma > 0))
    e = np.maximum(0.0, P.sigma / np.maximum(P.ref, 1e-300) - 1.0)
    P.credit = np.clip(P.credit + a.gamma - e, 0.0, a.Gamma)
    return tilde


def project(P, tilde, a):
    lo = np.exp(-P.theta) * P.ref
    if a.no_budget:
        hi = np.exp(P.theta) * P.ref
    else:
        hi = P.ref * (1.0 + np.minimum(np.exp(P.theta) - 1.0, P.credit + a.gamma))
    return kl_project_bounds(tilde, lo, hi)


def cp_window_loss(P, xs, qs, n, a, cp_all):
    """One window of a committee member's losses (mirrors PaperRegreTor._cp_step, baseline_halflife unset)."""
    has = n > 0
    X = np.where(has, xs / np.maximum(n, 1) / a.x_max, np.nan)
    ref = P.ref
    if cp_all:
        L = X
    else:
        q = np.where(has, qs / np.maximum(n, 1), 1.0)
        den = np.sum(np.where(np.isnan(X), 0.0, ref))
        rowm = np.nansum(X * ref) / max(den, 1e-300)
        b = np.where(np.isnan(P.cp_base), rowm, P.cp_base)
        L = np.where(np.isnan(X), b, b + (X - b) / q)
        L = np.maximum(L, -1.0 / a.eta)
        P.cp_base = np.where(np.isnan(X), P.cp_base, X)
    den = np.sum(np.where(np.isnan(L), 0.0, ref))
    neutral = np.nansum(L * ref) / max(den, 1e-300)
    return np.where(np.isnan(L), neutral, L), int(has.sum())


def cp_proposal(P, a):
    lw = np.log(np.maximum(P.ref, 1e-300)) - a.eta * P.cp_acc / max(P.cp_nw, 1)
    lw -= lw.max()
    tilde = normalize(np.exp(lw))
    return kl_project_bounds(tilde, np.exp(-a.theta_p) * P.ref, np.exp(a.theta_p) * P.ref)


def kl(p, r):
    s = p > 0
    return float(np.sum(p[s] * np.log(p[s] / np.maximum(r[s], 1e-300))))


# ---------------------------------------------------------------------- main loop
def run(a, ctl, me, lg, vc, myflags, http_json):
    pr = Prober(a, ctl, me, vc, http_json)
    opts = pr.setup_tor()

    def weights(pos, include_self):
        cand, cum = vc.pos[pos]
        w = np.diff(np.concatenate([[0.0], cum]))
        keep = [i for i, fp in enumerate(cand) if include_self or fp != me]
        return [cand[i] for i in keep], w[keep]

    def own_weight(pos):
        cand, cum = vc.pos[pos]
        w = np.diff(np.concatenate([[0.0], cum]))
        return float(w[cand.index(me)]) if me in cand else 0.0

    # guard position: list over middles; middle position: list over exits (committee mode: the reference's whole
    # successor set, including the relay itself, which then gets the neutral loss)
    if "Guard" in myflags:
        pr.pos["guard"] = Pos("guard", *weights("middle", pr.cp), a.theta_guard, a)
    if me in vc.pos["middle"][0]:
        pr.pos["middle"] = Pos("middle", *weights("exit", pr.cp), a.theta_middle, a)
    my_w = {"guard": own_weight("guard"), "middle": own_weight("middle")}
    log(ev="start", self=me, flags=sorted(myflags), serves=sorted(pr.pos), mode="probe", timing=a.probe_timing,
        echo=a.echo if a.probe_timing == "lifetime" else None, window=a.window, eta=a.eta, x_max=a.x_max,
        budget=a.budget, q_min=a.q_min, theta_guard=a.theta_guard, theta_middle=a.theta_middle,
        committee_probe=pr.cp, cp_budget=a.cp_budget, theta_p=a.theta_p, anchors=pr.anchors,
        socks=pr.socks, tor_opts=opts, own_w=my_w, t=time.time())

    def get(path):
        return http_json(f"{a.listdir}{path}")

    def fetch_ref(P, out):
        try:
            P.set_ref(get(f"/ref?pos={P.name}"))
        except Exception as ex:  # noqa: BLE001 - 404 until the first lists/proposals arrive: keep the prior
            out[f"ref_err_{P.name}"] = str(ex)[:60]

    def fetch_ex_ref(out):
        try:
            r = get("/ref?pos=middle")
            return r["succ"], r["p"]
        except Exception:  # noqa: BLE001
            return None

    # committee mode: align windows to the host's period clock
    t0, T = None, None
    if pr.cp:
        while t0 is None:
            try:
                p0 = next(iter(pr.pos), "guard")
                c = get(f"/committee?pos={p0}&fp={me}&w={my_w[p0]}")
                t0, T = float(c["t0"]), float(c["ref_period"])
            except Exception:  # noqa: BLE001
                time.sleep(10)
        per = max(1, int(round(T / a.window)))
        if abs(per * a.window - T) > 1e-6:
            log(ev="warn", msg=f"window {a.window} does not divide ref period {T}; using {T / per}")
        W = T / per
    else:
        W, per = a.window, 1

    bw_w = 0
    win = 0
    last = time.time()

    def start_window(t_start, t_end, out):
        """Fetch the reference (and committee seats) and schedule this window's probes."""
        ex_ref = fetch_ex_ref(out) if "guard" in pr.pos else None
        lists = {}
        if "guard" in pr.pos and not pr.cp:
            try:
                lists = get("/lists?pos=middle")
            except Exception:  # noqa: BLE001
                lists = {}
        for name, P in pr.pos.items():
            if name == "guard":
                P.lists = {u: (r["succ"], r["p"]) for u, r in lists.items()}
            if not pr.cp and win == 0:
                fetch_ref(P, out)                         # later windows fetch it at the end of the previous one
            if pr.cp:
                c = {}
                try:
                    c = get(f"/committee?pos={name}&fp={me}&w={my_w[name]}")
                except Exception as ex:  # noqa: BLE001
                    out[f"committee_err_{name}"] = str(ex)[:60]
                period = c.get("period")
                # wait (bounded) until the host has aggregated the previous period's proposals
                deadline = time.time() + a.sync_wait
                while period is not None and c.get("ref_valid_for") is not None and c["ref_valid_for"] < period \
                        and time.time() < deadline:
                    time.sleep(5)
                    try:
                        c = get(f"/committee?pos={name}&fp={me}&w={my_w[name]}")
                    except Exception:  # noqa: BLE001
                        break
                fetch_ref(P, out)
                seats = int(c.get("seats", 0))
                if P.cp_period != period:                 # a new period: start a fresh accumulation
                    P.cp_acc[:] = 0.0
                    P.cp_nw = 0
                    P.cp_period = period
                P.cp_seats = seats
                out[name + "_seats"] = {"period": period, "seats": seats, "next": c.get("next_seats")}
                if seats > 0:
                    out[name + "_scheduled"] = pr.schedule(P, time.time(), t_end, win, ex_ref)
            else:
                out[name + "_scheduled"] = pr.schedule(P, t_start, t_end, win, ex_ref)

    def sleep_until(tb):
        nonlocal bw_w
        while True:
            now = time.time()
            if now >= tb:
                return
            time.sleep(min(10.0, tb - now))
            with lg.lock:                                 # drain the CELL_STATS/BW logger (keeps memory bounded)
                bw_w += lg.bw_w
                lg.new_map = {}
                lg.reset()

    now = time.time()
    if pr.cp:
        k = int((now - t0) // W)
        t_end = t0 + (k + 1) * W
    else:
        t_end = now + W
    out0 = {"ev": "win_start", "self": me, "t": now}
    start_window(now, t_end, out0)
    log(**out0)
    while True:
        sleep_until(t_end)
        now = time.time()
        with pr.lock:
            acc = {nm: (P.est, P.xs, P.qs, P.n) for nm, P in pr.pos.items()}
            for P in pr.pos.values():
                P.reset_acc()                             # readings from now on go into the next window
            st, pr.stats = pr.stats, Prober.new_stats()
            st["open"] = len(pr.probes)
        pr.purge_early()
        util = min(2.0, bw_w / max(now - last, 1e-9) / a.rate)
        out = {"ev": "win", "self": me, "t": now, "win": win, "util": util, "bw_w": bw_w, "probe": st}
        bw_w = 0
        last = now
        # committee mode: the window that just ended is the last of its reference period
        period_end = pr.cp and int(round((t_end - t0) / W)) % per == 0
        for name, P in pr.pos.items():
            est, xs, qs, n = acc[name]
            o = {"m": P.m, "n_read": int((n > 0).sum()), "n_readings": int(n.sum())}
            if n.sum() > 0:
                X = xs[n > 0] / n[n > 0]
                o.update(mean_X=float(X.mean()), median_X=float(np.median(X)))
            if pr.cp:
                if getattr(P, "cp_seats", 0) > 0:
                    L, nr = cp_window_loss(P, xs, qs, n, a, pr.cp_all)
                    P.cp_acc += L
                    P.cp_nw += 1
                    o["mean_loss"] = float(np.sum(P.ref * L))
                if period_end and P.cp_nw > 0 and getattr(P, "cp_seats", 0) > 0:
                    prop = cp_proposal(P, a)
                    try:
                        r = http_json(f"{a.listdir}/proposal", {"fp": me, "pos": name, "period": P.cp_period,
                                                               "succ": P.succ, "p": prop.tolist(), "w": my_w[name]})
                        o["proposal_ok"] = bool(r.get("ok"))
                    except Exception as ex:  # noqa: BLE001
                        o["proposal_err"] = str(ex)[:60]
                    o.update(proposed_period=P.cp_period, kl_prop_ref=kl(prop, P.ref), nw=P.cp_nw,
                             max_ratio=float((prop / P.ref).max()), min_ratio=float((prop / P.ref).min()))
                    P.cp_acc[:] = 0.0
                    P.cp_nw = 0
            else:
                tilde = hedge_step(P, est, a)
                fetch_ref(P, out)
                P.sigma = project(P, tilde, a)
                try:
                    http_json(f"{a.listdir}/list", {"fp": me, "pos": name, "succ": P.succ, "p": P.sigma.tolist(),
                                                     "w": my_w[name]})
                except Exception as ex:  # noqa: BLE001
                    out[f"post_err_{name}"] = str(ex)[:60]
                o.update(kl_ref=kl(P.sigma, P.ref), max_ratio_to_ref=float((P.sigma / P.ref).max()),
                         min_ratio_to_ref=float((P.sigma / P.ref).min()), credit_mean=float(P.credit.mean()))
            out[name] = o
        win += 1
        t_start = t_end
        t_end = t_start + W
        start_window(time.time(), t_end, out)
        print(json.dumps(out, separators=(",", ":"), default=str), flush=True)
