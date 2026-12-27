"""Run from the repository root with python -m benchmarks.phase1."""
from itertools import product

import pandas as pd

from src.data import build_feature_table, load_raw
from src.evaluation import evaluate, hit_rate, read_pairs
from src.similarity import PlayerSimilarityEngine


def main():
    table = build_feature_table(load_raw())
    pairs = read_pairs(split="dev")
    reference = PlayerSimilarityEngine(table, profile="uniform")
    ranks = pairs[["player_a", "player_b", "label"]].copy()
    ranks["A"] = pairs.player_a.map(table.primary_pos)
    ranks["B"] = pairs.player_b.map(table.primary_pos)
    similar = pairs.label.eq("similar")
    same = ranks.A.eq(ranks.B)
    if ranks.isna().any().any() or not same[similar].all():
        raise ValueError("Check player IDs and positions before comparing models.")
    print(f"{len(table)} players, {len(reference.features)} features, {len(pairs)} dev pairs")
    results = {}
    for metric, profile in product(("euclidean", "cosine", "manhattan"), ("uniform", "balanced")):
        engine = PlayerSimilarityEngine(table, metric, profile)
        name = metric[0].upper() + profile[0].upper()
        scores, rows = evaluate(engine, pairs, reference=reference)
        if rows["rank"].isna().any():
            raise ValueError(rows.loc[rows["rank"].isna(), "issue"])
        ranks[name] = rows["rank"]
        scores["hit@10"] = hit_rate(ranks.loc[similar, name], 10)
        scores["within negative"] = ranks.loc[~similar & same, name].median()
        scores["cross negative"] = ranks.loc[~similar & ~same, name].median()
        for position in ("DF", "MF", "FW"):
            scores[position] = ranks.loc[similar & ranks.A.eq(position), name].median()
        results[name] = scores
        print(name, "complete")
    print(pd.DataFrame(results).round(5).to_string())
    print(ranks.to_string(index=False))


if __name__ == "__main__":
    main()
