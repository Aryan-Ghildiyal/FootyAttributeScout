"""Run with python main.py from the project directory."""
import sys

import pandas as pd

from src.config import GROUPS, MIN_90S, RAW_PATH
from src.data import add_player_id, build_feature_table, load_raw
from src.evaluation import evaluate, read_pairs
from src.ingestion import PARTIAL_SEASON, load_spells, prepare_spells, reconcile, season_features
from src.similarity import PlayerSimilarityEngine


def show(frame):
    if frame.empty:
        print("No matching rows.")
    else:
        print(frame.round(3).to_string(na_rep="-"))


def pick_player(engine, prompt):
    name = input(prompt + " (partial name, Enter to return) > ").strip()
    if not name:
        return None
    try:
        return engine.resolve_player(name)
    except KeyError:
        matches = engine.table.index
        matches = matches[matches.str.contains(name, case=False, regex=False)]
        if not len(matches):
            raise ValueError("No eligible player found. Try a shorter spelling or check minutes.")
        for i, pid in enumerate(matches[:15], 1):
            print(f"{i:2}. {pid}")
        if len(matches) > 15:
            print("Showing 15 matches. Search again with a longer name to narrow the list.")
        choice = input("Player number or Enter to return > ").strip()
        if not choice:
            return None
        if not 1 <= int(choice) <= min(len(matches), 15):
            raise ValueError("Choose a number from the list.")
        return matches[int(choice) - 1]


def search(engine):
    pid = pick_player(engine, "Find players like")
    if not pid:
        return
    n = int(input("Number of results [5] > ") or 5)
    mode = input("Same primary position only? [y/N] > ").lower().strip()
    if mode not in ("", "y", "yes", "n", "no"):
        raise ValueError("Please enter y or n.")
    found = engine.find_similar(pid, n, mode in ("y", "yes"))
    print(f"\nClosest to {pid} | lower distance means closer")
    show(found.reset_index(drop=True).rename(index=lambda i: i + 1))
    if len(found) < n:
        print(f"Only {len(found)} other players qualify.")


def compare(engine):
    a = pick_player(engine, "Player A")
    if not a:
        return
    b = pick_player(engine, "Player B")
    if not b:
        return
    if a == b:
        raise ValueError("Choose two distinct players.")
    ranking = engine.ranked_distances(a)
    print(f"\nA = {a}   B = {b}")
    print(f"B ranks {ranking.index.get_loc(b)+1} of {len(ranking)} | distance {ranking[b]:.3f}")
    unit = "squared Euclidean distance" if engine.metric == "euclidean" else f"{engine.metric} distance"
    if engine.table.at[a, "primary_pos"] == engine.table.at[b, "primary_pos"]:
        peers = engine.ranked_distances(a, same_position=True)
        print(f"Within primary position: {peers.index.get_loc(b)+1} of {len(peers)}")
    if "Min" in engine.table:
        print(f"Minutes: A {engine.table.at[a, 'Min']:g} | B {engine.table.at[b, 'Min']:g}")
    else:
        print(f"Playing time (90s): A {engine.table.at[a, '90s']} | B {engine.table.at[b, '90s']}")
    print(f"\nShare of {unit} by group")
    show(engine.explain_groups(a, b))
    print("\nAll features, smallest contribution first. abs_diff is the unweighted z-score gap.")
    show(engine.explain_pair(a, b, top=None))


def inspect_player(engine):
    pid = pick_player(engine, "View player")
    if pid:
        print(pid)
        fields = ["Comp", "Pos", "Age", "90s"]
        if "Min" in engine.table:
            fields.append("Min")
        print(engine.table[fields].round(2).loc[pid].to_string())
        show(pd.DataFrame({"per 90": engine.table.loc[pid, engine.features].astype(float),
                           "z-score": engine.X.loc[pid], "multiplier": engine.weights}))


def season_pool(records, season, default=270):
    """Preview the tested cutoffs on one season before fitting the scaler."""
    clean, _ = prepare_spells(records, min_minutes=0)
    print("Minimum minutes / eligible club spells")
    print("   ".join(f"{m} / {clean.Min.ge(m).sum()}" for m in (270, 450, 900, 1350, 1800)))
    minutes = int(input(f"Minimum minutes (preset or custom) [{default}] > ").strip() or default)
    if minutes < 0:
        raise ValueError("Minimum minutes cannot be negative.")
    eligible = clean[clean.Min >= minutes]
    if len(eligible) < 2:
        raise ValueError(f"Too few players in {season} at {minutes} minutes. Try a lower cutoff.")
    return season_features(eligible, season), minutes


