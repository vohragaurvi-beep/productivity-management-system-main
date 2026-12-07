# Phase 1 — Task Management Design and Planning

## Problem

Students often track academic, personal, and project work in separate places. This application keeps those tasks in one local record and provides a small set of summaries to show progress.

## Task fields

| Field | Purpose | Example |
|---|---|---|
| ID | Identifies one task for update/delete | `A1B2C3D4` |
| Title | Short task name (required) | `Revise SQL` |
| Description | Extra context | `Practice joins` |
| Category | Groups related work | `Academic` |
| Priority | Helps choose what to do next | `High`, `Medium`, `Low` |
| Due date | Target date, entered as YYYY-MM-DD | `2026-12-11` |
| Status | Tracks task progress | `Pending`, `In Progress`, `Completed` |
| Created at | Records when task was added | ISO timestamp |
| Completed at | Supports completion trend analysis | ISO timestamp or blank |

## Workflow

1. Load saved tasks from `data/tasks.csv` when the program starts.
2. Show a numbered menu for add, display, update, delete, search, report, charts, and exit.
3. Validate inputs before saving; report actionable messages for invalid dates, priorities, statuses, and menu choices.
4. Save each successful change to CSV immediately.
5. Use Pandas to calculate summaries and Matplotlib to save charts under `outputs/`.

## Priority and status rules

- Valid priorities: High, Medium, Low.
- Valid statuses: Pending, In Progress, Completed.
- Completion rate uses all tasks as its denominator. In Progress is not merged into Pending.
- A task is overdue if its due date is earlier than today and it is not Completed.
- Completing a task records its completion timestamp. Reopening it clears that timestamp.

## Storage and output

CSV is readable in a text editor and spreadsheet program, easy to submit as sample data, and supported by Python's standard library. A report is printed in the terminal. Three PNG charts are generated: status distribution, category counts, and cumulative tasks completed over time.
