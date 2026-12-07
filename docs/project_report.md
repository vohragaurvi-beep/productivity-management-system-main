# Productivity Management System — Project Report

## 1. Introduction

The Productivity Management System is a local Python application for keeping academic, personal, and project tasks in one place. It combines ordinary task operations with summary statistics and visual trends.

## 2. Objectives

- Store task details and deadlines persistently.
- Let a user add, display, search, update, and delete task records.
- Summarize completion, category, priority, and overdue counts.
- Visualize task status and completion patterns.
- Handle invalid user input and file problems with clear messages.

## 3. Tools and concepts

The project uses Python functions and modules, dictionaries and lists, loops and conditions, CSV file handling, exception handling, Pandas for tabular summaries, and Matplotlib for PNG charts.

## 4. Design and implementation

Task records contain an ID, title, description, category, priority, due date, status, creation time, and optional completion time. The menu calls separate functions for each action. `models.py` validates fields, `storage.py` reads and writes CSV, `analytics.py` computes Pandas summaries and charts, and `cli.py` coordinates the user flow.

## 5. Analysis and interpretation

The completion rate is completed tasks divided by all tasks. Pending and In Progress remain separate categories. The category chart highlights where tasks are concentrated. The cumulative completion line uses completion timestamps to show how output changes over time. The report also flags unfinished tasks whose due dates have passed.

## 6. Testing and exception handling

The included `unittest` suite checks valid and invalid values, task status changes, CSV round trips, and summary calculations. The application also handles invalid menu selections, missing task IDs, malformed CSV headers/records, file access errors, and missing chart dependencies.

Run checks with `python -m unittest discover -s tests -v`.

## 7. Sample result

The included sample CSV contains seven tasks across Academic, Project, and Personal categories. It includes Completed, Pending, and In Progress records. On 2026-12-06, its completion percentage is 3/7 (42.9%), and one unfinished task due before that date is overdue. Regenerate `outputs/` using menu option 7 to create charts from the current records.

## 8. Limitations and future work

This version stores data locally in one CSV file and is intended for one user at a time. Possible extensions include a graphical interface, recurring tasks, notifications, exportable PDF reports, and multiple user profiles.

## 9. Conclusion

The project demonstrates how core Python programming can be combined with file storage and data visualization to turn a simple task list into a small productivity tracking system.
