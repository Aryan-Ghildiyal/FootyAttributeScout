import unittest

import pandas as pd

from src.data import build_feature_table
from src.similarity import PlayerSimilarityEngine
from tests import sample


class SearchTests(unittest.TestCase):
    def test_exact_position_search(self):
        raw = sample()
        # More than 10 closer defenders would exhaust the previous search for n=1.
        extras = [raw.iloc[[1]].assign(Player=f"D{i}") for i in range(15)]
        engine = PlayerSimilarityEngine(build_feature_table(pd.concat([raw, *extras])))
        self.assertEqual(engine.find_similar("P0", 1, True).Player.tolist(), ["P2"])
        self.assertTrue(engine.find_similar("P3", 5, True).empty)
        self.assertEqual(len(engine.find_similar("P0", 100)), len(engine.table) - 1)

    def test_manhattan_group_budgets(self):
        engine = PlayerSimilarityEngine(build_feature_table(sample()), "manhattan",
                                        "custom", {"volume": 2, "defending": 0})
        self.assertAlmostEqual(engine.weights["touches_p90"], 2 / 3)
        self.assertEqual(engine.weights["tackles_p90"], 0)
        self.assertEqual(engine.weights["dribbles_won_p90"], 0.25)
        self.assertAlmostEqual(engine.weights.sum(), 5)

    def test_resolution(self):
        engine = PlayerSimilarityEngine(build_feature_table(sample()))
        self.assertEqual(engine.resolve_player("p0"), "P0 (Club)")
        for name in ("P", "Nobody"):
            with self.assertRaises(KeyError):
                engine.resolve_player(name)
        with self.assertRaises(ValueError):
            engine.find_similar("P0", 0)

    def test_explanations_reconstruct_distances(self):
        for metric in ("cosine", "euclidean", "manhattan"):
            engine = PlayerSimilarityEngine(build_feature_table(sample()), metric)
            d = engine.ranked_distances("P0").loc["P3 (Club)"]
            groups = engine.explain_groups("P0", "P3")
            self.assertAlmostEqual(groups.contribution.sum(), d*d if metric == "euclidean" else d)
            self.assertAlmostEqual(groups.share_pct.sum(), 100)
            self.assertEqual(len(engine.explain_pair("P0", "P3", top=None)), 23)
