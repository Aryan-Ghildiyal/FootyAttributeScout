"""Unrestricted retrieval diagnostics and directed, manually labelled pairs."""
import numpy as np
import pandas as pd

from .config import GROUPS, PAIRS_PATH
from .similarity import distances


def neighbour_indices(matrix, metric, k=5):
    """Exact top k in blocks to avoid storing an entire season's distance matrix."""
    if k < 1 or len(matrix) < 2:
        raise ValueError("Evaluation needs positive k and at least two players.")
    k = min(k, len(matrix) - 1)
    rows = []
    for start in range(0, len(matrix), 256):
        block = distances(matrix[start:start + 256], matrix, metric)
        i = np.arange(len(block))
        block[i, start + i] = np.inf
        rows.append(np.argsort(block, axis=1, kind="stable")[:, :k].copy())
    return np.vstack(rows)


def overlap_at_k(a, b):
    if a.shape != b.shape:
        raise ValueError("Compare rankings with the same players and k.")
    return np.array([len(set(x) & set(y)) / len(x) for x, y in zip(a, b)])


def same_pos_share(indices, positions):
    pos = np.asarray(positions)
    return (pos[indices] == pos[:, None]).mean(axis=1)


def volume_gap(indices, volume):
    vol = np.asarray(volume)
    return np.abs(vol[indices] - vol[:, None]).mean(axis=1)


def stability_at_k(engine, base, noise=0.3, seeds=range(10)):
    """Perturb z-scores before applying the same group weights for each repeat."""
    trials = []
    z = engine.X.to_numpy()
    for seed in seeds:
        rng = np.random.default_rng(seed)
        noisy = (z + rng.normal(0, noise, z.shape)) * engine.weights.to_numpy()
        idx = neighbour_indices(noisy, engine.metric, base.shape[1])
        trials.append(overlap_at_k(base, idx).mean())
    return float(np.mean(trials))


def read_pairs(path=PAIRS_PATH, split="dev"):
    pairs = pd.read_csv(path, keep_default_na=False, dtype=str)
    required = {"player_a", "player_b", "label", "split"}
    if not required.issubset(pairs):
        raise ValueError(f"Missing validation columns: {sorted(required - set(pairs))}")
    for column in required:
        pairs[column] = pairs[column].str.strip()
    if split not in ("dev", "test") or not pairs.split.isin(["dev", "test"]).all():
        raise ValueError("Use dev or test for split.")
    if not pairs.label.isin(["similar", "different"]).all():
        raise ValueError("Use similar or different for label.")
    return pairs[pairs.split == split].copy()


def rank_pairs(engine, pairs):
    """Keep invalid rows visible. Never include them in summaries."""
    result = pairs.copy()
    ranks, issues = [], []
    for row in pairs.itertuples():
        try:
            a, b = engine.resolve_player(row.player_a), engine.resolve_player(row.player_b)
            if a == b:
                raise ValueError("Choose two distinct players.")
            rank = engine.ranked_distances(a).index.get_loc(b) + 1
            ranks.append(rank)
            issues.append("")
        except (KeyError, ValueError) as error:
            ranks.append(np.nan)
            issues.append(str(error))
    result["rank"], result["issue"] = ranks, issues
    return result


def hit_rate(ranks, k):
    return (np.asarray(ranks) <= k).mean() if len(ranks) else np.nan


def mean_reciprocal_rank(ranks):
    return (1 / np.asarray(ranks)).mean() if len(ranks) else np.nan


def evaluate(engine, pairs, k=5, reference=None, seeds=range(10)):
    base = neighbour_indices(engine.weighted.to_numpy(), engine.metric, k)
    k = base.shape[1]
    volume = engine.X[list(GROUPS["volume"])].mean(axis=1)
    ranked = rank_pairs(engine, pairs)
    similar = ranked.loc[ranked.label == "similar", "rank"].dropna()
    different = ranked.loc[ranked.label == "different", "rank"].dropna()
    scores = {
        f"same position @{k}": same_pos_share(base, engine.table.primary_pos).mean(),
        f"stability @{k}": stability_at_k(engine, base, seeds=seeds),
        "volume gap": volume_gap(base, volume).mean(),
        "similar median rank": similar.median() if len(similar) else np.nan,
        "different median rank": different.median() if len(different) else np.nan,
        f"similar hit rate @{k}": hit_rate(similar, k),
        "similar MRR": mean_reciprocal_rank(similar),
    }
    if reference is not None:
        if not reference.table.index.equals(engine.table.index):
            raise ValueError("Reference must contain the same players in the same order.")
        ref = neighbour_indices(reference.weighted.to_numpy(), reference.metric, k)
        scores[f"reference overlap @{k}"] = overlap_at_k(base, ref).mean()
    return pd.Series(scores), ranked
