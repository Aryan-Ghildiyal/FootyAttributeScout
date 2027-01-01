"""2024/25 playing-time sensitivity. Run python -m benchmarks.playing_time."""
import numpy as np
import pandas as pd

from benchmarks.season_2024_25 import SEASON, rank_summary
from src.config import ROOT
from src.data import add_player_id, load_raw
from src.evaluation import evaluate, read_pairs, rank_pairs, neighbour_indices, stability_at_k
from src.ingestion import load_spells, prepare_spells, reconcile, season_features
from src.similarity import PlayerSimilarityEngine, distances

CUTOFFS = (270, 450, 900, 1350, 1800)
OUTPUT = ROOT / "outputs" / "playing_time"


def cohort():
    raw = load_spells()
    history = raw.loc[raw.season.eq(SEASON)]
    spells, _ = prepare_spells(history, min_minutes=CUTOFFS[0])
    table = season_features(spells, SEASON)
    roster = add_player_id(load_raw()).set_index("player_id")
    pairs, _ = reconcile(read_pairs(split="dev"), roster, history, table)
    for side in ("player_a", "player_b"):
        pairs[side + "_minutes"] = pairs[side].map(table.Min)
    pairs["min_pair"] = pairs[["player_a_minutes", "player_b_minutes"]].min(axis=1)
    return table, pairs


def sampled_pool(pool, required, size, seed):
    """Keep every endpoint and the original order for deterministic tie breaking."""
    optional = pool.index[~pool.index.isin(required)]
    if not set(required).issubset(pool.index) or not len(required) <= size <= len(pool):
        raise ValueError("Invalid sample size or missing benchmark players.")
    selected = np.random.default_rng(seed).choice(optional, size - len(required), replace=False)
    return pool[pool.index.isin(required) | pool.index.isin(selected)]


def neighbourhood_gaps(engine):
    """Return the sixth minus fifth nearest distance for each query."""
    z = engine.weighted.to_numpy()
    gaps = []
    for start in range(0, len(z), 256):
        d = distances(z[start:start + 256], z, engine.metric)
        i = np.arange(len(d))
        d[i, start + i] = np.inf
        cut = np.partition(d, (4, 5), axis=1)
        gaps.extend(cut[:, 5] - cut[:, 4])
    return np.asarray(gaps)


def summarize(rows, size):
    if rows["rank"].isna().any():
        raise ValueError("An eligible pair failed to resolve.")
    positive = rows.label.eq("similar")
    return dict(positive=int(positive.sum()), negative=int((~positive).sum()),
                **rank_summary(rows["rank"], positive, size - 1))


def run(table, pairs):
    fixed = pairs[pairs.min_pair >= max(CUTOFFS)]
    required = set(fixed.player_a) | set(fixed.player_b)
    size = int((table.Min >= max(CUTOFFS)).sum())
    results, samples, ranks = [], [], []
    for cutoff in CUTOFFS:
        pool = table[table.Min >= cutoff]
        available = pairs[pairs.min_pair >= cutoff]
        engine = PlayerSimilarityEngine(pool)
        metrics, ranked = evaluate(engine, available)
        ranked["cutoff"] = cutoff
        ranks.append(ranked)
        gaps = neighbourhood_gaps(engine)
        for group, rows in [("available", ranked), ("fixed", ranked.loc[fixed.index])]:
            results.append(dict(cutoff=cutoff, cohort=group, size=len(pool),
                                stability=metrics["stability @5"], same_pos=metrics["same position @5"],
                                gap_median=np.median(gaps), **summarize(rows, len(pool))))
        # Equal-size controls refit the scaler and vary the surrounding candidates.
        # One independent perturbation per draw, using the same seed schedule at each cutoff.
        for seed in range(10):
            sample = sampled_pool(pool, required, size, seed + 100)
            model = PlayerSimilarityEngine(sample)
            idx = neighbour_indices(model.weighted.to_numpy(), model.metric)
            samples.append(dict(cutoff=cutoff, seed=seed, size=size,
                                stability=stability_at_k(model, idx, seeds=[seed]),
                                gap_median=np.median(neighbourhood_gaps(model)),
                                **summarize(rank_pairs(model, fixed), size)))
        print(f"{cutoff} minutes | {len(pool)} spells | {len(available)} pairs", flush=True)
    return pd.DataFrame(results), pd.DataFrame(samples), pd.concat(ranks)


def main():
    table, pairs = cohort()
    results, samples, ranks = run(table, pairs)
    OUTPUT.mkdir(exist_ok=True, parents=True)
    for name, data in (("summary", results), ("controls", samples), ("ranks", ranks)):
        data.to_csv(OUTPUT / f"{name}.csv", index=False, encoding="utf-8-sig")
    print(results.round(4).to_string(index=False))
    print(samples.groupby("cutoff").mean().round(4).to_string())


if __name__ == "__main__":
    main()
