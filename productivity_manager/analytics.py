"""Pandas summaries, productivity insights, and Matplotlib charts."""

from collections import Counter
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import pandas as pd

STATUSES = ["Pending", "In Progress", "Completed"]
PRIORITIES = ["High", "Medium", "Low"]


def task_frame(tasks: list[dict[str, str]]) -> pd.DataFrame:
    columns = ["id", "title", "description", "category", "priority", "due_date",
               "status", "created_at", "completed_at"]
    frame = pd.DataFrame(tasks, columns=columns)
    for field in ("due_date", "created_at", "completed_at"):
        frame[field] = pd.to_datetime(frame[field], errors="coerce")
    return frame


def summarize(tasks: list[dict[str, str]]) -> dict:
    frame = task_frame(tasks)
    total = len(frame)
    counts = frame["status"].value_counts().reindex(STATUSES, fill_value=0).to_dict()
    category_counts = frame["category"].value_counts().sort_index().to_dict()
    priority_counts = frame["priority"].value_counts().reindex(PRIORITIES, fill_value=0).to_dict()
    completed = int(counts["Completed"])
    overdue = int(((frame["due_date"].dt.date < pd.Timestamp.today().date()) &
                   (frame["status"] != "Completed")).sum()) if total else 0
    return {"total": total, "status_counts": counts, "completed": completed,
            "completion_rate": (completed / total * 100) if total else 0.0,
            "category_counts": category_counts, "priority_counts": priority_counts,
            "overdue": overdue}


def productivity_insights(tasks: list[dict[str, str]]) -> list[str]:
    if not tasks:
        return ["Add tasks to start building your productivity history."]
    summary = summarize(tasks)
    insights = [f"You have completed {summary['completed']} of {summary['total']} tasks "
                f"({summary['completion_rate']:.0f}% overall)."]
    if summary["category_counts"]:
        category, count = max(summary["category_counts"].items(), key=lambda item: (item[1], item[0]))
        insights.append(f"Your largest task category is {category} ({count} task(s)).")
    if summary["overdue"]:
        insights.append(f"{summary['overdue']} unfinished task(s) are past their due date.")
    else:
        insights.append("No unfinished tasks are past their due date.")
    return insights


def generate_charts(tasks: list[dict[str, str]], output_dir: str | Path) -> list[Path]:
    """Save status, category, and completion-over-time charts as PNG files."""
    output_dir = Path(output_dir)
    output_dir.mkdir(parents=True, exist_ok=True)
    frame = task_frame(tasks)
    paths: list[Path] = []

    fig, ax = plt.subplots(figsize=(7, 4.5))
    statuses = frame["status"].value_counts().reindex(STATUSES, fill_value=0)
    nonzero = statuses[statuses > 0]
    if nonzero.empty:
        ax.text(.5, .5, "No task data yet", ha="center", va="center", transform=ax.transAxes)
    else:
        ax.pie(nonzero.values, labels=nonzero.index, autopct="%1.0f%%", startangle=90)
        ax.axis("equal")
    ax.set_title("Tasks by Status")
    fig.tight_layout()
    path = output_dir / "tasks_by_status.png"
    fig.savefig(path, dpi=150)
    plt.close(fig)
    paths.append(path)

    fig, ax = plt.subplots(figsize=(7, 4.5))
    categories = frame["category"].value_counts().sort_index()
    ax.bar(categories.index if len(categories) else ["No data"], categories.values if len(categories) else [0], color="#3977b8")
    ax.set_title("Tasks by Category")
    ax.set_xlabel("Category")
    ax.set_ylabel("Number of tasks")
    ax.grid(axis="y", alpha=.25)
    fig.tight_layout()
    path = output_dir / "tasks_by_category.png"
    fig.savefig(path, dpi=150)
    plt.close(fig)
    paths.append(path)

    fig, ax = plt.subplots(figsize=(7, 4.5))
    completed_rows = frame.dropna(subset=["completed_at"])
    if completed_rows.empty:
        ax.text(.5, .5, "Complete tasks to see your trend", ha="center", va="center", transform=ax.transAxes)
    else:
        trend = completed_rows.assign(day=completed_rows["completed_at"].dt.date).groupby("day").size().sort_index().cumsum()
        ax.plot(trend.index.astype(str), trend.values, marker="o", color="#21845b")
        ax.tick_params(axis="x", rotation=30)
    ax.set_title("Cumulative Completed Tasks")
    ax.set_xlabel("Completion date")
    ax.set_ylabel("Completed tasks")
    ax.grid(alpha=.25)
    fig.tight_layout()
    path = output_dir / "completion_trend.png"
    fig.savefig(path, dpi=150)
    plt.close(fig)
    paths.append(path)
    return paths
