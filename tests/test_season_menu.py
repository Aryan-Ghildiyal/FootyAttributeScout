import io
import unittest
from contextlib import redirect_stdout
from unittest.mock import patch

import main
from tests import sample


class SeasonMenuTests(unittest.TestCase):
    def test_switch_filter_and_restore(self):
        raw = sample().assign(Min=[360, 360, 360, 360, 360, 180], Born=1999)
        history = raw.rename(columns={"90s": "reported_90s"}).assign(
            season="2024/25", is_partial_season=False)
        inputs = ["4", "2", "2", "", "7", "1", "180", "7", "2024/25", "900",
                  "6", "7", "P", "0"]
        output = io.StringIO()
        with patch("main.load_raw", return_value=raw), patch(
                "main.load_spells", return_value=history) as load, patch(
                "builtins.input", side_effect=inputs), redirect_stdout(output):
            main.main()
        load.assert_called_once()
        log = output.getvalue()
        self.assertIn("Too few players", log)
        self.assertIn("2024/25  |  5 club spells", log)
        self.assertIn("cosine / uniform  |  minimum 180 min", log.split("Too few players")[1])
        self.assertIn("euclidean / balanced  |  minimum 3 reported 90s", log.rsplit("FOOTY", 1)[1])

    def test_missing_history_keeps_phase_one_available(self):
        output = io.StringIO()
        with patch("main.load_raw", return_value=sample()), patch(
                "main.load_spells", side_effect=FileNotFoundError("missing history")), patch(
                "builtins.input", side_effect=["7", "6", "0"]), redirect_stdout(output):
            main.main()
        self.assertIn("6 raw records", output.getvalue().split("missing history")[1])
