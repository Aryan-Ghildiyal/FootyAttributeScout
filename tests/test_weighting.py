import unittest

from src.config import GROUPS
from src.data import feature_columns
from src.weighting import feature_weights


class WeightTests(unittest.TestCase):
    def test_balance_and_order(self):
        features = feature_columns()[::-1]
        weights = feature_weights(features)
        self.assertEqual(list(weights.index), features)
        for cols in GROUPS.values():
            self.assertAlmostEqual(weights[list(cols)].pow(2).sum(), 1)
        self.assertTrue(feature_weights(features, "uniform").eq(1).all())

    def test_custom(self):
        w = feature_weights(feature_columns(), "custom", {"volume": 2, "defending": 0})
        self.assertAlmostEqual(w[list(GROUPS["volume"])].pow(2).sum(), 2)
        self.assertEqual(w["tackles_p90"], 0)

    def test_invalid(self):
        for weights in [None, {}, {"unknown": 1}, {"volume": -1}, {"volume": float("nan")},
                        dict.fromkeys(GROUPS, 0)]:
            with self.assertRaises(ValueError):
                feature_weights(feature_columns(), "custom", weights)
        with self.assertRaises(ValueError):
            feature_weights(feature_columns()[1:])
