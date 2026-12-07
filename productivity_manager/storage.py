"""CSV persistence for task records."""

import csv
from datetime import datetime
from pathlib import Path

from .models import PRIORITIES, STATUSES, parse_date

FIELDS = ["id", "title", "description", "category", "priority", "due_date",
          "status", "created_at", "completed_at"]


class TaskStorage:
    def __init__(self, path: str | Path):
        self.path = Path(path)

    def load(self) -> list[dict[str, str]]:
        if not self.path.exists():
            return []
        tasks: list[dict[str, str]] = []
        try:
            with self.path.open("r", newline="", encoding="utf-8-sig") as file:
                reader = csv.DictReader(file)
                if not reader.fieldnames or not set(FIELDS).issubset(reader.fieldnames):
                    raise ValueError("Task CSV is missing one or more required columns.")
                for line_number, row in enumerate(reader, start=2):
                    task = {field: (row.get(field) or "").strip() for field in FIELDS}
                    if not task["id"] or not task["title"] or not task["category"]:
                        raise ValueError(f"Task CSV has an incomplete record on line {line_number}.")
                    if task["priority"] not in PRIORITIES or task["status"] not in STATUSES:
                        raise ValueError(f"Task CSV has an invalid priority or status on line {line_number}.")
                    try:
                        task["due_date"] = parse_date(task["due_date"], "Due date")
                        datetime.fromisoformat(task["created_at"])
                        if task["completed_at"]:
                            datetime.fromisoformat(task["completed_at"])
                    except ValueError as exc:
                        raise ValueError(f"Task CSV has invalid date data on line {line_number}: {exc}") from exc
                    tasks.append(task)
        except (OSError, csv.Error) as exc:
            raise RuntimeError(f"Could not read task file: {exc}") from exc
        return tasks

    def save(self, tasks: list[dict[str, str]]) -> None:
        try:
            self.path.parent.mkdir(parents=True, exist_ok=True)
            with self.path.open("w", newline="", encoding="utf-8") as file:
                writer = csv.DictWriter(file, fieldnames=FIELDS, extrasaction="ignore")
                writer.writeheader()
                writer.writerows(tasks)
        except OSError as exc:
            raise RuntimeError(f"Could not save task file: {exc}") from exc
