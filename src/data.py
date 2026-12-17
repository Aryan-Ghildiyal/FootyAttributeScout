"""Step 1: load the raw CSV, clean it, and build a per-90 feature table."""
import pandas as pd

from .config import COUNTING_FEATURES, MIN_90S


def load_raw(path: str) -> pd.DataFrame:
    """Read the CSV exactly as it is. No cleaning here, so we can always
    go back and inspect the untouched data."""
    return pd.read_csv(path)


def add_player_id(df: pd.DataFrame) -> pd.DataFrame:
    """Some players appear twice (transferred mid-season, e.g. one row per club).
    'Player' alone is therefore NOT a unique key. Player + Squad is."""
    df = df.copy()
    df["player_id"] = df["Player"] + " (" + df["Squad"] + ")"
    if df["player_id"].duplicated().any():
        raise ValueError("player_id is still not unique - investigate before continuing.")
    return df


def add_primary_position(df: pd.DataFrame) -> pd.DataFrame:
    """'FW,MF' means 'mainly forward, sometimes midfielder'.
    We keep the first listed position as the primary one."""
    df = df.copy()
    df["primary_pos"] = df["Pos"].str.split(",").str[0]
    return df


def build_feature_table(df: pd.DataFrame, min_90s: float = MIN_90S) -> pd.DataFrame:
    """Return one row per outfield player with per-90 features.

    Index = player_id. Extra info columns (Player, Squad, Comp, primary_pos, 90s)
    are kept alongside the features so we can display results later.
    """
    missing = [c for c in COUNTING_FEATURES if c not in df.columns]
    if missing:
        raise KeyError(f"These configured columns are not in the CSV: {missing}")

    df = add_primary_position(add_player_id(df))

    # 1. Drop goalkeepers: their stats (saves, goals against...) live in totally
    #    different columns, so they need their own engine later.
    df = df[df["primary_pos"] != "GK"]

    # 2. Drop players with too little playing time (noisy per-90 numbers).
    df = df[df["90s"] >= min_90s]

    # 3. Convert totals -> rates: total / number of 90-minute games played.
    per90 = df[list(COUNTING_FEATURES)].div(df["90s"], axis=0)
    per90.columns = [COUNTING_FEATURES[c] for c in per90.columns]

    info = df[["player_id", "Player", "Squad", "Comp", "primary_pos", "Age", "90s"]]
    out = pd.concat([info, per90], axis=1).set_index("player_id")
    return out


def feature_columns() -> list:
    """Names of the numeric feature columns (excludes info columns)."""
    return list(COUNTING_FEATURES.values())
