#!/usr/bin/env python3
"""List directory host for Balance-RegreTor in Shadow (SHADOW_DESIGN.md §4, "shared list host" variant).

Relays POST their current list; clients GET lists and the reference. Runs as its own Shadow host
(reachable by hostname), over the simulated network but outside Tor.

  POST /list   {"fp", "pos": "guard"|"middle", "succ": [fp...], "p": [...]}      (one list per relay+pos)
  GET  /lists?pos=guard    {fp: {"succ", "p", "t"}}
  GET  /ref?pos=guard      {"succ": [...], "p": [...], "t": ..., "n_lists": k}
The reference for a position is the coordinate-wise median (regretor.band.median_reference) over all
lists posted for it, on the union of successors (missing entries count as 0), recomputed every
--href seconds (the hourly H_ref, shortened for short runs). This is the default and is unchanged.

Committee reference (opt-in, ``--committee N``; then ``--ref-period`` replaces ``--href``). Periods are
[t0 + P·T, t0 + (P+1)·T), T = --ref-period (default 300 s), t0 = the host's start time. Seats: N draws with
replacement (numpy, --seed), guard position ∝ the guard's consensus weight (``--weights`` JSON file, else the
weight ``w`` the relay reports from the public consensus with its list/query), middle position ∝ the relay's
current share in the middle reference (the guard-position reference; before one exists: --weights / reported w).
Aggregate (``--aggregate``): seat-weighted coordinate-wise median (regretor.band.weighted_median_reference) or
seat-weighted trimmed mean dropping --trim (25 %) of the seat weight at each end
(regretor.band.weighted_trimmed_mean_reference), over the union of successors, rescaled to sum to one.
  * ``--committee N`` alone: at every period boundary, seats are drawn among the relays that have posted a list for
    the position and the aggregate of their lists is the new reference.
  * ``--committee N --committee-probe``: seats for period P+1 are drawn at the start of P (members know one period
    ahead). Only members probe (s_relay.py --loss probe --committee-probe). At the end of P each member POSTs a
    proposal; at t0 + (P+1)·T + --grace the seat-weighted aggregate of the proposals of P's members is the
    reference for P+1 (unchanged if no member proposed). The first committee acts once relays have registered
    (with --weights, from period 0; otherwise relays become eligible after their first /committee query).
  Whenever full lists exist (relays posted /list for the position), every aggregation also logs the committee
  aggregate's relative error against the median of all lists: median over successors with full > 0 of
  |committee − full| / full, and the L1 distance.

  GET  /committee?pos=guard&fp=FP[&w=W]  {"t0", "ref_period", "period", "seats", "next_seats", "ref_valid_for",
                                          "committee_size", "committee_probe"}   (also registers FP as a candidate)
  POST /proposal {"fp", "pos", "period", "succ", "p"[, "w"]}   (accepted only from members of that period)
  GET  /ref?pos=..  additionally carries "period" (the period it is valid for) in committee mode.
Weights file: {"guard": {fp: w}, "middle": {fp: w}} or a flat {fp: w} (used for the guard position).
"""
import argparse
import json
import sys
import threading
import time
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from urllib.parse import parse_qs, urlparse

import numpy as np

sys.path.insert(0, "/work/hdd/bdpr/vmattoo2/tor-shadow/repo")
from regretor.band import median_reference, weighted_median_reference  # noqa: E402

LOCK = threading.Lock()
LISTS = {"guard": {}, "middle": {}}
REF = {"guard": None, "middle": None}
UTIL = {}                      # fp -> self-reported utilisation (S2)
COUNTS = {}                    # request path -> count (list/reference downloads for S5)
# committee mode (opt-in)
CFG = {"committee": None}      # filled in main(): committee, cp, agg, trim, T, t0, grace
KNOWN = {"guard": {}, "middle": {}}            # fp -> reported position weight (registered candidates)
WEIGHTS = {"guard": {}, "middle": {}}          # --weights file
SEATS = {"guard": {}, "middle": {}}            # period -> {fp: seats}
PROPS = {"guard": {}, "middle": {}}            # period -> {fp: {"succ", "p", "t"}}
REF_VALID = {"guard": 0, "middle": 0}          # period the current reference is valid for (committee-probe;
                                               # period 0 uses the initial reference: none, i.e. the prior)
CUR = {"period": 0}
RNG = None


