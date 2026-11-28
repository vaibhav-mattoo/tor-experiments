"""Anonymity band: reference lists and the client-side squeeze."""
import numpy as np


def normalize(p, axis=-1):
    s = p.sum(axis=axis, keepdims=True)
    return np.divide(p, s, out=np.zeros_like(p, dtype=float), where=s > 0)


def squeeze(pi, ref, theta, tol=1e-12, max_iter=500):
    """Client-side squeeze, literally as specified: σ(u) ∝ min(max(π(u), e^-θ π̄(u)), e^θ π̄(u)),
    iterated clip-and-renormalise until stable. Works on (m,) or (C, m)."""
    pi = np.asarray(pi, float)
    lo = np.exp(-theta) * ref
    hi = np.exp(theta) * ref
    s = np.atleast_2d(normalize(np.clip(pi, lo, hi))).copy()
    lo2 = np.broadcast_to(np.atleast_2d(lo), s.shape)
    hi2 = np.broadcast_to(np.atleast_2d(hi), s.shape)
    active = np.arange(s.shape[0])
    for _ in range(max_iter):
        new = normalize(np.clip(s[active], lo2[active], hi2[active]))
        delta = np.abs(new - s[active]).max(axis=1)
        s[active] = new
        active = active[delta > tol]
        if active.size == 0:
            break
    return s[0] if np.ndim(pi) == 1 else s


def kl_project(pi, ref, theta, tol=1e-11, max_iter=100):
    """KL projection of π onto the band {σ: e^-θ π̄ ≤ σ ≤ e^θ π̄, Σσ = 1}: σ = clip(λπ, lo, hi) with
    λ such that Σσ = 1. g(λ) = Σ_u clip(λπ_u, lo_u, hi_u) is monotone piecewise linear; solved per row
    by Newton steps safeguarded by bisection. Used as the learners' mirror-descent projection.
    (It differs slightly from the literal clip-and-renormalise fixed point used by clients: entries
    clipped at the top in the first pass may end strictly inside the band there.)"""
    pi = np.asarray(pi, float)
    single = pi.ndim == 1
    P = np.atleast_2d(pi)
    P = P / np.maximum(P.sum(axis=1, keepdims=True), 1e-300)
    ref = np.asarray(ref, float)
    # entries with π_u = 0 are handled as the limit of π + ε π̄ (ε → 0), so the problem is always
    # feasible (otherwise skewed lists with zeros would need λ = ∞)
    P = P + 1e-12 * np.atleast_2d(ref)
    lo = np.broadcast_to(np.exp(-theta) * np.atleast_2d(ref), P.shape)
    hi = np.broadcast_to(np.exp(theta) * np.atleast_2d(ref), P.shape)
    C = P.shape[0]
    if lo.shape[0] == 1 or np.ndim(ref) == 1:
        lo, hi = lo[0], hi[0]  # (m,) vectors broadcast against (C, m): no per-row copies
    lam = np.ones(C)
    a = np.zeros(C)                # bracket: g(a) <= 1 <= g(b)
    b = np.full(C, np.inf)
    for _ in range(max_iter):
        x = lam[:, None] * P
        g = np.clip(x, lo, hi).sum(axis=1)
        slope = np.where((x > lo) & (x < hi), P, 0.0).sum(axis=1)
        err = g - 1.0
        if np.all(np.abs(err) <= tol):
            break
        below = err < 0
        a = np.where(below, np.maximum(a, lam), a)
        b = np.where(~below, np.minimum(b, lam), b)
        with np.errstate(divide="ignore", invalid="ignore"):
            newton = lam - err / slope
        bis = np.where(np.isfinite(b), 0.5 * (a + b), 2.0 * np.maximum(lam, 1e-300))
        ok = (slope > 0) & (newton > a) & ((newton < b) | ~np.isfinite(b))
        lam = np.where(np.abs(err) <= tol, lam, np.where(ok, newton, bis))
    S = np.clip(lam[:, None] * P, lo, hi)
    S /= S.sum(axis=1, keepdims=True)
    return S[0] if single else S


def clip_mass(pi, sigma):
    """½‖σ − π‖₁ per list."""
    return 0.5 * np.abs(np.asarray(sigma) - np.asarray(pi)).sum(axis=-1)


def median_reference(lists, floor=0.0):
    """Coordinate-wise median over posted lists (rows), renormalised."""
    med = np.median(lists, axis=0)
    if floor > 0:
        med = np.maximum(med, floor * med.sum() / med.size)
    return normalize(med)


def sampled_reference(lists, r, rng, n_refs=1):
    """Decentralised reference: median of r lists drawn at random from the pool (n_refs draws)."""
    C = lists.shape[0]
    out = np.empty((n_refs, lists.shape[1]))
    for i in range(n_refs):
        idx = rng.choice(C, size=min(r, C), replace=False)
        out[i] = median_reference(lists[idx])
    return out


# ----------------------------------------------------------------------------- general per-successor bounds
def band_bounds(ref, theta_down, theta_up, min_share=0.0):
    """Bounds of the (possibly asymmetric) band used by regretor_v2:
    ℓ_u = e^-θ_down·π̄(u) and h_u = min(1, e^θ_up·π̄(u)) for π̄(u) ≥ min_share; ℓ_u = 0 below the
    cutoff, so no floor traffic is forced onto relays whose reference share is negligible."""
    ref = np.asarray(ref, float)
    lo = np.exp(-theta_down) * ref
    lo = np.where(ref < min_share, 0.0, lo)
    hi = np.minimum(1.0, np.exp(theta_up) * ref)
    return lo, hi


