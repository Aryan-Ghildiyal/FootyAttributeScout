import unittest
from types import SimpleNamespace

import numpy as np
import pandas as pd

from benchmarks.playing_time import neighbourhood_gaps, sampled_pool, summarize


class PlayingTimeTests(unittest.TestCase):
    def test_sampling_preserves_endpoints_and_order(self):
        pool = pd.DataFrame({"x": range(9)}, index=list("abcdefghi"))
        subset = sampled_pool(pool, {"e", "a"}, 5, 4)
        self.assertEqual(len(subset), 5)
        self.assertTrue({"e", "a"}.issubset(subset.index))
        self.assertTrue(subset.index.is_monotonic_increasing)
        pd.testing.assert_frame_equal(subset, sampled_pool(pool, {"a", "e"}, 5, 4))
        pd.testing.assert_frame_equal(pool, sampled_pool(pool, {"e"}, 9, 1))
        for required, size in [({"missing"}, 4), ({"a", "b"}, 1), ({"b"}, 10)]:
            with self.assertRaises(ValueError):
                sampled_pool(pool, required, size, 1)

    def test_neighbour_gap_omits_self_and_handles_ties(self):
        model = SimpleNamespace(weighted=pd.DataFrame({"x": [0, 1, 2, 3, 4, 6, 10]}),
                                metric="euclidean")
        gaps = neighbourhood_gaps(model)
        self.assertEqual(gaps[0], 4)
        self.assertTrue(np.all(gaps >= 0))
        model.weighted["x"] = 0
        self.assertTrue(np.all(neighbourhood_gaps(model) == 0))

    def test_summary_denominators(self):
        rows = pd.DataFrame({"label": ["similar", "similar", "different"], "rank": [1, 11, 90]})
        summary = summarize(rows, 101)
        self.assertEqual(summary["similar_median_pool_pct"], 6)
        self.assertEqual(summary["hit_rate5"], 0.5)
        self.assertEqual(summary["negative"], 1)
        rows.loc[0, "rank"] = np.nan
        with self.assertRaises(ValueError):
            summarize(rows, 101)
