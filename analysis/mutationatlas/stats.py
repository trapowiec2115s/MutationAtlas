"""Statistical primitives: ranks, disagreement, bootstrap, Moran's I, permutation nulls, corrections."""
from __future__ import annotations

import numpy as np
import pandas as pd
from scipy import stats as ss


def midrank_percentile(x: np.ndarray) -> np.ndarray:
    """(rank_avg - 0.5) / n, ties averaged; NaN not allowed."""
    x = np.asarray(x, dtype=float)
    if np.isnan(x).any():
        raise ValueError("NaN in midrank_percentile input; drop missing values first")
    r = ss.rankdata(x, method="average")
    return (r - 0.5) / len(x)


def disagreement(e: np.ndarray, a: np.ndarray) -> tuple[np.ndarray, np.ndarray, np.ndarray, np.ndarray]:
    """Return (r_E, r_A, D=|r_A-r_E|, S=r_A-r_E). Both inputs oriented 'higher = more damaging'."""
    re_, ra = midrank_percentile(e), midrank_percentile(a)
    s = ra - re_
    return re_, ra, np.abs(s), s


def spearman(x, y) -> float:
    return float(ss.spearmanr(x, y).statistic)


def spearman_manual(x, y) -> float:
    """Independent implementation: Pearson correlation of average ranks."""
    rx, ry = ss.rankdata(x), ss.rankdata(y)
    rx, ry = rx - rx.mean(), ry - ry.mean()
    return float((rx * ry).sum() / np.sqrt((rx ** 2).sum() * (ry ** 2).sum()))


def cluster_bootstrap_spearman(df: pd.DataFrame, x: str, y: str, cluster: str = "pos",
                               B: int = 2000, seed: int = 20261127) -> dict:
    """Residue-cluster bootstrap CI for Spearman rho (resample positions with replacement)."""
    rng = np.random.default_rng(seed)
    groups = [g[[x, y]].to_numpy() for _, g in df.groupby(cluster)]
    k = len(groups)
    boots = np.empty(B)
    for b in range(B):
        idx = rng.integers(0, k, k)
        arr = np.concatenate([groups[i] for i in idx])
        boots[b] = ss.spearmanr(arr[:, 0], arr[:, 1]).statistic
    lo, hi = np.percentile(boots, [2.5, 97.5])
    return {"ci_low": float(lo), "ci_high": float(hi), "B": B, "seed": seed, "n_clusters": k}


# ---------------------------------------------------------------- spatial

def distance_matrix(coords: np.ndarray) -> np.ndarray:
    d = coords[:, None, :] - coords[None, :, :]
    return np.sqrt((d ** 2).sum(-1))


def contact_weights(coords: np.ndarray, positions: np.ndarray, d_max: float,
                    min_seq_sep: int = 1, pae: np.ndarray | None = None,
                    pae_max: float | None = None) -> np.ndarray:
    """Binary symmetric W: w_ij=1 if dist<=d_max and |pos_i-pos_j|>=min_seq_sep (i!=j).
    Optional PAE filter on (PAE_ij+PAE_ji)/2 <= pae_max (pae indexed like coords)."""
    D = distance_matrix(coords)
    sep = np.abs(positions[:, None] - positions[None, :])
    W = (D <= d_max) & (sep >= max(1, min_seq_sep))
    if pae is not None and pae_max is not None:
        W &= ((pae + pae.T) / 2.0) <= pae_max
    np.fill_diagonal(W, False)
    return W.astype(float)


def sequence_weights(positions: np.ndarray, k: int) -> np.ndarray:
    sep = np.abs(positions[:, None] - positions[None, :])
    W = ((sep >= 1) & (sep <= k)).astype(float)
    return W


def morans_i(values: np.ndarray, W: np.ndarray) -> float:
    z = np.asarray(values, float) - np.mean(values)
    s0 = W.sum()
    if s0 == 0:
        return float("nan")
    return float(len(z) / s0 * (z @ W @ z) / (z @ z))


