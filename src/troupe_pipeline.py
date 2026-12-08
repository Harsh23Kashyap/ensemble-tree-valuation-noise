"""Troupe valuation of trees in a corrupted forest (arXiv 2101.02153v2, Section 5.4), written fresh."""
import json
import os
from collections import Counter

import networkx as nx
import numpy as np
from scipy.stats import norm
from sklearn.tree import DecisionTreeClassifier

DATA_DIR = "../../cache/repos/karateclub/dataset/graph_level/reddit10k"
SPLIT_SEED = 2101
DEV_POOL_SIZE = 2000
N_TREES = 20
N_ADV = 10
DEPTH = 4
FEATS_PER_TREE = 20
MIN_DOC_FREQ = 5
WL_ITER = 2
GAMMA = 0.5


def load_reddit():
    with open(os.path.join(DATA_DIR, "graphs.json")) as f:
        edges = json.load(f)
    y = {}
    with open(os.path.join(DATA_DIR, "target.csv")) as f:
        next(f)
        for line in f:
            i, t = line.strip().split(",")
            y[i] = int(t)
    return edges, y


def pools():
    ids = np.random.default_rng(SPLIT_SEED).permutation(10000)
    return ids[:DEV_POOL_SIZE], ids[DEV_POOL_SIZE:]


def sample_ids(pool, seed, n=1000):
    return np.random.default_rng(seed).choice(pool, size=n, replace=False)


def wl_features(edge_lists):
    docs = []
    for e in edge_lists:
        g = nx.Graph()
        g.add_edges_from(e)
        hashes = nx.weisfeiler_lehman_subgraph_hashes(g, iterations=WL_ITER)
        docs.append(Counter(h for hs in hashes.values() for h in hs))
    df = Counter(h for d in docs for h in d)
    vocab = sorted(h for h, c in df.items() if c >= MIN_DOC_FREQ)
    index = {h: j for j, h in enumerate(vocab)}
    X = np.zeros((len(docs), len(vocab)))
    for i, d in enumerate(docs):
        for h, c in d.items():
            if h in index:
                X[i, index[h]] = c
    return X


def tree_probs(X, y, seed):
    """Train 20 depth-4 trees on the first half, return P(y=1) of each tree on the second half."""
    rng = np.random.default_rng(seed)
    n = len(y)
    perm = rng.permutation(n)
    tr, va = perm[: n // 2], perm[n // 2:]
    P = np.zeros((len(va), N_TREES))
    for t in range(N_TREES):
        feats = rng.choice(X.shape[1], size=min(FEATS_PER_TREE, X.shape[1]), replace=False)
        boot = rng.choice(tr, size=len(tr), replace=True)
        clf = DecisionTreeClassifier(max_depth=DEPTH, random_state=int(rng.integers(2**31)))
        clf.fit(X[boot][:, feats], y[boot])
        proba = clf.predict_proba(X[va][:, feats])
        P[:, t] = proba[:, list(clf.classes_).index(1)] if 1 in clf.classes_ else 0.0
    return P, y[va]


def corrupt(P, r, U):
    out = P.copy()
    out[:, N_TREES - N_ADV:] = (1 - r) * P[:, N_TREES - N_ADV:] + r * U
    return out


def emc(W, q):
    """Fatima expected marginal contributions, as in shapley ExpectedMarginalContributions, normalised per row."""
    n, m = W.shape
    k = np.arange(1, m)
    mu = W.mean(axis=1, keepdims=True)[:, :, None]
    sd = np.sqrt(W.var(axis=1, keepdims=True)[:, :, None] / k)
    a = (q - W)[:, :, None] / k
    b = np.full_like(a, q - 1e-20) / k
    phi = (norm.cdf(b, loc=mu, scale=sd) - norm.cdf(a, loc=mu, scale=sd)).sum(axis=2)
    return phi / phi.sum(axis=1, keepdims=True)


def troupe(P, y, gamma=GAMMA):
    """Return per-tree mean values in ensemble games (correct points) and dual games (misclassified points)."""
    m = P.shape[1]
    W = np.where(y[:, None] == 1, P, 1 - P) / m
    correct = W.sum(axis=1) >= gamma
    ens = emc(W[correct], gamma).mean(axis=0) if correct.any() else np.full(m, np.nan)
    dual = emc(1.0 / m - W[~correct], 1 - gamma).mean(axis=0) if (~correct).any() else np.full(m, np.nan)
    return ens, dual, correct


def brier(P, y):
    return ((P - y[:, None]) ** 2).mean(axis=0)


def accuracy(P, y):
    return ((P >= 0.5).astype(int) == y[:, None]).mean(axis=0)


def auroc(scores, labels):
    """AUROC that higher score means label 1, ties counted half."""
    s = np.asarray(scores)
    pos, neg = s[labels == 1], s[labels == 0]
    gt = (pos[:, None] > neg[None, :]).sum()
    eq = (pos[:, None] == neg[None, :]).sum()
    return (gt + 0.5 * eq) / (len(pos) * len(neg))


def prepare(ids, seed):
    edges, ymap = load_reddit()
    keys = [str(int(i)) for i in ids]
    X = wl_features([edges[k] for k in keys])
    y = np.array([ymap[k] for k in keys])
    P, yv = tree_probs(X, y, seed)
    U = np.random.default_rng(seed + 10**6).uniform(size=(P.shape[0], N_ADV))
    return X, P, yv, U


def scores_at(P, yv, U, r):
    Pc = corrupt(P, r, U)
    ens, dual, correct = troupe(Pc, yv)
    is_base = np.r_[np.ones(N_TREES - N_ADV), np.zeros(N_ADV)].astype(int)
    return {
        "r": r,
        "base_mean": float(ens[:N_TREES - N_ADV].mean()),
        "adv_mean": float(ens[N_TREES - N_ADV:].mean()),
        "auroc_troupe": float(auroc(ens, is_base)),
        "auroc_neg_brier": float(auroc(-brier(Pc, yv), is_base)),
        "auroc_accuracy": float(auroc(accuracy(Pc, yv), is_base)),
        "n_valued": int(len(yv)),
        "n_correct": int(correct.sum()),
    }
