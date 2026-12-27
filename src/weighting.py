"""Translate group importance into multipliers for standardised coordinates."""
from math import sqrt, isfinite
from numbers import Real

import pandas as pd

from .config import GROUPS


def feature_weights(features, profile="balanced", importance=None, metric="euclidean"):
    """Return multipliers in feature order. Omitted custom groups default to one."""
    grouped = [f for group in GROUPS.values() for f in group]
    if (sorted(grouped) != sorted(features) or len(set(grouped)) != len(grouped)
            or not all(GROUPS.values())):
        raise ValueError("Each feature must appear exactly once in a nonempty group.")
    if profile not in ("uniform", "balanced", "custom"):
        raise ValueError("Choose uniform, balanced or custom.")
    if profile == "custom":
        if not isinstance(importance, dict) or not importance or importance.keys() - GROUPS.keys():
            raise ValueError("Supply a custom dictionary with known group names.")
    elif importance is not None:
        raise ValueError("Group importance requires the custom profile.")

    weights = {}
    for group, columns in GROUPS.items():
        value = (importance or {}).get(group, 1)
        if isinstance(value, bool) or not isinstance(value, Real) or not isfinite(value) or value < 0:
            raise ValueError(f"Invalid importance for {group}. Use a finite nonnegative number.")
        # L1 adds absolute gaps directly. L2 and cosine use squared coordinates.
        budget = value / len(columns)
        scale = budget if metric == "manhattan" else sqrt(budget)
        if profile == "uniform":
            scale = 1
        weights.update(dict.fromkeys(columns, scale))
    if not any(weights.values()):
        raise ValueError("At least one group must have positive importance.")
    return pd.Series(weights, index=features, dtype=float)
