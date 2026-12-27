"""Exact search and explanations in the same weighted feature space."""
import numpy as np
import pandas as pd
from scipy.spatial.distance import cdist
from sklearn.preprocessing import StandardScaler

from .config import GROUPS
from .data import feature_columns
from .weighting import feature_weights


def distances(queries, candidates, metric):
    """Cosine has no direction for a zero vector. Treat it as neutral (distance 1)."""
    result = cdist(queries, candidates, metric="cityblock" if metric == "manhattan" else metric)
    if metric == "cosine":
        result[np.isnan(result)] = 1
    return result


class PlayerSimilarityEngine:
    def __init__(self, feature_table, metric="euclidean", profile="balanced", importance=None):
        if metric not in ("euclidean", "cosine", "manhattan"):
            raise ValueError("Choose euclidean, cosine or manhattan.")
        self.table = feature_table
        self.metric = metric
        self.profile = profile
        self.features = feature_columns()
        self.weights = feature_weights(self.features, profile, importance, metric)
        self.importance = {g: (importance or {}).get(g, 1) for g in GROUPS}
        self.scaler = StandardScaler()
        z = self.scaler.fit_transform(self.table[self.features])
        self.X = pd.DataFrame(z, index=self.table.index, columns=self.features)
        self.weighted = self.X.mul(self.weights, axis="columns")

    def resolve_player(self, query):
        query = query.strip()
        if not query:
            raise ValueError("Enter a player name.")
        if query in self.table.index:
            return query
        names = self.table["Player"]
        matches = self.table.index[names.str.casefold() == query.casefold()]
        if not len(matches):
            matches = self.table.index[names.str.contains(query, case=False, regex=False)]
        if len(matches) == 1:
            return matches[0]
        if not len(matches):
            raise KeyError(f"No eligible player matching '{query}'. Check spelling and minutes.")
        raise KeyError(f"Ambiguous name. Use a full ID from {matches[:10].tolist()}")

    def ranked_distances(self, query, same_position=False):
        pid = self.resolve_player(query)
        eligible = self.table.index != pid
        if same_position:
            eligible &= self.table.primary_pos.eq(self.table.at[pid, "primary_pos"]).to_numpy()
        pool = self.weighted.loc[eligible]
        d = distances(self.weighted.loc[[pid]], pool, self.metric)[0]
        return pd.Series(d, index=pool.index, name="distance").sort_values(kind="stable")

    def find_similar(self, query, n=5, same_position=False):
        if not isinstance(n, int) or isinstance(n, bool) or n < 1:
            raise ValueError("Request a positive whole number of neighbours.")
        nearest = self.ranked_distances(query, same_position).head(n)
        cols = ["Player", "Squad", "Comp", "primary_pos", "secondary_pos", "Age", "90s"]
        result = self.table.loc[nearest.index, cols].copy()
        result["distance"] = nearest.round(3)
        return result

    def explain_pair(self, query_a, query_b, top=5):
        """Show the closest and most different features, or all when top=None."""
        a, b = self.resolve_player(query_a), self.resolve_player(query_b)
        x, y = self.weighted.loc[a], self.weighted.loc[b]
        if self.metric == "cosine":
            nx, ny = np.linalg.norm(x), np.linalg.norm(y)
            if nx == 0 or ny == 0:
                raise ValueError("A zero profile has no cosine direction. Try Euclidean.")
            # For unit vectors, half their squared separation equals cosine distance.
            contribution = (x / nx - y / ny).pow(2) / 2
        elif self.metric == "manhattan":
            contribution = (x - y).abs()
        else:
            contribution = (x - y).pow(2)
        total = contribution.sum()
        groups = {f: g for g, cols in GROUPS.items() for f in cols}
        details = pd.DataFrame({
            "group": pd.Series(groups),
            "A_p90": self.table.loc[a, self.features].astype(float),
            "B_p90": self.table.loc[b, self.features].astype(float),
            "abs_diff": (self.X.loc[a] - self.X.loc[b]).abs(),
            "contribution": contribution,
            "share_pct": 100 * contribution / total if total else 0.0,
        }).sort_values("contribution", kind="stable")
        if top is None or 2 * top >= len(details):
            return details
        if top < 1:
            raise ValueError("top must be positive.")
        return pd.concat([details.head(top), details.tail(top)])

    def explain_groups(self, query_a, query_b):
        details = self.explain_pair(query_a, query_b, top=None)
        return details.groupby("group")[["contribution", "share_pct"]].sum().sort_values(
            "contribution", ascending=False
        )