def recompute():
    with LOCK:
        for pos, lists in LISTS.items():
            if not lists:
                continue
            succ = sorted({u for r in lists.values() for u in r["succ"]})
            idx = {u: i for i, u in enumerate(succ)}
            M = np.zeros((len(lists), len(succ)))
            for row, r in enumerate(lists.values()):
                for u, p in zip(r["succ"], r["p"]):
                    M[row, idx[u]] = p
            REF[pos] = {"succ": succ, "p": median_reference(M).tolist(), "t": time.time(), "n_lists": len(lists)}
            print(json.dumps({"ev": "ref", "pos": pos, "n_lists": len(lists), "m": len(succ), "t": time.time()}),
                  flush=True)


class H(BaseHTTPRequestHandler):
    def log_message(self, *a):
        pass

    def _send(self, obj, code=200):
        b = json.dumps(obj).encode()
        self.send_response(code)
        self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(b)))
        self.end_headers()
        self.wfile.write(b)

    def do_POST(self):
        r = json.loads(self.rfile.read(int(self.headers["Content-Length"])))
        path = urlparse(self.path).path
        with LOCK:
            COUNTS["POST " + path] = COUNTS.get("POST " + path, 0) + 1
            if path == "/util":
                UTIL[r["fp"]] = r["util"]
        if path == "/util":
            return self._send({"ok": True})
        if path == "/proposal":
            return self._send(post_proposal(r))
        with LOCK:
            if "w" in r and r.get("pos") in KNOWN:
                KNOWN[r["pos"]][r["fp"]] = float(r["w"])
            LISTS[r["pos"]][r["fp"]] = {"succ": r["succ"], "p": r["p"], "t": time.time()}
            first = REF[r["pos"]] is None
        if first:
            if CFG["committee"] is None:
                recompute()
            elif not CFG["cp"]:
                committee_lists(r["pos"])     # committee-probe: the reference comes from proposals only
        self._send({"ok": True})

    def do_GET(self):
        u = urlparse(self.path)
        qs = parse_qs(u.query)
        pos = qs.get("pos", ["guard"])[0]
        if u.path == "/committee":
            with LOCK:
                key = f"GET /committee?pos={pos}"
                COUNTS[key] = COUNTS.get(key, 0) + 1
            if CFG["committee"] is None or pos not in KNOWN:
                return self._send({"err": "committee mode off"}, 404)
            return self._send(committee_info(pos, qs.get("fp", [""])[0], qs.get("w", [None])[0]))
        with LOCK:
            key = f"GET {u.path}?pos={pos}" if u.path != "/util" else "GET /util"
            COUNTS[key] = COUNTS.get(key, 0) + 1
            if u.path == "/util":
                return self._send(UTIL)
            if u.path == "/lists":
                return self._send(LISTS.get(pos, {}))
            if u.path == "/ref":
                return self._send(REF.get(pos) or {}, 200 if REF.get(pos) else 404)
        self._send({"err": "not found"}, 404)


# ---------------------------------------------------------------------------------------- committee mode
def _matrix(rows):
    """rows: {fp: {"succ", "p"}} -> (fps, succ, M) on the union of successors (missing entries 0)."""
    fps = sorted(rows)
    succ = sorted({x for f in fps for x in rows[f]["succ"]})
    idx = {x: i for i, x in enumerate(succ)}
    M = np.zeros((len(fps), len(succ)))
    for k, f in enumerate(fps):
        for x, p in zip(rows[f]["succ"], rows[f]["p"]):
            M[k, idx[x]] = p
    return fps, succ, M


def _aggregate(M, w):
    if CFG["agg"] == "trimmed_mean":
        from regretor.band import weighted_trimmed_mean_reference
        return weighted_trimmed_mean_reference(M, w, CFG["trim"])
    return weighted_median_reference(M, w)


def _seat_weights(pos, cands):
    """Caller holds LOCK. Guard position: consensus weight; middle position: share in the middle reference."""
    def fallback(f):
        return float(WEIGHTS[pos].get(f, KNOWN[pos].get(f, 0.0)) or 0.0)
    if pos == "middle" and REF["guard"] is not None:
        share = dict(zip(REF["guard"]["succ"], REF["guard"]["p"]))
        w = np.array([float(share.get(f, 0.0)) for f in cands])
        if w.sum() > 0:
            return w
    return np.array([fallback(f) for f in cands])


def _draw(pos, cands):
    """Caller holds LOCK. N seats with replacement ∝ seat weight -> {fp: seats}."""
    cands = sorted(cands)
    if not cands:
        return {}
    w = _seat_weights(pos, cands)
    if w.sum() <= 0:
        w = np.ones(len(cands))
    k = np.bincount(RNG.choice(len(cands), size=CFG["committee"], p=w / w.sum()), minlength=len(cands))
    return {f: int(c) for f, c in zip(cands, k) if c > 0}


