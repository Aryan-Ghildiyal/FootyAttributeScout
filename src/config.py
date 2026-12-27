"""Central place for settings you will want to experiment with."""

from pathlib import Path

# Minimum number of full matches' worth of playing time ("90s") to be included.
# Players with very few minutes produce noisy per-90 numbers (see Step 1 notes).
MIN_90S = 3.0

# Raw counting stats we turn into "per 90 minutes" rates.
# Keys = column names in the CSV (some have suffixes like _stats_defense
# because the CSV was built by merging several FBref tables).
# Values = the readable name we use inside our project.
COUNTING_FEATURES = {
    # Attacking output
    "npxG": "npxG_p90",              # non-penalty expected goals
    "xAG": "xAG_p90",                # expected assisted goals
    "Sh": "shots_p90",
    "SoT": "shots_on_target_p90",
    "SCA": "shot_creating_actions_p90",
    # Passing / creation
    "KP": "key_passes_p90",
    "PPA": "passes_into_box_p90",
    "CrsPA": "crosses_into_box_p90",
    "PrgP": "progressive_passes_p90",
    "Cmp": "passes_completed_p90",
    # Carrying / dribbling
    "PrgC": "progressive_carries_p90",
    "Succ": "dribbles_won_p90",
    "PrgR": "progressive_passes_received_p90",
    "Carries": "carries_p90",
    # Defending
    "Tkl": "tackles_p90",
    "Int_stats_misc": "interceptions_p90",
    "Clr": "clearances_p90",
    "Blocks_stats_defense": "blocks_p90",
    "Recov": "ball_recoveries_p90",
    # Duels / presence
    "Won": "aerials_won_p90",
    "Touches": "touches_p90",
    "Att Pen": "touches_att_box_p90",
    "Def Pen": "touches_def_box_p90",
}

ROOT = Path(__file__).resolve().parents[1]
RAW_PATH = ROOT / "data" / "raw" / "players_data.csv"
PAIRS_PATH = ROOT / "data" / "validation" / "player_pairs.csv"

GROUPS = {
    "finishing": ("npxG_p90", "shots_p90", "shots_on_target_p90", "touches_att_box_p90"),
    "creation": ("xAG_p90", "shot_creating_actions_p90", "key_passes_p90",
                 "passes_into_box_p90", "crosses_into_box_p90"),
    "progression": ("progressive_passes_p90", "progressive_carries_p90",
                    "dribbles_won_p90", "progressive_passes_received_p90"),
    "defending": ("tackles_p90", "interceptions_p90", "clearances_p90", "blocks_p90",
                  "ball_recoveries_p90", "aerials_won_p90", "touches_def_box_p90"),
    "volume": ("passes_completed_p90", "carries_p90", "touches_p90"),
}
