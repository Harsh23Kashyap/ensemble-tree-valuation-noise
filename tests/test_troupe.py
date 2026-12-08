import itertools
import math
import os
import sys

import numpy as np
import pytest
from scipy.stats import norm

PKG = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(PKG, "src"))
sys.path.insert(0, os.path.join(PKG, "scripts"))
import troupe_pipeline as tp  # noqa: E402


def library_loop(W, q):
    """Loop form of shapley ExpectedMarginalContributions._approximate at commit 153c987 (MIT), without numba."""
    phi = np.zeros(W.shape)
    m = W.shape[1]
    ks = np.linspace(1, m - 1, m - 1)
    for i in range(W.shape[0]):
        mu, var = float(np.mean(W[i])), float(np.var(W[i]))
        sd = np.power(var / ks, 0.5)
        for j in range(m):
            a, b = (q - W[i, j]) / ks, (q - 10**-20) / ks
            phi[i, j] += np.sum(norm.cdf(b, loc=mu, scale=sd) - norm.cdf(a, loc=mu, scale=sd))
    return phi / phi.sum(axis=1).reshape(-1, 1)


def exact_shapley(w, q):
    m = len(w)
    phi = np.zeros(m)
    for j in range(m):
        others = [i for i in range(m) if i != j]
        for k in range(m):
            for S in itertools.combinations(others, k):
                s = sum(w[i] for i in S)
                if s < q <= s + w[j]:
                    phi[j] += math.factorial(k) * math.factorial(m - k - 1) / math.factorial(m)
    return phi


def test_emc_matches_library_loop():
    W = np.random.default_rng(0).uniform(0, 0.05, size=(7, 20))
    np.testing.assert_allclose(tp.emc(W, 0.5), library_loop(W, 0.5), rtol=1e-10)


def test_emc_close_to_exact_on_small_game():
    w = np.random.default_rng(1).uniform(0.02, 0.1, size=10)
    w = w / w.sum() * 0.7
    exact = exact_shapley(w, 0.5)
    approx = tp.emc(w[None, :], 0.5)[0]
    assert np.abs(approx - exact / exact.sum()).max() < 0.05


def test_corrupt_touches_only_adversarial():
    P = np.random.default_rng(2).uniform(size=(5, tp.N_TREES))
    U = np.random.default_rng(3).uniform(size=(5, tp.N_ADV))
    C = tp.corrupt(P, 0.3, U)
    np.testing.assert_array_equal(C[:, : tp.N_TREES - tp.N_ADV], P[:, : tp.N_TREES - tp.N_ADV])
    np.testing.assert_allclose(C[:, tp.N_TREES - tp.N_ADV:], 0.7 * P[:, tp.N_TREES - tp.N_ADV:] + 0.3 * U)
    np.testing.assert_array_equal(tp.corrupt(P, 0.0, U), P)


def test_auroc():
    lab = np.array([1, 1, 0, 0])
    assert tp.auroc([3, 4, 1, 2], lab) == 1.0
    assert tp.auroc([1, 2, 3, 4], lab) == 0.0
    assert tp.auroc([1, 1, 1, 1], lab) == 0.5


def test_pools_disjoint_and_fixed():
    dev, ev = tp.pools()
    assert len(set(dev) & set(ev)) == 0 and len(dev) + len(ev) == 10000
    np.testing.assert_array_equal(dev, tp.pools()[0])


def test_runner_refuses_without_valid_seal(tmp_path, monkeypatch):
    import run_extension as rx
    monkeypatch.setattr(rx.integrity, "check_seal", lambda pkg: ["changed: PROTOCOL.md"])
    with pytest.raises(SystemExit):
        rx.main()


def test_runner_refuses_overwrite(tmp_path, monkeypatch):
    import run_extension as rx
    monkeypatch.setattr(rx.integrity, "check_seal", lambda pkg: [])
    monkeypatch.setattr(rx, "OUT", str(tmp_path))
    with pytest.raises(FileExistsError):
        rx.main()
