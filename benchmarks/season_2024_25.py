"""Run python -m benchmarks.season_2024_25 from the repository root."""
from itertools import product

import pandas as pd

from src.config import ROOT
from src.data import add_player_id, build_feature_table, load_raw
from src.evaluation import evaluate, hit_rate, mean_reciprocal_rank, rank_pairs, read_pairs
from src.ingestion import load_spells, prepare_spells, season_features
from src.similarity import PlayerSimilarityEngine

SEASON = "2024/25"
OUTPUT = ROOT / "outputs" / "season_2024_25"


def resolve_spell(pid, roster, historical):
    """Prefer the original club among exact name/year matches. Never guess on ties."""
    player = roster.loc[pid]
    matches = historical.loc[historical.Player.eq(player.Player) & historical.Born.eq(player.Born)]
    same_club = matches.loc[matches.Squad.eq(player.Squad)]
    if len(same_club):
        matches = same_club
    if len(matches) != 1:
        return None, "ambiguous" if len(matches) else "absent"
    row = matches.iloc[0]
    return f"{row.Player} ({row.Squad})", "same club" if len(same_club) else "changed club"


def reconcile(pairs, roster, historical, table):
    mapped = pairs.copy()
    audit = []
    for pid in pd.unique(pairs[["player_a", "player_b"]].values.ravel()):
        target, status = resolve_spell(pid, roster, historical)
        if target is not None and target not in table.index:
            target, status = None, "ineligible"
        audit.append((pid, target, status))
    links = pd.DataFrame(audit, columns=["original", "target", "status"]).set_index("original")
    for col in ("player_a", "player_b"):
        mapped[col] = pairs[col].map(links.target)
    return mapped.dropna(subset=["player_a", "player_b"]), links


def rank_summary(ranks, similar, pool):
    pos = ranks[similar]
    neg = ranks[~similar]
    return {
        "hits5": int(pos.le(5).sum()), "hits10": int(pos.le(10).sum()),
        "hit_rate5": hit_rate(pos, 5), "hit_rate10": hit_rate(pos, 10),
        "MRR": mean_reciprocal_rank(pos), "similar_median": pos.median(),
        "different_median": neg.median(), "similar_median_pool_pct": 100 * pos.median() / pool,
        "different_median_pool_pct": 100 * neg.median() / pool,
        "different_top10": int(neg.le(10).sum()),
    }


def main():
    current = load_raw()
    baseline_table = build_feature_table(current)
    raw = load_spells()
    historical = raw[raw.season.eq(SEASON)]
    clean, _ = prepare_spells(historical, min_minutes=270)
    table = season_features(clean, SEASON)
    dev = read_pairs(split="dev")
    pairs, links = reconcile(dev, add_player_id(current).set_index("player_id"), historical, table)
    common = dev.loc[pairs.index]
    print(links[links.status != "same club"].to_string())
    print("Excluded pairs:", dev.loc[~dev.index.isin(pairs.index), ["player_a", "player_b"]])
    similar = pairs.label.eq("similar")
    ranks = pairs[["player_a", "player_b", "label"]].copy()
    ranks["A"] = pairs.player_a.map(table.primary_pos)
    ranks["B"] = pairs.player_b.map(table.primary_pos)
    same = ranks.A.eq(ranks.B)
    print(len(table), "eligible spells", pairs.label.value_counts().to_dict())
    print("Query positions", ranks.loc[similar, "A"].value_counts().to_dict())
    reference = PlayerSimilarityEngine(table, profile="uniform")
    results, previous = {}, {}
    for metric, profile in product(("euclidean", "cosine", "manhattan"), ("uniform", "balanced")):
        name = metric[0].upper() + profile[0].upper()
        engine = PlayerSimilarityEngine(table, metric, profile)
        scores, rows = evaluate(engine, pairs, reference=reference)
        prior = rank_pairs(PlayerSimilarityEngine(baseline_table, metric, profile), common)
        if rows["rank"].isna().any() or prior["rank"].isna().any():
            raise ValueError("An aligned comparison failed. Check the source IDs.")
        ranks[name] = r = rows["rank"]
        ranks[name + "_phase1"] = prior["rank"]
        previous[name] = rank_summary(prior["rank"], similar, len(baseline_table) - 1)
        results[name] = rank_summary(r, similar, len(table) - 1)
        for key in ["same position @5", "stability @5", "volume gap", "reference overlap @5"]:
            results[name][key] = scores[key]
        for pos in ("DF", "MF", "FW"):
            results[name][pos] = r[similar & ranks.A.eq(pos)].median()
        results[name]["within_negative"] = r[~similar & same].median()
        results[name]["cross_negative"] = r[~similar & ~same].median()
        print(name, "complete")
    OUTPUT.mkdir(parents=True, exist_ok=True)
    for key, df in [("links", links), ("ranks", ranks), ("scores", pd.DataFrame(results)),
                    ("matched_phase1", pd.DataFrame(previous))]:
        df.to_csv(OUTPUT / f"{key}.csv", encoding="utf-8-sig")
    print(pd.DataFrame(results).round(5).to_string())
    print(pd.DataFrame(previous).round(5).to_string())
    print(ranks[list(results) + ["player_a", "player_b"]].to_string(index=False))


if __name__ == "__main__":
    main()