def kl_project_bounds(pi, lo, hi, tol=1e-11, max_iter=100):
    """KL projection onto {σ: lo ≤ σ ≤ hi, Σσ = 1}: σ = clip(λπ, lo, hi), λ by safeguarded Newton.
    Same algorithm as ``kl_project`` with arbitrary per-successor bounds (1-D or per-row 2-D)."""
    pi = np.asarray(pi, float)
    single = pi.ndim == 1
    P = np.atleast_2d(pi)
    P = P / np.maximum(P.sum(axis=1, keepdims=True), 1e-300)
    lo = np.asarray(lo, float)
    hi = np.asarray(hi, float)
    P = P + 1e-12 * np.atleast_2d(hi)  # zero entries: limit of π + ε·h (keeps the problem feasible)
    C = P.shape[0]
    lam = np.ones(C)
    a = np.zeros(C)
    b = np.full(C, np.inf)
    for _ in range(max_iter):
        x = lam[:, None] * P
        g = np.clip(x, lo, hi).sum(axis=1)
        slope = np.where((x > lo) & (x < hi), P, 0.0).sum(axis=1)
        err = g - 1.0
        if np.all(np.abs(err) <= tol):
            break
        below = err < 0
        a = np.where(below, np.maximum(a, lam), a)
        b = np.where(~below, np.minimum(b, lam), b)
        with np.errstate(divide="ignore", invalid="ignore"):
            newton = lam - err / slope
        bis = np.where(np.isfinite(b), 0.5 * (a + b), 2.0 * np.maximum(lam, 1e-300))
        ok = (slope > 0) & (newton > a) & ((newton < b) | ~np.isfinite(b))
        lam = np.where(np.abs(err) <= tol, lam, np.where(ok, newton, bis))
    S = np.clip(lam[:, None] * P, lo, hi)
    S /= S.sum(axis=1, keepdims=True)
    return S[0] if single else S


def squeeze_bounds(pi, lo, hi, tol=1e-12, max_iter=500):
    """Client-side clip-and-renormalise until stable, with arbitrary per-successor bounds."""
    pi = np.asarray(pi, float)
    s = np.atleast_2d(normalize(np.clip(pi, lo, hi))).copy()
    lo2 = np.broadcast_to(np.atleast_2d(lo), s.shape)
    hi2 = np.broadcast_to(np.atleast_2d(hi), s.shape)
    active = np.arange(s.shape[0])
    for _ in range(max_iter):
        new = normalize(np.clip(s[active], lo2[active], hi2[active]))
        delta = np.abs(new - s[active]).max(axis=1)
        s[active] = new
        active = active[delta > tol]
        if active.size == 0:
            break
    return s[0] if np.ndim(pi) == 1 else s


def weighted_median_reference(lists, weights):
    """Seat-weighted coordinate-wise median of lists (rows), renormalised. With equal weights it equals
    ``median_reference`` (the two middle values are averaged when the cumulative weight hits one half)."""
    L = np.asarray(lists, float)
    w = np.asarray(weights, float)
    o = np.argsort(L, axis=0, kind="stable")
    v = np.take_along_axis(L, o, axis=0)
    cw = np.cumsum(w[o], axis=0)
    half = 0.5 * w.sum()
    i = np.argmax(cw >= half - 1e-12 * half, axis=0)
    cols = np.arange(L.shape[1])
    lo = v[i, cols]
    tie = np.isclose(cw[i, cols], half, rtol=1e-12, atol=0.0) & (i + 1 < L.shape[0])
    hi = v[np.minimum(i + 1, L.shape[0] - 1), cols]
    med = np.where(tie, 0.5 * (lo + hi), lo)
    return normalize(med)


def weighted_median_raw(lists, weights):
    """Seat-weighted coordinate-wise median before rescaling (diagnostics; same rule as weighted_median_reference)."""
    L = np.asarray(lists, float)
    w = np.asarray(weights, float)
    o = np.argsort(L, axis=0, kind="stable")
    v = np.take_along_axis(L, o, axis=0)
    cw = np.cumsum(w[o], axis=0)
    half = 0.5 * w.sum()
    i = np.argmax(cw >= half - 1e-12 * half, axis=0)
    cols = np.arange(L.shape[1])
    lo = v[i, cols]
    tie = np.isclose(cw[i, cols], half, rtol=1e-12, atol=0.0) & (i + 1 < L.shape[0])
    hi = v[np.minimum(i + 1, L.shape[0] - 1), cols]
    return np.where(tie, 0.5 * (lo + hi), lo)


def weighted_trimmed_mean_reference(lists, weights, trim=0.25):
    """Seat-weighted coordinate-wise trimmed mean (drop `trim` of the seat weight at each end), renormalised."""
    L = np.asarray(lists, float)
    w = np.asarray(weights, float)
    o = np.argsort(L, axis=0, kind="stable")
    v = np.take_along_axis(L, o, axis=0)
    ww = w[o]
    W = w.sum()
    hi_c = np.cumsum(ww, axis=0)
    lo_c = hi_c - ww
    keep = np.clip(np.minimum(hi_c, (1 - trim) * W) - np.maximum(lo_c, trim * W), 0.0, None)   # weight kept per entry
    return normalize((keep * v).sum(0) / np.maximum(keep.sum(0), 1e-300))
