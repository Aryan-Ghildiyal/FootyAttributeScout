
from src.data import (
    load_raw,
    add_player_id,
    add_primary_position,
    build_feature_table,
    feature_columns
)

# 1. Load original dataset
df = load_raw("players_data.csv")

print("Original dataset:", df.shape)

# 2. Test player ID creation
df = add_player_id(df)

print("\nPlayer IDs created successfully!")

# 3. Test primary position
df = add_primary_position(df)

print("\nPrimary positions:")
print(df[["Player", "Pos", "primary_pos"]].head())

# 4. Build final feature table
players = build_feature_table(df)

print("\nFinal feature table:")
print(players.head())

# 5. Check dataset dimensions
print("\nFinal shape:", players.shape)

# 6. Check competitions
print("\nCompetitions:")
print(players["Comp"].value_counts())

# 7. Check ML features
print("\nFeatures:")
print(feature_columns())

# 8. Check for duplicate IDs
print("\nDuplicate IDs:", players.index.duplicated().sum())
