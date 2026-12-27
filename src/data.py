"""Validate input and construct one per-90 profile per eligible player and club."""
import numpy as np
import pandas as pd

from .config import COUNTING_FEATURES, MIN_90S, RAW_PATH


def load_raw(path=RAW_PATH):
    return pd.read_csv(path)


def add_player_id(df):
    df = df.copy()
    df["player_id"] = df["Player"].str.strip() + " (" + df["Squad"].str.strip() + ")"
    duplicate = df["player_id"].duplicated()
    if duplicate.any():
        raise ValueError(f"Duplicate player and club: {df.loc[duplicate, 'player_id'].iloc[0]}")
    return df


def add_primary_position(df):
    df = df.copy()
    pos = df["Pos"].str.replace(" ", "", regex=False)
    invalid = ~pos.str.fullmatch(r"(?:GK|DF|MF|FW)(?:,(?:GK|DF|MF|FW))*", na=False)
    if invalid.any():
        raise ValueError(f"Unexpected position: {pos[invalid].iloc[0]}")
    parts = pos.str.split(",")
    df["primary_pos"] = parts.str[0]
    df["secondary_pos"] = parts.str[1]
    return df


def feature_columns():
    return list(COUNTING_FEATURES.values())


def _validate_numbers(df, columns):
    for col in columns:
        values = df[col]
        if (not pd.api.types.is_numeric_dtype(values) or pd.api.types.is_bool_dtype(values)
                or values.isna().any() or not np.isfinite(values).all() or (values < 0).any()):
            raise ValueError(f"{col} must contain finite, nonnegative numbers without blanks.")


def build_feature_table(df, min_90s=MIN_90S):
    info = ["Player", "Squad", "Comp", "Pos", "Age", "90s"]
    missing = [c for c in info + list(COUNTING_FEATURES) if c not in df]
    if missing:
        raise ValueError(f"Missing CSV columns: {missing}")
    if not np.isfinite(min_90s) or min_90s < 0:
        raise ValueError("Minimum 90s must be finite and nonnegative.")
    df = df.copy()
    for col in ("Player", "Squad", "Comp", "Pos"):
        if not df[col].map(lambda x: isinstance(x, str) and bool(x.strip())).all():
            raise ValueError(f"Missing or invalid text in {col}.")
        df[col] = df[col].str.strip()
    _validate_numbers(df, ["90s"])
    df = add_primary_position(add_player_id(df))
    df = df[(df.primary_pos != "GK") & (df["90s"] > 0) & (df["90s"] >= min_90s)]
    if df.empty:
        raise ValueError("No eligible outfield players. Check the minimum playing time.")
    _validate_numbers(df, ["Age", *COUNTING_FEATURES])
    if (df.Age == 0).any():
        raise ValueError("Age must be positive.")
    rates = df[list(COUNTING_FEATURES)].div(df["90s"], axis=0)
    rates.columns = feature_columns()
    _validate_numbers(rates, rates.columns)
    metadata = df[["player_id", *info, "primary_pos", "secondary_pos"]]
    return pd.concat([metadata, rates], axis=1).set_index("player_id")
