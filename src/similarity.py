"""Step 2: scale the features and find the most similar players."""
import numpy as np
import pandas as pd
from sklearn.neighbors import NearestNeighbors
from sklearn.preprocessing import StandardScaler

from .data import feature_columns


class PlayerSimilarityEngine:
    """Finds players whose per-90 statistical profile is closest to a given player.

    Usage:
        engine = PlayerSimilarityEngine(feature_table, metric="cosine")
        engine.find_similar("Rodri", n=5)
    """

    def __init__(self, feature_table: pd.DataFrame, metric: str = "euclidean"):
        self.table = feature_table
        self.metric = metric
        self.features = feature_columns()

        # 1. Scale: every feature gets mean 0 and std 1 (z-scores).
        self.scaler = StandardScaler()
        X = self.scaler.fit_transform(self.table[self.features])
        self.X = pd.DataFrame(X, index=self.table.index, columns=self.features)

        # 2. Build the neighbour-search index on the scaled data.
        #    brute force is fine (and exact) for ~1,000 players.
        self.nn = NearestNeighbors(metric=metric, algorithm="brute")
        self.nn.fit(self.X.values)

    # ---------- helpers ----------
    def resolve_player(self, query: str) -> str:
        """Turn a user-typed name into one exact player_id.

        Raises an error with suggestions if the name is missing or ambiguous,
        instead of silently guessing."""
        if query in self.table.index:                      # exact "Name (Squad)"
            return query
        exact = self.table.index[self.table["Player"].str.lower() == query.lower()].tolist()
        if len(exact) == 1:                                # e.g. "Rodri" -> only one exact Rodri
            return exact[0]
        mask = self.table["Player"].str.contains(query, case=False, regex=False)
        matches = exact if len(exact) > 1 else self.table.index[mask].tolist()
        if len(matches) == 1:
            return matches[0]
        if len(matches) == 0:
            raise KeyError(
                f"No player matching '{query}'. Either the name is misspelled "
                f"or the player was filtered out (e.g. too few minutes / goalkeeper)."
            )
        raise KeyError(f"'{query}' is ambiguous. Did you mean one of: {matches[:10]}")

    # ---------- main API ----------
    def find_similar(self, query: str, n: int = 5, same_position: bool = False) -> pd.DataFrame:
        """Return the n most similar players to `query`.

        same_position=True restricts results to the same primary position
        (FW/MF/DF) - useful when you want a like-for-like replacement."""
        pid = self.resolve_player(query)
        target = self.X.loc[[pid]].values

        # Ask for extra neighbours, because we will throw some away
        # (the player himself, and maybe other positions).
        k = min(len(self.X), 10 * n + 1) if same_position else n + 1
        distances, idx = self.nn.kneighbors(target, n_neighbors=k)

        result = self.table.iloc[idx[0]][["Player", "Squad", "Comp", "primary_pos", "Age", "90s"]].copy()
        result["distance"] = distances[0]
        result = result.drop(index=pid)                    # remove the player himself

        if same_position:
            result = result[result["primary_pos"] == self.table.loc[pid, "primary_pos"]]
        return result.head(n).round({"distance": 3})

    def explain_pair(self, query_a: str, query_b: str, top: int = 5) -> pd.DataFrame:
        """Compare two players feature by feature (in z-scores).

        Returns the `top` features where they are most alike, then the `top`
        where they differ most. Use it to sanity-check WHY the engine
        thinks two players are (dis)similar."""
        a, b = self.resolve_player(query_a), self.resolve_player(query_b)
        out = pd.DataFrame({a: self.X.loc[a], b: self.X.loc[b]})
        out["abs_diff"] = (out[a] - out[b]).abs()
        out = out.sort_values("abs_diff").round(2)
        return pd.concat([out.head(top), out.tail(top)])
