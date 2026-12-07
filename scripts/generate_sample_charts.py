"""Create dependency-free SVG previews from the bundled sample CSV."""

import csv
from collections import Counter
from datetime import datetime
from html import escape
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "data" / "tasks.csv"
OUT = ROOT / "outputs"
WIDTH, HEIGHT = 900, 520


def read_tasks():
    with DATA.open(newline="", encoding="utf-8-sig") as stream:
        return list(csv.DictReader(stream))


def header(title, subtitle):
    return (f'<rect width="100%" height="100%" fill="#f5f7fb"/>'
            f'<text x="55" y="62" font-size="28" font-weight="700" fill="#15243b">{escape(title)}</text>'
            f'<text x="55" y="92" font-size="15" fill="#607087">{escape(subtitle)}</text>')


def svg_doc(title, body):
    return (f'<svg xmlns="http://www.w3.org/2000/svg" width="{WIDTH}" height="{HEIGHT}" viewBox="0 0 {WIDTH} {HEIGHT}">'
            f'<title>{escape(title)}</title><rect width="100%" height="100%" rx="24" fill="#ffffff"/>{body}</svg>')


def save(name, title, body):
    OUT.mkdir(parents=True, exist_ok=True)
    (OUT / name).write_text(svg_doc(title, body), encoding="utf-8")


def bars(title, subtitle, counts, color):
    body = header(title, subtitle)
    items = list(counts.items()) or [("No data", 0)]
    max_value = max([value for _, value in items] + [1])
    left, top, chart_width, row_gap = 195, 145, 550, 58
    for index, (label, value) in enumerate(items):
        y = top + index * row_gap
        bar_width = int(chart_width * value / max_value) if value else 2
        body += (f'<text x="{left-18}" y="{y+22}" text-anchor="end" font-size="16" fill="#34445b">{escape(str(label))}</text>'
                 f'<rect x="{left}" y="{y}" width="{bar_width}" height="32" rx="8" fill="{color}"/>'
                 f'<text x="{left+bar_width+12}" y="{y+22}" font-size="16" font-weight="700" fill="#34445b">{value}</text>')
    return body


def main():
    tasks = read_tasks()
    statuses = Counter(row["status"] for row in tasks)
    categories = Counter(row["category"] for row in tasks)
    status_order = ["Completed", "In Progress", "Pending"]
    save("tasks_by_status.svg", "Tasks by Status", bars(
        "Tasks by Status", "Seven sample tasks · each status is counted separately",
        {name: statuses.get(name, 0) for name in status_order}, "#3977b8"))
    save("tasks_by_category.svg", "Tasks by Category", bars(
        "Tasks by Category", "How the sample workload is distributed",
        dict(sorted(categories.items())), "#7b61a8"))

    completions = sorted(row["completed_at"] for row in tasks if row["completed_at"])
    day_counts = Counter(datetime.fromisoformat(value).date().isoformat() for value in completions)
    cumulative, points = 0, []
    for day in sorted(day_counts):
        cumulative += day_counts[day]
        points.append((day, cumulative))
    body = header("Cumulative Completed Tasks", "Sample timestamps show completed work over time")
    if points:
        x0, y0, x1, y1 = 120, 410, 830, 165
        body += f'<path d="M{x0} {y0} H{x1} M{x0} {y0} V{y1}" stroke="#bac5d4" fill="none" stroke-width="2"/>'
        max_y = max(value for _, value in points)
        for index, (day, value) in enumerate(points):
            x = x0 + (x1-x0) * index / max(1, len(points)-1)
            y = y0 - (y0-y1) * value / max_y
            if index:
                prev_x = x0 + (x1-x0) * (index-1) / max(1, len(points)-1)
                prev_y = y0 - (y0-y1) * points[index-1][1] / max_y
                body += f'<path d="M{prev_x:.1f} {prev_y:.1f} L{x:.1f} {y:.1f}" stroke="#21845b" stroke-width="4" fill="none"/>'
            body += (f'<circle cx="{x:.1f}" cy="{y:.1f}" r="7" fill="#21845b"/>'
                     f'<text x="{x:.1f}" y="{y-15:.1f}" text-anchor="middle" font-size="15" fill="#34445b">{value}</text>'
                     f'<text x="{x:.1f}" y="{y0+28}" text-anchor="middle" font-size="13" fill="#607087">{escape(day)}</text>')
        body += '<text x="28" y="285" transform="rotate(-90 28 285)" font-size="14" fill="#607087">Completed tasks</text>'
    save("completion_trend.svg", "Cumulative Completed Tasks", body)
    preview = ['<rect width="100%" height="100%" fill="#edf1f6"/>',
               '<rect x="55" y="35" width="790" height="450" rx="18" fill="#17212f"/>',
               '<text x="88" y="82" font-family="Consolas, monospace" font-size="20" font-weight="700" fill="#d7e6fa">PRODUCTIVITY MANAGEMENT SYSTEM</text>',
               '<text x="88" y="126" font-family="Consolas, monospace" font-size="15" fill="#93a5bb">PRODUCTIVITY REPORT  ·  SAMPLE OUTPUT PREVIEW</text>']
    preview_rows = ["Total tasks          : 7", "Completed            : 3", "In progress          : 1",
                    "Pending              : 3", "Completion rate      : 42.9%", "Overdue unfinished   : 1",
                    "", "Category counts: Academic 3 · Personal 2 · Project 2"]
    for index, line in enumerate(preview_rows):
        if line:
            preview.append(f'<text x="92" y="{178+index*34}" font-family="Consolas, monospace" font-size="16" fill="#edf3fb">{escape(line)}</text>')
    preview.append('<text x="92" y="438" font-family="Consolas, monospace" font-size="14" fill="#8fdbb5">Charts: status · category · completion trend</text>')
    screenshot_dir = ROOT / "screenshots"
    screenshot_dir.mkdir(parents=True, exist_ok=True)
    (screenshot_dir / "sample_report_preview.svg").write_text(
        svg_doc("Sample Report Output Preview", "".join(preview)), encoding="utf-8")
    print("Sample SVG charts created in outputs/.")


if __name__ == "__main__":
    main()