def _relerr(new_succ, new_p, pos, out):
    """Caller holds LOCK. Committee aggregate vs the median of all posted lists (when full lists exist)."""
    if not LISTS[pos]:
        return
    _, succ, M = _matrix(LISTS[pos])
    full = median_reference(M)
    nm = dict(zip(new_succ, new_p))
    new = np.array([float(nm.get(x, 0.0)) for x in succ])
    sup = full > 0
    out["relerr_vs_full"] = float(np.median(np.abs(new[sup] - full[sup]) / full[sup])) if sup.any() else None
    out["l1_vs_full"] = float(np.abs(new - full).sum())
    out["n_full_lists"] = len(LISTS[pos])


def committee_info(pos, fp, w):
    with LOCK:
        if fp and w is not None:
            try:
                KNOWN[pos][fp] = float(w)
            except ValueError:
                pass
        elif fp and fp not in KNOWN[pos]:
            KNOWN[pos][fp] = 0.0
        P = CUR["period"]
        return {"t0": CFG["t0"], "ref_period": CFG["T"], "period": P,
                "seats": SEATS[pos].get(P, {}).get(fp, 0), "next_seats": SEATS[pos].get(P + 1, {}).get(fp, 0),
                "ref_valid_for": REF_VALID[pos], "committee_size": CFG["committee"],
                "committee_probe": CFG["cp"]}


def post_proposal(r):
    with LOCK:
        pos, P, fp = r.get("pos"), int(r.get("period", -1)), r.get("fp")
        if pos not in PROPS or not CFG["cp"]:
            return {"ok": False, "err": "not in committee-probe mode"}
        if SEATS[pos].get(P, {}).get(fp, 0) <= 0:
            COUNTS["proposal_rejected"] = COUNTS.get("proposal_rejected", 0) + 1
            return {"ok": False, "err": "not a member of that period"}
        if "w" in r:
            KNOWN[pos][fp] = float(r["w"])
        PROPS[pos].setdefault(P, {})[fp] = {"succ": r["succ"], "p": r["p"], "t": time.time()}
        return {"ok": True}


def committee_lists(pos):
    """--committee N without --committee-probe: seats among relays with a posted list, aggregate their lists."""
    with LOCK:
        lists = dict(LISTS[pos])
        if not lists:
            return
        seats = _draw(pos, list(lists))
        rows = {f: lists[f] for f in seats}
        fps, succ, M = _matrix(rows)
        new = _aggregate(M, np.array([seats[f] for f in fps], float))
        P = CUR["period"]
        REF[pos] = {"succ": succ, "p": new.tolist(), "t": time.time(), "n_lists": len(lists), "period": P,
                    "n_members": len(fps), "seats": int(sum(seats.values()))}
        out = {"ev": "ref", "mode": "committee", "pos": pos, "period": P, "n_lists": len(lists),
               "n_members": len(fps), "agg": CFG["agg"], "m": len(succ), "t": time.time()}
        _relerr(succ, new.tolist(), pos, out)
    print(json.dumps(out), flush=True)


def committee_proposals(pos, P):
    """--committee-probe: the aggregate of period P's members' proposals is the reference for period P + 1."""
    with LOCK:
        props = PROPS[pos].pop(P, {})
        seats = SEATS[pos].get(P, {})
        rows = {f: props[f] for f in props if seats.get(f, 0) > 0}
        out = {"ev": "ref", "mode": "committee_probe", "pos": pos, "from_period": P, "valid_for": P + 1,
               "n_members": len(seats), "seats": int(sum(seats.values())), "n_proposals": len(rows),
               "seats_proposed": int(sum(seats[f] for f in rows)), "agg": CFG["agg"], "t": time.time()}
        if rows:
            fps, succ, M = _matrix(rows)
            new = _aggregate(M, np.array([seats[f] for f in fps], float))
            REF[pos] = {"succ": succ, "p": new.tolist(), "t": time.time(), "n_lists": len(rows), "period": P + 1}
            out["m"] = len(succ)
            _relerr(succ, new.tolist(), pos, out)
        elif REF[pos] is not None:
            REF[pos] = dict(REF[pos], period=P + 1)
        REF_VALID[pos] = P + 1
        for old in [k for k in SEATS[pos] if k < P - 1]:
            del SEATS[pos][old]
        for old in [k for k in PROPS[pos] if k < P - 1]:
            del PROPS[pos][old]
    print(json.dumps(out), flush=True)


