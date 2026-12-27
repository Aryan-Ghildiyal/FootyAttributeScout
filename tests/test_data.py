import unittest

from src.data import build_feature_table, feature_columns
from tests import sample


class DataTests(unittest.TestCase):
    def test_rates_and_eligibility(self):
        table = build_feature_table(sample())
        self.assertEqual(len(table), 4)
        self.assertEqual(len(feature_columns()), 23)
        self.assertEqual(table.iloc[0].secondary_pos, "FW")
        self.assertEqual(table.iloc[0].primary_pos, "MF")
        self.assertEqual(table.iloc[0].shots_p90, 0.25)

    def test_bad_data(self):
        for key, value in [("90s", -1), ("Age", 0), ("Pos", "ZZ"), ("Comp", " "),
                           ("Sh", float("inf")), ("Sh", float("nan")), ("Sh", "bad")]:
            with self.subTest(key=key, value=value), self.assertRaises(ValueError):
                build_feature_table(sample().assign(**{key: value}))

    def test_missing_duplicate_and_empty(self):
        raw = sample()
        for table in [raw.drop(columns="Squad"), raw.assign(Player="duplicate"),
                      raw.assign(**{"90s": 0})]:
            with self.assertRaises(ValueError):
                build_feature_table(table, 0)
