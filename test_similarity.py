
from src.data import load_raw, build_feature_table
from src.similarity import PlayerSimilarityEngine

# 1. Load original dataset
df = load_raw("players_data.csv")

# 2. Build processed feature table
players = build_feature_table(df)

print("Players available:", len(players))

# 3. Create similarity engine
engine = PlayerSimilarityEngine(
    players,
    metric="cosine"
)

# 4. Find similar players
print("\nSimilar players to Rodri:")

similar = engine.find_similar(
    "Rodri",
    n=5
)

print(similar.to_string())

# 5. Find similar players in the same position
print("\nSame-position recommendations:")

similar_position = engine.find_similar(
    "Rodri",
    n=5,
    same_position=True
)

print(similar_position.to_string())

# 6. Explain similarities between two players
print("\nRodri vs Declan Rice:")

comparison = engine.explain_pair(
    "Rodri",
    "Declan Rice",
    top=5
)

print(comparison.to_string())
