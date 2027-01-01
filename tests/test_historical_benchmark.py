import unittest

import pandas as pd

from benchmarks.season_2024_25 import rank_summary
from src.ingestion import reconcile, resolve_spell


class HistoricalBenchmarkTests(unittest.TestCase):
    def setUp(self):
        self.roster = pd.DataFrame([
            ("Alex (Red)", "Alex", 2000, "Red"),
            ("Sam (Blue)", "Sam", 1998, "Blue"),
            ("Max (City)", "Max", 1997, "City"),
        ], columns=["id", "Player", "Born", "Squad"]).set_index("id")
        self.history = pd.DataFrame([
            ("Alex", 2000, "Green"), ("Alex", 2000, "Red"),
            ("Sam", 1998, "Rovers"), ("Sam", 2001, "Blue"),
        ], columns=["Player", "Born", "Squad"])

    def test_exact_club_and_ambiguous_names(self):
        self.assertEqual(resolve_spell("Alex (Red)", self.roster, self.history),
                         ("Alex (Red)", "same club"))
        self.roster.loc["Alex (Red)", "Squad"] = "United"
        self.assertEqual(resolve_spell("Alex (Red)", self.roster, self.history),
                         (None, "ambiguous"))

    def test_transfer_missing_and_filtered_players(self):
        pairs = pd.DataFrame({"player_a": ["Max (City)", "Sam (Blue)"],
                              "player_b": ["Alex (Red)", "Alex (Red)"]}, index=[3, 8])
        eligible = pd.DataFrame(index=["Sam (Rovers)", "Alex (Red)"])
        matched, links = reconcile(pairs, self.roster, self.history, eligible)
        self.assertEqual(matched.index.tolist(), [8])
        self.assertEqual(matched.at[8, "player_a"], "Sam (Rovers)")
        self.assertEqual(links.at["Max (City)", "status"], "absent")
        self.assertEqual(pairs.at[8, "player_a"], "Sam (Blue)")
        _, filtered = reconcile(pairs, self.roster, self.history, eligible.iloc[:1])
        self.assertEqual(filtered.at["Alex (Red)", "status"], "ineligible")

    def test_pool_adjustment_and_shortlist_counts(self):
        summary = rank_summary(pd.Series([5, 10, 11, 8]), pd.Series([True, True, True, False]), 200)
        self.assertEqual(summary["similar_median_pool_pct"], 5)
        self.assertEqual(summary["hits5"], 1)
        self.assertEqual(summary["hits10"], 2)
        self.assertEqual(summary["different_top10"], 1)
