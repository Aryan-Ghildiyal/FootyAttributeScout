import tempfile
import unittest
from pathlib import Path

import pandas as pd

from src.ingestion import (HISTORY_COLUMNS, build_panel, load_spells,
                           prepare_spells, season_features)
from tests import sample


class IngestionTests(unittest.TestCase):
    def setUp(self):
        self.raw = sample().iloc[:2].rename(columns={"90s": "reported_90s"})
        self.raw = self.raw.assign(Min=360, Born=2000, season="2024/25",
                                   is_partial_season=False)

    def test_formats_and_season_boundary(self):
        current = self.raw.drop(columns=["season", "is_partial_season"]).rename(
            columns={"reported_90s": "90s"})
        current["Comp"] = "eng Premier League"
        current["npxG"] = 1.2
        history = current.rename(columns={v: k for k, v in HISTORY_COLUMNS.items()})
        history["season"] = 2425
        history["league"] = "ENG-Premier League"
        with tempfile.TemporaryDirectory() as folder:
            old, new = Path(folder) / "old.csv", Path(folder) / "new.csv"
            history.to_csv(old, index=False, sep=";", decimal=",")
            current.to_csv(new, index=False)
            clean, rejected = prepare_spells(load_spells(old, new))
        self.assertTrue(rejected.empty)
        panel = build_panel(clean)
        self.assertEqual(panel.season.tolist(), ["2024/25"] * 2 + ["2025/26"] * 2)
        self.assertEqual(panel.is_partial_season.sum(), 2)
        self.assertTrue(panel.npxG_p90.eq(0.3).all())
        self.assertTrue(panel.index.is_unique)
        self.assertEqual(panel.person_key.nunique(), 2)

    def test_minutes_and_denominator(self):
        raw = self.raw.assign(Min=[266, 271], reported_90s=3.0)
        exact, rejected = prepare_spells(raw)
        legacy, _ = prepare_spells(raw, reported=True)
        self.assertEqual(len(legacy), 2)
        self.assertEqual(rejected.reason.tolist(), ["below minutes"])
        t = season_features(exact, "2024/25")
        self.assertAlmostEqual(t.iloc[0].shots_p90, raw.iloc[1].Sh * 90 / 271)
        with self.assertRaises(ValueError):
            season_features(exact, "2023/24")

    def test_conflicting_rows_and_transfers(self):
        extra = self.raw.iloc[:1]
        data = pd.concat([self.raw, extra.assign(Sh=8), extra.assign(Squad="New")])
        clean, rejected = prepare_spells(data)
        self.assertEqual(rejected.reason.tolist(), ["conflicting key"] * 2)
        self.assertEqual(len(clean), 2)
        transfers, _ = prepare_spells(pd.concat([extra, extra.assign(Squad="New")]))
        self.assertEqual(len(build_panel(transfers)), 2)
        self.assertEqual(transfers.person_key.nunique(), 1)

    def test_missing_and_invalid(self):
        raw = pd.concat([self.raw.assign(Pos=[None, "GK"]), self.raw.assign(Sh=-1, Squad="B"),
                         self.raw.assign(Min=0, Squad="C")], ignore_index=True)
        clean, excluded = prepare_spells(raw)
        self.assertTrue(clean.empty)
        self.assertEqual(set(excluded.reason), {"invalid position", "goalkeeper",
                                                "invalid count", "invalid time"})
        with self.assertRaises(ValueError):
            prepare_spells(raw, -1)
