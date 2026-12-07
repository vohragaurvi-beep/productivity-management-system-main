"""Task fields and validation helpers."""

from datetime import date, datetime
from uuid import uuid4

STATUSES = ("Pending", "In Progress", "Completed")
PRIORITIES = ("Low", "Medium", "High")
DEFAULT_CATEGORIES = ("Academic", "Personal", "Project", "Work", "Other")
DATE_FORMAT = "%Y-%m-%d"


def parse_date(value: str, field_name: str = "date") -> str:
    """Validate and normalize a date in YYYY-MM-DD format."""
    try:
        return datetime.strptime(value.strip(), DATE_FORMAT).date().isoformat()
    except (AttributeError, ValueError) as exc:
        raise ValueError(f"{field_name} must use YYYY-MM-DD format (example: 2026-12-20).") from exc


def make_task(title: str, description: str, category: str, priority: str,
              due_date: str, status: str = "Pending") -> dict[str, str]:
    """Create a validated task dictionary."""
    title = title.strip()
    category = category.strip().title()
    priority = priority.strip().title()
    status = status.strip().title()
    if not title:
        raise ValueError("Task title cannot be empty.")
    if not category:
        raise ValueError("Category cannot be empty.")
    if priority not in PRIORITIES:
        raise ValueError(f"Priority must be one of: {', '.join(PRIORITIES)}.")
    if status not in STATUSES:
        raise ValueError(f"Status must be one of: {', '.join(STATUSES)}.")
    due_date = parse_date(due_date, "Due date")
    now = datetime.now().isoformat(timespec="seconds")
    completed_at = now if status == "Completed" else ""
    return {
        "id": uuid4().hex[:8].upper(), "title": title,
        "description": description.strip(), "category": category,
        "priority": priority, "due_date": due_date, "status": status,
        "created_at": now, "completed_at": completed_at,
    }


def set_task_status(task: dict[str, str], status: str) -> dict[str, str]:
    """Update status and completion timestamp consistently."""
    status = status.strip().title()
    if status not in STATUSES:
        raise ValueError(f"Status must be one of: {', '.join(STATUSES)}.")
    task["status"] = status
    task["completed_at"] = datetime.now().isoformat(timespec="seconds") if status == "Completed" else ""
    return task