def _moran_batch(Z: np.ndarray, W: np.ndarray, denom: float) -> np.ndarray:
    """Z: (n, P) centred columns sharing the same sum of squares `denom`."""
    n = Z.shape[0]
    return n / W.sum() * np.einsum("ip,ip->p", Z, W @ Z) / denom


def moran_permutation(values, W, n_perm: int = 9999, seed: int = 20261127, chunk: int = 2000) -> dict:
    """Exchangeability null: random permutations of values over nodes."""
    z = np.asarray(values, float) - np.mean(values)
    denom = float(z @ z)
    obs = morans_i(values, W)
    rng = np.random.default_rng(seed)
    null = np.empty(n_perm)
    done = 0
    while done < n_perm:
        m = min(chunk, n_perm - done)
        Z = np.stack([rng.permutation(z) for _ in range(m)], axis=1)
        null[done:done + m] = _moran_batch(Z, W, denom)
        done += m
    return _summarise(obs, null, len(z), W, "exchangeability (random permutation)",
                      p=(1 + np.sum(null >= obs - 1e-12)) / (1 + n_perm))


def moran_circular_shift(values_in_seq_order, W) -> dict:
    """Sequence-preserving null: all n-1 non-zero circular shifts of the profile along sequence order.
    W must be indexed in the same (sequence) order."""
    z = np.asarray(values_in_seq_order, float) - np.mean(values_in_seq_order)
    n = len(z)
    denom = float(z @ z)
    obs = morans_i(z, W)
    Z = np.stack([np.roll(z, s) for s in range(1, n)], axis=1)
    null = _moran_batch(Z, W, denom)
    return _summarise(obs, null, n, W, "sequence-order preserving (exhaustive circular shifts)",
                      p=(1 + np.sum(null >= obs - 1e-12)) / n)


def moran_block_permutation(values_in_seq_order, W, block: int = 10, n_perm: int = 9999,
                            seed: int = 20261127) -> dict:
    z = np.asarray(values_in_seq_order, float) - np.mean(values_in_seq_order)
    n = len(z)
    denom = float(z @ z)
    obs = morans_i(z, W)
    blocks = [np.arange(i, min(i + block, n)) for i in range(0, n, block)]
    rng = np.random.default_rng(seed)
    null = np.empty(n_perm)
    for p in range(n_perm):
        order = np.concatenate([blocks[i] for i in rng.permutation(len(blocks))])
        null[p] = _moran_batch(z[order][:, None], W, denom)[0]
    return _summarise(obs, null, n, W, f"block permutation (block={block})",
                      p=(1 + np.sum(null >= obs - 1e-12)) / (1 + n_perm))


def _summarise(obs, null, n, W, null_name, p) -> dict:
    sd = float(np.std(null, ddof=1))
    deg = W.sum(1)
    return {
        "I": float(obs), "null": null_name, "n_nodes": int(n), "n_edges": int(W.sum() / 2),
        "n_isolates": int((deg == 0).sum()), "mean_degree": float(deg.mean()),
        "expected_I_analytic": float(-1.0 / (n - 1)),
        "null_mean": float(np.mean(null)), "null_sd": sd,
        "z": float((obs - np.mean(null)) / sd) if sd > 0 else float("nan"),
        "p_one_sided": float(p), "n_null": int(len(null)),
        "null_sample": null,  # stripped before JSON export
    }


# ---------------------------------------------------------------- multiple testing

def holm(pvals) -> np.ndarray:
    p = np.asarray(pvals, float)
    m = len(p)
    order = np.argsort(p)
    adj = np.empty(m)
    running = 0.0
    for rank, i in enumerate(order):
        running = max(running, (m - rank) * p[i])
        adj[i] = min(1.0, running)
    return adj


def benjamini_hochberg(pvals) -> np.ndarray:
    p = np.asarray(pvals, float)
    m = len(p)
    order = np.argsort(p)
    adj = np.empty(m)
    prev = 1.0
    for rank in range(m - 1, -1, -1):
        i = order[rank]
        prev = min(prev, p[i] * m / (rank + 1))
        adj[i] = prev
    return adj
