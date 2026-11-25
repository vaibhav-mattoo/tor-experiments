"""Tests for the paper's scheme (regretor_paper): budget, committee median, probe estimates, projection."""
import numpy as np

from regretor.band import kl_project_bounds, median_reference, normalize, weighted_median_reference
from regretor.schemes.paper import budget_step, budget_upper, probe_estimate


def test_budget_lemma():
    """Lemma 5.4: Σ_{t∈I} e^t ≤ Γ + γ|I| on every interval, for lists that push against the upper limit."""
    rng = np.random.default_rng(0)
    theta, gamma, Gamma = 0.5, 0.05, 3.0
    C, m, T = 20, 15, 200
    ref = normalize(rng.random(m) + 0.1)
    credit = np.full((C, m), Gamma)
    sigma = np.tile(ref, (C, 1))
    E = np.zeros((T, C, m))
    for t in range(T):
        credit, e = budget_step(sigma, ref, credit, gamma, Gamma)
        E[t] = e
        ref = normalize(ref * np.exp(0.1 * rng.standard_normal(m)))     # moving reference
        target = normalize(rng.random((C, m)) ** 4)                       # adversarially skewed lists
        lo = np.exp(-theta) * ref
        hi = budget_upper(ref[None, :], credit, theta, gamma)
        sigma = kl_project_bounds(target, lo, hi)
    cs = np.concatenate([np.zeros((1, C, m)), np.cumsum(E, axis=0)])
    for L in (1, 5, 20, 60, T):
        worst = (cs[L:] - cs[:-L]).max()
        assert worst <= Gamma + gamma * L + 1e-9, (L, worst)
    # the budget binds: some list spends credit at the top of the band
    assert E.max() > gamma


def test_committee_all_equals_full_median():
    rng = np.random.default_rng(1)
    for C in (7, 8, 51, 100):
        L = normalize(rng.random((C, 30)) ** 2)
        a = weighted_median_reference(L, np.ones(C))
        b = median_reference(L)
        assert np.allclose(a, b, rtol=0, atol=1e-15)
    # integer seats act as repeated rows
    L = normalize(rng.random((9, 12)))
    seats = rng.integers(1, 5, size=9)
    assert np.allclose(weighted_median_reference(L, seats), median_reference(np.repeat(L, seats, axis=0)))


def test_probe_estimate_unbiased():
    rng = np.random.default_rng(2)
    X_max = 10.0
    X = rng.uniform(0.05, 12.0, size=40)                 # includes readings above the cap
    q = np.clip(rng.uniform(0.0, 1.2, size=40), 0.002, 1.0)
    n = 200_000
    probed = rng.random((n, 40)) < q
    est = np.where(probed, probe_estimate(X, q, X_max), 0.0).mean(0)
    truth = np.minimum(X, X_max) / X_max
    se = np.sqrt(truth ** 2 * (1 - q) / q / n)
    assert np.all(np.abs(est - truth) <= 5 * se + 1e-9)


def test_projection_asymmetric_box():
    rng = np.random.default_rng(3)
    C, m = 50, 40
    ref = normalize(rng.random(m) + 0.01)
    lo = np.exp(-0.25) * ref
    hi = ref[None, :] * (1 + np.minimum(np.exp(0.25) - 1, rng.uniform(0, 0.4, (C, m)) + 0.05))
    P = normalize(rng.random((C, m)) ** 3)
    S = kl_project_bounds(P, lo, hi)
    assert np.allclose(S.sum(1), 1.0)
    assert np.all(S >= lo - 1e-12) and np.all(S <= hi + 1e-12)
    # KKT: interior entries are a common multiple of the input
    for i in range(C):
        inner = (S[i] > lo + 1e-10) & (S[i] < hi[i] - 1e-10)
        if inner.sum() >= 2:
            r = S[i, inner] / P[i, inner]
            assert np.allclose(r, r[0], rtol=1e-6)
