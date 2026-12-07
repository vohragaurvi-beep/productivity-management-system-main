import csv
import tempfile
import unittest
from pathlib import Path

from productivity_manager.models import make_task, parse_date, set_task_status
from productivity_manager.storage import TaskStorage

try:
    from productivity_manager.analytics import summarize
except ImportError:
    summarize = None


class ModelTests(unittest.TestCase):
    def test_date_must_be_iso_format(self):
        self.assertEqual(parse_date("2026-12-06"), "2026-12-06")
        with self.assertRaises(ValueError):
            parse_date("06/12/2026")

    def test_required_fields_and_enums_are_validated(self):
        with self.assertRaisesRegex(ValueError, "title"):
            make_task("  ", "", "Academic", "High", "2026-12-06")
        with self.assertRaisesRegex(ValueError, "Priority"):
            make_task("Study", "", "Academic", "Urgent", "2026-12-06")

    def test_status_transition_tracks_completion_time(self):
        task = make_task("Study", "", "Academic", "High", "2026-12-06")
        set_task_status(task, "Completed")
        self.assertTrue(task["completed_at"])
        set_task_status(task, "Pending")
        self.assertEqual(task["completed_at"], "")


class StorageAndAnalyticsTests(unittest.TestCase):
    def test_csv_round_trip(self):
        with tempfile.TemporaryDirectory() as folder:
            storage = TaskStorage(Path(folder) / "tasks.csv")
            task = make_task("Study", "Review", "Academic", "Medium", "2026-12-06")
            storage.save([task])
            self.assertEqual(storage.load(), [task])

    def test_malformed_csv_is_reported(self):
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder) / "tasks.csv"
            path.write_text("title,status\nTask,Pending\n", encoding="utf-8")
            with self.assertRaisesRegex(ValueError, "missing"):
                TaskStorage(path).load()

    def test_invalid_record_data_is_reported(self):
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder) / "tasks.csv"
            path.write_text(
                "id,title,description,category,priority,due_date,status,created_at,completed_at\n"
                "1,Task,,Academic,Urgent,2026-12-06,Pending,2026-12-01T10:00:00,\n",
                encoding="utf-8")
            with self.assertRaisesRegex(ValueError, "invalid priority or status"):
                TaskStorage(path).load()

    @unittest.skipIf(summarize is None, "Pandas compiled extensions are blocked in this environment")
    def test_summary_counts_all_three_statuses(self):
        tasks = [
            make_task("Done", "", "Academic", "High", "2026-12-06", "Completed"),
            make_task("Next", "", "Academic", "Low", "2026-12-06", "Pending"),
            make_task("Now", "", "Project", "Medium", "2026-12-06", "In Progress"),
        ]
        result = summarize(tasks)
        self.assertEqual(result["total"], 3)
        self.assertEqual(result["completion_rate"], 100 / 3)
        self.assertEqual(result["status_counts"]["Pending"], 1)
        self.assertEqual(result["status_counts"]["In Progress"], 1)


if __name__ == "__main__":
    unittest.main()
