"""Load historical and partial-season club spells without changing Phase 1."""
import numpy as np
import pandas as pd

from .config import COUNTING_FEATURES, RAW_PATH, ROOT
from .data import build_feature_table

HISTORY_PATH = RAW_PATH.with_name("players_2017_2025.csv")
OUTPUT_PATH = ROOT / "data" / "processed" / "player_seasons.csv"
PARTIAL_SEASON = "2025/26"
LEAGUES = {
    "ENG-Premier League": "eng Premier League", "ESP-La Liga": "es La Liga",
    "GER-Bundesliga": "de Bundesliga", "FRA-Ligue 1": "fr Ligue 1",
    "ITA-Serie A": "it Serie A",
}
# Source totals only. Derived per-90 fields in the input would be divided twice.
HISTORY_COLUMNS = {
    "player": "Player", "team": "Squad", "league": "Comp", "pos_": "Pos",
    "age_": "Age", "born_": "Born", "Playing Time_Min": "Min",
    "Playing Time_90s": "90s", "Expected_npxG": "npxG", "Expected_xAG": "xAG",
    "Standard_Sh": "Sh", "Standard_SoT": "SoT", "SCA_SCA": "SCA",
    "KP_": "KP", "PPA_": "PPA", "CrsPA_": "CrsPA", "Progression_PrgP": "PrgP",
    "Total_Cmp": "Cmp", "Progression_PrgC": "PrgC", "Take-Ons_Succ": "Succ",
    "Progression_PrgR": "PrgR", "Carries_Carries": "Carries", "Tackles_Tkl": "Tkl",
    "Performance_Int": "Int_stats_misc", "Clr_": "Clr", "Blocks_Blocks": "Blocks_stats_defense",
    "Performance_Recov": "Recov", "Aerial Duels_Won": "Won",
    "Touches_Touches": "Touches", "Touches_Att Pen": "Att Pen", "Touches_Def Pen": "Def Pen",
}
KEY = ["season", "Comp", "Squad", "Player"]


def load_spells(history_path=HISTORY_PATH, current_path=RAW_PATH):
    """Keep one raw row per source record, including records needing review."""
    history = pd.read_csv(history_path, sep=";", decimal=",", dtype={"season": str},
                          usecols=["season", *HISTORY_COLUMNS])
    history = history.rename(columns=HISTORY_COLUMNS)
    seasons = {f"{i}{i+1}": f"20{i}/{i+1}" for i in range(17, 25)}
    history["season"] = history.season.map(seasons)
    history["Comp"] = history.Comp.map(LEAGUES)
    current = pd.read_csv(current_path, usecols=list(HISTORY_COLUMNS.values()))
    current["season"] = PARTIAL_SEASON
    frame = pd.concat([history, current], ignore_index=True)
    for col in KEY + ["Pos"]:
        frame[col] = frame[col].str.strip()
    if frame.season.isna().any() or not frame.Comp.isin(LEAGUES.values()).all():
        raise ValueError("Unknown season or competition. Check source mappings.")
    frame["is_partial_season"] = frame.season.eq(PARTIAL_SEASON)
    return frame.rename(columns={"90s": "reported_90s"})


def prepare_spells(frame, min_minutes=270, *, reported=False):
    """Return eligible totals and excluded rows with one primary reason per record.

    reported=True reproduces Phase 1 eligibility and denominators using rounded 90s.
    Quarantine every conflicting record rather than choosing a row arbitrarily.
    """
    if not np.isfinite(min_minutes) or min_minutes < 0:
        raise ValueError("Minimum minutes must be finite and nonnegative.")
    data = frame.copy()
    numeric = ["Min", "reported_90s", "Age", "Born", *COUNTING_FEATURES]
    data[numeric] = data[numeric].apply(pd.to_numeric, errors="coerce")
    data["90s"] = data.reported_90s if reported else data.Min / 90
    missing_key = data[KEY].fillna("").eq("").any(axis=1)
    valid_pos = data.Pos.str.fullmatch(r"(?:GK|DF|MF|FW)(?:,(?:GK|DF|MF|FW))*", na=False)
    invalid_time = (~np.isfinite(data.Min) | (data.Min <= 0) |
                    ~np.isfinite(data["90s"]) | (data["90s"] <= 0))
    counts = data[list(COUNTING_FEATURES)]
    bad_stats = (~np.isfinite(counts) | (counts < 0)).any(axis=1)
    bad_age = ~np.isfinite(data.Age) | (data.Age <= 0)
    bad_birth = ~np.isfinite(data.Born) | (data.Born % 1 != 0) | (data.Born <= 0)
    too_short = data["90s"] < min_minutes / 90 if reported else data.Min < min_minutes
    data["reason"] = np.select(
        [missing_key, data.duplicated(KEY, keep=False), invalid_time, ~valid_pos,
         data.Pos.str.startswith("GK", na=False), too_short, bad_age | bad_birth, bad_stats],
        ["missing key", "conflicting key", "invalid time", "invalid position",
         "goalkeeper", "below minutes", "invalid age or birth year", "invalid count"],
        default="",
    )
    rejected = data[data.reason.ne("")].copy()
    clean = data[data.reason.eq("")].drop(columns="reason").copy()
    clean["Born"] = clean.Born.astype(int)
    # A matching hint only. Shared names and spelling variants require manual review.
    clean["person_key"] = clean.Player + " | " + clean.Born.astype(str)
    clean["observation_id"] = (clean.season + " | " + clean.Comp + " | " + clean.Squad + " | " + clean.Player)
    return clean, rejected


def season_features(spells, season):
    """Return a Phase 1 compatible feature table for a single season."""
    subset = spells.loc[spells.season.eq(season)].copy()
    if subset.empty:
        raise ValueError(f"No eligible observations for {season}.")
    table = build_feature_table(subset, min_90s=0)
    subset.index = subset.Player + " (" + subset.Squad + ")"
    extra = ["season", "is_partial_season", "Min", "Born", "reported_90s",
             "person_key", "observation_id"]
    return table.join(subset[extra], validate="one_to_one")


def resolve_spell(pid, roster, historical):
    """Prefer the original club among exact name/year matches. Never guess on ties."""
    if pid not in roster.index:
        return None, "unknown source ID"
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


def build_panel(spells):
    """Attach per-90 values to raw totals. Never fit a pooled cross-season scaler."""
    if spells.empty:
        raise ValueError("No eligible observations.")
    tables = [season_features(spells, season) for season in sorted(spells.season.unique())]
    panel = pd.concat(tables).reset_index().set_index("observation_id")
    totals = spells.set_index("observation_id")[list(COUNTING_FEATURES)]
    return panel.join(totals, validate="one_to_one")


if __name__ == "__main__":
    clean, excluded = prepare_spells(load_spells())
    panel = build_panel(clean)
    OUTPUT_PATH.parent.mkdir(parents=True, exist_ok=True)
    panel.to_csv(OUTPUT_PATH, encoding="utf-8-sig")
    print(panel.groupby("season").size().to_string())
    print(excluded["reason"].value_counts().to_string())
    print(f"Saved {len(panel)} observations to {OUTPUT_PATH}")
