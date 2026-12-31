import tempfile
import unittest
from pathlib import Path

import pandas as pd

from src import monitor, replay
from src.clean_data import load_clean_data
from src.feature_engineering import training_data


class TestMonitoringLogs(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.reference, _ = training_data(load_clean_data())
        cls.baseline = {"MAE_USD": 16000, "RMSE_USD": 23000}

    def records(self, date):
        large = self.reference.nlargest(50, "GrLivArea")
        return [
            {"prediction_id": f"{date}-{i}", "timestamp_utc": date, "model_version": "1.0.0",
             "model_inputs": row, "estimated_price": 100000, "lower_bound": 50000, "upper_bound": 150000}
            for i, row in enumerate(large.to_dict("records"))
        ]

    def analyse(self, records):
        return monitor.analyse(monitor.predictions_table(records), pd.DataFrame(),
                               self.reference, self.baseline, invalid_requests=None)

    def test_utc_weeks_and_gap(self):
        records = (self.records("2026-01-05T01:00:00+07:00") + self.records("2026-01-05T00:00:00Z")
                   + self.records("2026-01-19T00:00:00Z"))
        result = self.analyse(records[::-1])
        self.assertEqual([b["batch"] for b in result["batches"]], ["2025-12-29", "2026-01-05", "2026-01-19"])
        self.assertEqual([b["status"] for b in result["batches"]], ["watch", "review_retraining", "watch"])
        self.assertIsNone(result["invalid_rate"])
        self.assertIn("invalid requests: N/A", monitor.html_report(dict(result, source="live")))

    def test_replay_keeps_named_batches_and_separate_reports(self):
        records = self.records("2026-01-01T00:00:00Z")
        simulation = [dict(r, source="replay_simulation", batch="normal_1") for r in records]
        self.assertEqual(self.analyse(simulation)["batches"][0]["batch"], "normal_1")
        with self.assertRaises(ValueError):
            self.analyse(simulation + records)
        with self.assertRaises(ValueError):
            monitor.report_directory("live", monitor.ROOT / "reports/monitoring")
        with self.assertRaises(ValueError):
            monitor.report_directory("replay_simulation", monitor.ROOT / "reports/monitoring_live")

    def test_multiple_versions_are_rejected(self):
        records = self.records("2026-01-01T00:00:00Z")
        records[0]["model_version"] = "1.1.0"
        with self.assertRaises(ValueError):
            self.analyse(records)

    def test_replay_rejections_are_counted_per_request_and_reset(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp)
            row = {"Id": 3, "status": 422}
            replay.save_logs(path, [], [row, row])
            self.assertEqual(monitor.read_jsonl(path / "invalid_requests.jsonl"), ([row, row], 0))
            replay.save_logs(path, [], [])
            self.assertEqual((path / "invalid_requests.jsonl").read_text(), "")
