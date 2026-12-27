import unittest

import numpy as np

from src.data import build_feature_table
from src.evaluation import evaluate, hit_rate, mean_reciprocal_rank, overlap_at_k, read_pairs
from src.similarity import PlayerSimilarityEngine
from tests import sample


class EvaluationTests(unittest.TestCase):
    def test_metrics(self):
        self.assertEqual(hit_rate([1, 4], 2), 0.5)
        self.assertEqual(mean_reciprocal_rank([1, 4]), 0.625)
        self.assertEqual(overlap_at_k(np.array([[1, 2]]), np.array([[2, 3]]))[0], 0.5)

    def test_evaluation(self):
        engine = PlayerSimilarityEngine(build_feature_table(sample()))
        pairs = read_pairs().iloc[:0].copy()
        pairs.loc[0, ["player_a", "player_b", "label"]] = ["P0", "P1", "similar"]
        pairs.loc[1, ["player_a", "player_b", "label"]] = ["P0", "gone", "different"]
        scores, ranked = evaluate(engine, pairs, k=2, reference=engine, seeds=[0, 1])
        self.assertEqual(scores["reference overlap @2"], 1)
        self.assertEqual(scores["similar MRR"], 1)
        self.assertTrue(ranked.issue.iloc[1])
        self.assertTrue(np.isnan(scores["different median rank"]))

    def test_empty_split(self):
        engine = PlayerSimilarityEngine(build_feature_table(sample()))
        scores, _ = evaluate(engine, read_pairs().iloc[:0], seeds=[0])
        self.assertTrue(np.isnan(scores["similar MRR"]))
