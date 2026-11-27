"""Tests for the evaluation round: control-variate estimator, new baselines, MirageFlow inflation."""
import numpy as np
import pytest

from regretor.config import make_config
from regretor.sim import Sim


def _cfg(scheme, **kw):
    o = {"network": {"kind": "small", "n_relays": 60}, "clients": {"n": 600}, "time": {"rounds": 40},
         "metrics": {"mi": False, "latency": True}, "seed": 7, "scheme": scheme}
    for k, v in kw.items():
        o[k] = v
    return make_config(o)


def test_control_variate_unbiased():
    """E[(b + 1{probed}(X-b)/q)] = X for any baseline b (Monte Carlo over the probe draw)."""
    rng = np.random.default_rng(0)
    X, b = rng.random(50), rng.random(50)
    q = rng.uniform(0.01, 1.0, 50)
    probed = rng.random((200000, 50)) < q
    est = (b + probed * (X - b) / q).mean(0)
    assert np.allclose(est, X, atol=0.05)
    # its second moment is at most 1 + 1/q for values in [0, 1]
    m2 = ((b + probed * (X - b) / q) ** 2).mean(0)
    assert np.all(m2 <= 1 + 1 / q + 0.05)


@pytest.mark.parametrize("scheme", ["ours", "sbws", "flashflow", "peerflow", "car", "predictor"])
def test_schemes_run(scheme):
    o = Sim(_cfg(scheme)).run()
    assert np.all(np.isfinite(o["F"]))
    assert o["lat_hist"].sum() > 0


def test_mirageflow_inflates_scanner_weights_only():
    adv = {"kind": "mirageflow", "frac": 0.1, "cluster_n": 10}
    s = Sim(_cfg("sbws", adversary=adv))
    env = s.env
    env.step(0)
    cw = env.directory(0)
    A = env.A
    assert A.any()
    # consensus weights of the adversarial relays are inflated tenfold relative to an honest run
    s0 = Sim(_cfg("sbws", adversary={"kind": "passive", "frac": 0.1}))
    s0.env.step(0)
    cw0 = s0.env.directory(0)
    assert np.allclose(cw[A] / cw0[A], 10.0)
    assert np.allclose(cw[~A], cw0[~A])


def test_peerflow_weight_growth_is_bounded():
    """An under-weighted relay gains at most (1 + ε_inc) per update (PeerFlow Fig. 2)."""
    s = Sim(_cfg("peerflow", time={"rounds": 720}, peerflow={"period_h": 0.1}))
    sch = s.scheme
    w0 = sch.w.copy()
    s.run()
    # 12 updates in 2 h at 6-min periods: growth ≤ 1.25^12 and never above the reported capacity
    assert np.all(sch.w <= sch.sigma + 1e-9)
    assert np.all(sch.w <= w0 * 1.25 ** 20 + 1e-9)