def change_season(spells, raw, engine):
    seasons = sorted(spells.season.unique())
    for i, season in enumerate(seasons, 1):
        suffix = " (partial)" if season == PARTIAL_SEASON else ""
        print(f"{i}  {season}{suffix}")
    choice = input("Season number or YYYY/YY | P for Phase 1 | Enter to cancel > ").strip()
    if not choice:
        return None
    if choice.lower() == "p":
        return None, raw, PlayerSimilarityEngine(build_feature_table(raw)), MIN_90S
    if choice in seasons:
        season = choice
    elif choice in map(str, range(1, len(seasons) + 1)):
        season = seasons[int(choice) - 1]
    else:
        raise ValueError("Choose a listed season.")
    records = spells[spells.season == season]
    table, minutes = season_pool(records, season)
    weights = engine.importance if engine.profile == "custom" else None
    return season, records, PlayerSimilarityEngine(table, engine.metric, engine.profile, weights), minutes


def configure(records, season, threshold):
    metric = {"": "euclidean", "1": "euclidean", "2": "cosine", "3": "manhattan"}.get(
        input("Distance [1] Euclidean   2 Cosine   3 Manhattan > ").strip())
    profile = {"": "balanced", "1": "balanced", "2": "uniform", "3": "custom"}.get(
        input("Weights [1] Balanced   2 Uniform   3 Custom > ").strip())
    if not metric or not profile:
        raise ValueError("Unknown metric or profile number.")
    weights = None
    if profile == "custom":
        print("Group importance. 0 disables a group, 2 doubles its weight budget.")
        weights = {g: float(input(f"{g} [1] > ") or 1) for g in GROUPS}
    if season:
        table, threshold = season_pool(records, season, threshold)
    else:
        threshold = float(input(f"Minimum 90s [{MIN_90S}] > ") or MIN_90S)
        table = build_feature_table(records, threshold)
    return PlayerSimilarityEngine(table, metric, profile, weights), threshold


def benchmark(engine, raw, records, season):
    split = input("Pair split [dev] or test (reserve for final review) > ").strip() or "dev"
    pairs = read_pairs(split=split)
    if season:
        roster = add_player_id(raw).set_index("player_id")
        total = len(pairs)
        pairs, links = reconcile(pairs, roster, records, engine.table)
        print(f"{season}: {len(pairs)}/{total} pairs available. Check historical role changes.")
        changed = links[links.status != "same club"]
        if not changed.empty:
            show(changed)
    baseline = PlayerSimilarityEngine(engine.table, profile="uniform")
    print("Evaluating unrestricted searches across 10 noise samples...")
    scores, ranks = evaluate(engine, pairs, reference=baseline)
    original, _ = evaluate(baseline, pairs)
    print("Reference = uniform Euclidean. Fractions range from 0 to 1.")
    show(pd.DataFrame({"current": scores, "reference": original}))
    print("Current pair ranks (similar lower, different higher). Missing ranks are excluded.")
    show(ranks)
    print("Small example sets are illustrative. A dash means unavailable.")


def main():
    raw = load_raw()
    records = raw
    season = spells = None
    threshold = MIN_90S
    engine = PlayerSimilarityEngine(build_feature_table(raw))
    actions = {"1": search, "2": compare, "3": inspect_player}
    while True:
        label = season or f"{PARTIAL_SEASON} Phase 1"
        if season in (None, PARTIAL_SEASON):
            label += " (partial)"
        unit = "min" if season else "reported 90s"
        print(f"\nFOOTY ATTRIBUTE SCOUT  |  {label}  |  {len(engine.table)} club spells\n"
              f"{engine.metric} / {engine.profile}  |  minimum {threshold:g} {unit}")
        if engine.profile == "custom":
            print("Group importance:", engine.importance)
        print("1  Find similar players      2  Compare two players\n"
              "3  View player profile       4  Change model and minutes\n"
              "5  Evaluate model            6  Explore dataset\n"
              "7  Change season             0  Exit")
        choice = input("Choose > ").strip()
        try:
            if choice == "0":
                return
            if choice == "4":
                engine, threshold = configure(records, season, threshold)
            elif choice == "5":
                benchmark(engine, raw, records, season)
            elif choice == "6":
                print(f"{len(records)} raw records | {len(engine.features)} per-90 features")
                show(pd.crosstab(engine.table.Comp, engine.table.primary_pos, margins=True))
            elif choice == "7":
                if spells is None:
                    spells = load_spells()
                selection = change_season(spells, raw, engine)
                if selection:
                    season, records, engine, threshold = selection
            elif choice in actions:
                actions[choice](engine)
            else:
                print("Choose a menu number from 0 to 7.")
        except (ValueError, OSError, KeyError) as error:
            print(f"Could not complete that action. {error}")


if __name__ == "__main__":
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(errors="replace")
    try:
        main()
    except (EOFError, KeyboardInterrupt):
        print("\nGoodbye.")
    except (ValueError, OSError) as error:
        sys.exit(f"Check the dataset at {RAW_PATH}. {error}")
