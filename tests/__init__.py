"""Small synthetic data so the tests work without the private CSV."""
import pandas as pd

from src.config import COUNTING_FEATURES


def sample():
    rows = []
    for i, pos in enumerate(["MF,FW", "DF", "MF", "FW", "GK", "DF"]):
        stats = {key: (i + 1) ** (1 + j % 2) for j, key in enumerate(COUNTING_FEATURES)}
        rows.append(dict(Player=f"P{i}", Squad="Club", Comp="League", Age=24,
                         Pos=pos, **{"90s": 2 if i == 5 else 4}, **stats))
    return pd.DataFrame(rows)
