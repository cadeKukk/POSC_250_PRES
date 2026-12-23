"""Run from gov_analysis/ with: python -m unittest discover tests"""
import contextlib
import io
import os
import sys
import tempfile
import unittest
from unittest.mock import Mock, patch

import pandas as pd

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from src.collectors.world_bank_collector import WorldBankCollector

GET = "src.collectors.world_bank_collector.requests.get"


def reply(body):
    return Mock(status_code=200, json=Mock(return_value=body))


class WorldBankCollectorTest(unittest.TestCase):
    def fetch(self, *bodies):
        out = io.StringIO()
        with patch(GET, side_effect=[reply(b) for b in bodies]) as get:
            with contextlib.redirect_stdout(out):
                df = WorldBankCollector().fetch_government_effectiveness()
        return df, get, out.getvalue()

    def test_uses_the_current_indicator_code(self):
        _, get, _ = self.fetch([{"pages": 1}, [{"value": 1.0}]])
        self.assertTrue(get.call_args.args[0].endswith("/indicator/GOV_WGI_GE.EST"))

    def test_reads_every_page(self):
        df, get, _ = self.fetch(
            [{"pages": 2}, [{"value": 1.0}]],
            [{"pages": 2}, [{"value": 2.0}]],
        )
        self.assertEqual(df["value"].tolist(), [1.0, 2.0])
        self.assertEqual([c.kwargs["params"]["page"] for c in get.call_args_list], [1, 2])

    def test_prints_the_reason_when_the_api_rejects_a_code(self):
        df, _, printed = self.fetch(
            [{"message": [{"id": "175", "value": "The indicator was not found."}]}]
        )
        self.assertTrue(df.empty)
        self.assertIn("The indicator was not found.", printed)

    def test_no_data_gives_an_empty_table(self):
        df, _, _ = self.fetch([{"pages": 0}, None])
        self.assertTrue(df.empty)

    def test_save_creates_the_output_folder(self):
        start = os.getcwd()
        with tempfile.TemporaryDirectory() as folder:
            os.chdir(folder)
            try:
                with contextlib.redirect_stdout(io.StringIO()):
                    WorldBankCollector().save_data(pd.DataFrame([{"value": 1.0}]), "test")
                self.assertEqual(len(os.listdir("data/raw")), 1)
            finally:
                os.chdir(start)


if __name__ == "__main__":
    unittest.main()