def draw_cp_seats(P):
    """Seats for period P (committee-probe), among registered candidates and the --weights file."""
    with LOCK:
        for pos in ("guard", "middle"):
            cands = set(KNOWN[pos]) | set(WEIGHTS[pos])
            SEATS[pos][P] = _draw(pos, cands)
            out = {"ev": "seats", "pos": pos, "period": P, "n_cands": len(cands), "n_members": len(SEATS[pos][P]),
                   "seats": SEATS[pos][P], "t": time.time()}
            print(json.dumps(out), flush=True)


def committee_loop(a):
    t0, T = CFG["t0"], CFG["T"]
    due = []                                        # (time, pos, period) aggregations of proposals
    if CFG["cp"]:
        draw_cp_seats(0)
        draw_cp_seats(1)
    last_stats = time.time()
    while True:
        time.sleep(5)
        now = time.time()
        P = int((now - t0) // T)
        while CUR["period"] < P:
            with LOCK:
                CUR["period"] += 1
            Q = CUR["period"]
            if CFG["cp"]:
                draw_cp_seats(Q + 1)                # seats for the NEXT period, drawn at the start of this one
                due.append((t0 + Q * T + CFG["grace"], Q - 1))
            else:
                for pos in ("guard", "middle"):
                    committee_lists(pos)
        for d in [d for d in due if d[0] <= now]:
            due.remove(d)
            for pos in ("guard", "middle"):
                committee_proposals(pos, d[1])
        if now - last_stats >= 60:
            last_stats = now
            with LOCK:
                print(json.dumps({"ev": "stats", "period": CUR["period"], "n_guard": len(LISTS["guard"]),
                                  "n_middle": len(LISTS["middle"]), "known_guard": len(KNOWN["guard"]),
                                  "known_middle": len(KNOWN["middle"]), "ref_valid": REF_VALID,
                                  "counts": COUNTS, "t": now}), flush=True)


def main():
    global RNG
    ap = argparse.ArgumentParser()
    ap.add_argument("--port", type=int, default=8080)
    ap.add_argument("--href", type=float, default=600.0)
    ap.add_argument("--committee", type=int, default=None, help="committee size N (default off: all-lists median)")
    ap.add_argument("--committee-probe", action="store_true", help="seats one period ahead; members' proposals")
    ap.add_argument("--aggregate", choices=["median", "trimmed_mean"], default="median")
    ap.add_argument("--trim", type=float, default=0.25, help="trimmed mean: seat weight dropped at each end")
    ap.add_argument("--ref-period", type=float, default=300.0, help="committee mode: reference period (s)")
    ap.add_argument("--grace", type=float, default=20.0, help="committee-probe: wait for proposals after a period")
    ap.add_argument("--weights", default=None, help="JSON file of consensus weights (see module docstring)")
    ap.add_argument("--seed", type=int, default=0, help="committee seat draws")
    a = ap.parse_args()
    if a.committee_probe and a.committee is None:
        ap.error("--committee-probe needs --committee N")
    ThreadingHTTPServer.request_queue_size = 1024  # default backlog 5 drops most of 200 clients' first fetch
    if a.committee is not None:
        RNG = np.random.default_rng(a.seed)
        CFG.update(committee=a.committee, cp=a.committee_probe, agg=a.aggregate, trim=a.trim, T=a.ref_period,
                   t0=time.time(), grace=a.grace)
        if a.weights:
            wj = json.load(open(a.weights))
            if "guard" in wj or "middle" in wj:
                for pos in ("guard", "middle"):
                    WEIGHTS[pos] = {k: float(v) for k, v in wj.get(pos, {}).items()}
            else:
                WEIGHTS["guard"] = {k: float(v) for k, v in wj.items()}
    srv = ThreadingHTTPServer(("0.0.0.0", a.port), H)
    threading.Thread(target=srv.serve_forever, daemon=True).start()
    if a.committee is not None:
        print(json.dumps({"ev": "start", "port": a.port, "committee": a.committee, "committee_probe": a.committee_probe,
                          "aggregate": a.aggregate, "trim": a.trim, "ref_period": a.ref_period, "grace": a.grace,
                          "weights": a.weights, "n_weights": {k: len(v) for k, v in WEIGHTS.items()},
                          "seed": a.seed, "t0": CFG["t0"], "t": time.time()}), flush=True)
        return committee_loop(a)
    print(json.dumps({"ev": "start", "port": a.port, "href": a.href, "t": time.time()}), flush=True)
    last = time.time()
    while True:
        time.sleep(60)
        if time.time() - last >= a.href:
            recompute()
            last = time.time()
        with LOCK:
            print(json.dumps({"ev": "stats", "n_guard": len(LISTS["guard"]), "n_middle": len(LISTS["middle"]),
                              "n_util": len(UTIL), "counts": COUNTS, "t": time.time()}), flush=True)


if __name__ == "__main__":
    main()
