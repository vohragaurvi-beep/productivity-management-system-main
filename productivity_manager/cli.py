"""Command-line interface for the productivity manager."""

from pathlib import Path

from .models import DEFAULT_CATEGORIES, PRIORITIES, STATUSES, make_task, set_task_status
from .storage import TaskStorage

ROOT = Path(__file__).resolve().parents[1]
DATA_FILE = ROOT / "data" / "tasks.csv"
CHART_DIR = ROOT / "outputs"


def display_tasks(tasks: list[dict[str, str]]) -> None:
    if not tasks:
        print("\nNo tasks found.")
        return
    print("\n" + "ID       | Task                         | Category | Priority | Due date   | Status")
    print("-" * 100)
    for task in tasks:
        print(f"{task['id']:<8} | {task['title'][:28]:<28} | {task['category'][:8]:<8} | "
              f"{task['priority']:<8} | {task['due_date']:<10} | {task['status']}")


def add_task(tasks: list[dict[str, str]], storage: TaskStorage) -> None:
    try:
        title = input("Task title: ")
        description = input("Description: ")
        category = input(f"Category ({', '.join(DEFAULT_CATEGORIES)} or your own): ")
        priority = input(f"Priority ({'/'.join(PRIORITIES)}): ")
        due_date = input("Due date (YYYY-MM-DD): ")
        task = make_task(title, description, category, priority, due_date)
        tasks.append(task)
        try:
            storage.save(tasks)
        except RuntimeError:
            tasks.pop()
            raise
        print(f"Task added with ID {task['id']}.")
    except ValueError as exc:
        print(f"Invalid task: {exc}")
    except RuntimeError as exc:
        print(f"Storage error: {exc}")


def find_task(tasks: list[dict[str, str]], query: str) -> dict[str, str] | None:
    query = query.strip().casefold()
    return next((task for task in tasks if task["id"].casefold() == query), None)


def search_tasks(tasks: list[dict[str, str]]) -> None:
    query = input("Search title, description, category, or ID: ").strip().casefold()
    matches = [task for task in tasks if query in " ".join(task.values()).casefold()]
    display_tasks(matches)


def update_task(tasks: list[dict[str, str]], storage: TaskStorage) -> None:
    task = find_task(tasks, input("Task ID to update: "))
    if not task:
        print("Task ID not found.")
        return
    print("Press Enter to keep the current value.")
    try:
        title = input(f"Title [{task['title']}]: ").strip() or task["title"]
        description = input(f"Description [{task['description']}]: ").strip() or task["description"]
        category = input(f"Category [{task['category']}]: ").strip() or task["category"]
        priority = input(f"Priority [{task['priority']}]: ").strip() or task["priority"]
        due_date = input(f"Due date [{task['due_date']}]: ").strip() or task["due_date"]
        status = input(f"Status ({'/'.join(STATUSES)}) [{task['status']}]: ").strip() or task["status"]
        updated = make_task(title, description, category, priority, due_date, status)
        updated["id"] = task["id"]
        updated["created_at"] = task["created_at"]
        updated["completed_at"] = task["completed_at"]
        set_task_status(updated, status)
        index = tasks.index(task)
        tasks[index] = updated
        try:
            storage.save(tasks)
        except RuntimeError:
            tasks[index] = task
            raise
        print("Task updated.")
    except ValueError as exc:
        print(f"Invalid task: {exc}")
    except RuntimeError as exc:
        print(f"Storage error: {exc}")


def delete_task(tasks: list[dict[str, str]], storage: TaskStorage) -> None:
    task = find_task(tasks, input("Task ID to delete: "))
    if not task:
        print("Task ID not found.")
        return
    confirm = input(f"Delete '{task['title']}'? (y/N): ").strip().casefold()
    if confirm == "y":
        index = tasks.index(task)
        tasks.pop(index)
        try:
            storage.save(tasks)
        except RuntimeError:
            tasks.insert(index, task)
            raise
        print("Task deleted.")
    else:
        print("Delete cancelled.")


def show_report(tasks: list[dict[str, str]]) -> None:
    try:
        from .analytics import productivity_insights, summarize
    except ImportError as exc:
        print("Productivity reports need Pandas and Matplotlib. Install them with:")
        print("  python -m pip install -r requirements.txt")
        return
    summary = summarize(tasks)
    print("\nPRODUCTIVITY REPORT")
    print("=" * 38)
    print(f"Total tasks          : {summary['total']}")
    print(f"Completed            : {summary['status_counts']['Completed']}")
    print(f"In progress          : {summary['status_counts']['In Progress']}")
    print(f"Pending              : {summary['status_counts']['Pending']}")
    print(f"Completion rate      : {summary['completion_rate']:.1f}%")
    print(f"Overdue unfinished   : {summary['overdue']}")
    print("\nTasks by category:")
    if summary["category_counts"]:
        for category, count in summary["category_counts"].items():
            print(f"  {category:<18} {count}")
    else:
        print("  No task data")
    print("\nInsights:")
    for insight in productivity_insights(tasks):
        print(f"  - {insight}")


def run() -> None:
    storage = TaskStorage(DATA_FILE)
    try:
        tasks = storage.load()
    except (RuntimeError, ValueError) as exc:
        print(f"Could not load task records: {exc}")
        print("Fix the CSV file and restart the application.")
        return

    actions = {
        "1": lambda: add_task(tasks, storage),
        "2": lambda: display_tasks(tasks),
        "3": lambda: update_task(tasks, storage),
        "4": lambda: delete_task(tasks, storage),
        "5": lambda: search_tasks(tasks),
        "6": lambda: show_report(tasks),
    }
    while True:
        print("\n" + "=" * 42)
        print("       PRODUCTIVITY MANAGEMENT SYSTEM")
        print("=" * 42)
        print("1. Add task       2. View all tasks")
        print("3. Update task    4. Delete task")
        print("5. Search tasks   6. Productivity report")
        print("7. Generate charts  8. Exit")
        choice = input("Choose an option (1-8): ").strip()
        if choice in actions:
            try:
                actions[choice]()
            except (RuntimeError, OSError) as exc:
                print(f"Could not complete that action: {exc}")
        elif choice == "7":
            try:
                from .analytics import generate_charts
                paths = generate_charts(tasks, CHART_DIR)
                print("Charts saved:")
                for path in paths:
                    print(f"  {path.relative_to(ROOT)}")
            except (OSError, ImportError) as exc:
                print(f"Chart generation failed: {exc}")
                print("Install project dependencies with: python -m pip install -r requirements.txt")
        elif choice == "8":
            print("Your records are saved. Goodbye!")
            break
        else:
            print("Invalid menu choice. Enter a number from 1 to 8.")
