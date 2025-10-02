import subprocess, random, time
from typing import List, Dict, Optional, Tuple
from datetime import datetime, timedelta, date

from .storage import load_data, save_data
from .utils import parse_time_range, parse_iso, to_display, now
from .display import show_tasks, show_history, show_stats_table
from .reminders import notify_windows, tasks_starting_now, upcoming_within

PRIORITY_POINTS = {"high": 3, "medium": 2, "low": 1}

# ---- Core task ops ----
from datetime import datetime
from typing import Optional

def add_task(task: str, timerange: Optional[str], priority: str, remind: bool):
    data = load_data()
    now_time = now()  # assuming you already have a `now()` util
    created_at = str(now_time)

    # Attach today's date to timerange if provided
    if timerange:
        today_date = datetime.now().strftime("%d/%m/%Y")
        timerange = f"{today_date} {timerange}"

    new_task = {
        "task": task,
        "date": created_at,
        "timerange": timerange if timerange else "-",
        "priority": priority,   # keep as-is
        "status": "pending",
        "remind": bool(remind),
    }

    data["tasks"].append(new_task)
    data["history"].append({
        "task": task,
        "action": "ADDED",
        "time": created_at,
        "timerange": timerange if timerange else "-",
        "priority": priority    # keep as-is
    })

    save_data(data)

def mark_done(num: int, git_commit: bool):
    data = load_data()
    idx = num - 1
    if idx < 0 or idx >= len(data["tasks"]):
        return False, "Invalid task number."
    t = data["tasks"][idx]
    t["status"] = "done"
    save_data(data)

    # Score & streak
    points = PRIORITY_POINTS.get(t.get("priority", "medium"), 1)
    data = load_data()
    data["score"] = int(data.get("score", 0)) + points
    today = str(date.today())
    streak = data.get("streak", {"dates_done": []})
    if today not in streak["dates_done"]:
        streak["dates_done"].append(today)
    data["streak"] = streak
    save_data(data)

    # Optional git commit
    if git_commit:
        try:
            subprocess.run(["git", "commit", "-m", f"Completed: {t['task']}"], check=False, capture_output=True)
        except Exception:
            pass
    return True, f"Marked done: {t['task']}"

def remove_task(num: int):
    data = load_data()
    idx = num - 1
    if idx < 0 or idx >= len(data["tasks"]):
        return False, "Invalid task number."
    removed = data["tasks"].pop(idx)
    data["history"].append({"task": removed["task"], "action": "removed", "time": str(now())})
    save_data(data)
    return True, f"Removed: {removed['task']}"

def change_priority(num: int, priority: str):
    data = load_data()
    idx = num - 1
    if idx < 0 or idx >= len(data["tasks"]):
        return False, "Invalid task number."
    data["tasks"][idx]["priority"] = priority
    save_data(data)
    return True, f"Priority changed: {data['tasks'][idx]['task']} → {priority.upper()}"

def delete_all():
    save_data({"tasks": [], "history": [], "score": 0, "streak": {"dates_done": []}})

def delete_specific(num: int):
    data = load_data()
    idx = num - 1
    if idx < 0 or idx >= len(data["tasks"]):
        return False, "Invalid task number."
    removed = data["tasks"].pop(idx)
    save_data(data)
    return True, f"Permanently deleted: {removed['task']}"

# ---- Views ----
def list_tasks(from_date: Optional[str], to_date: Optional[str], include_done: bool):
    data = load_data()
    tasks = data["tasks"]
    if from_date:
        fd = datetime.fromisoformat(from_date)
        tasks = [t for t in tasks if parse_iso(t["date"]) >= fd]
    if to_date:
        td = datetime.fromisoformat(to_date)
        tasks = [t for t in tasks if parse_iso(t["date"]) <= td]
    if not include_done:
        tasks = [t for t in tasks if t.get("status") != "done"]
    show_tasks(tasks, "To-Do List")

def show_today():
    data = load_data()
    today_s = str(date.today())
    tasks = [t for t in data["tasks"] if t["date"].startswith(today_s)]
    show_tasks(tasks, "Today's Tasks")

def show_all():
    data = load_data()
    tasks = data["tasks"]
    if not tasks:
        from rich.console import Console; Console().print("No tasks recorded."); return
    # group by date
    buckets = {}
    for t in tasks:
        d = t["date"][:10]
        buckets.setdefault(d, []).append(t)
    for d, group in sorted(buckets.items()):
        show_tasks(group, f"Tasks for {d}")

def show_history_cmd():
    data = load_data()
    cutoff = now() - timedelta(days=7)
    hist = [h for h in data["history"] if parse_iso(h["time"]) > cutoff]
    # pre-format time
    for h in hist:
        h["display_time"] = to_display(parse_iso(h["time"]))
    show_history(hist)

def stats_cmd():
    data = load_data()
    total = len(data["tasks"])
    done = sum(1 for t in data["tasks"] if t.get("status") == "done")
    pending = total - done
    high = sum(1 for t in data["tasks"] if t.get("priority") == "high")
    medium = sum(1 for t in data["tasks"] if t.get("priority") == "medium")
    low = sum(1 for t in data["tasks"] if t.get("priority") == "low")
    entries = [
        ("Total", total),
        ("Done", done),
        ("Pending", pending),
        ("High Priority", high),
        ("Medium Priority", medium),
        ("Low Priority", low),
        ("Score", data.get("score", 0))
    ]
    show_stats_table(entries)

# ---- Gamification ----
def score_cmd():
    data = load_data()
    from rich.console import Console
    Console().print(f"Score: {data.get('score', 0)}")

def streak_cmd():
    data = load_data()
    dates = sorted(set(data.get("streak", {}).get("dates_done", [])))
    # compute current streak up to today
    today = date.today()
    streak = 0
    day = today
    date_set = set(dates)
    while day.isoformat() in date_set:
        streak += 1
        day = day - timedelta(days=1)
    from rich.console import Console
    Console().print(f"Current streak: {streak} day(s)")

def pick_cmd():
    data = load_data()
    pending = [t for t in data["tasks"] if t.get("status") != "done"]
    if not pending:
        from rich.console import Console; Console().print("No pending tasks."); return
    # weight by priority
    weights = []
    for t in pending:
        pr = t.get("priority", "medium")
        weights.append({"high": 3, "medium": 2, "low": 1}.get(pr, 1))
    choice = random.choices(pending, weights=weights, k=1)[0]
    show_tasks([choice], "Suggested Task")

# ---- Countdown / Digest ----
def countdown_cmd():
    data = load_data()
    upcoming = []
    for t in data["tasks"]:
        if not t.get("timerange"):
            continue
        rng = parse_time_range(t["timerange"])
        if not rng: 
            continue
        start, end = rng
        if start >= now() and t.get("status") != "done":
            upcoming.append((start, t))
    if not upcoming:
        from rich.console import Console; Console().print("No upcoming time-bound tasks."); return
    start, task = sorted(upcoming, key=lambda x: x[0])[0]
    mins = int((start - now()).total_seconds() // 60)
    from rich.console import Console
    Console().print(f"Next: {task['task']}  starts in {mins} minute(s) at {start.strftime('%I:%M %p')}")
    show_tasks([task], "Next Upcoming Task")

def digest_cmd():
    data = load_data()
    today = date.today()
    timeline = []

    for t in data["tasks"]:
        tr = t.get("timerange")
        if not tr or tr == "-":
            continue

        rng = parse_time_range(tr)
        if not rng:
            continue

        start, end = rng

        # Accept tasks if their start date is today
        if start.date() == today:
            timeline.append((start, t))

    timeline.sort(key=lambda x: x[0])

    from rich.console import Console
    Console().print("Today's Agenda")
    show_tasks([t for _, t in timeline], "Time-bound Tasks")

    pending = [t for t in data["tasks"] if t.get("status") != "done"]
    Console().print(f"Pending tasks (all): {len(pending)}")

# ---- Export ----
def export_cmd(fmt: str, out_dir: str = "."):
    data = load_data()
    tasks = data["tasks"]
    if fmt.lower() == "md":
        path = f"{out_dir}/todo_export.md"
        with open(path, "w", encoding="utf-8") as f:
            f.write("# TaskLine Export\n\n")
            for i, t in enumerate(tasks, 1):
                line = f"{i}. [{t.get('status','pending').upper()}] {t['task']}"
                if t.get("timerange"): line += f"  ({t['timerange']})"
                if t.get("priority"): line += f"  <{t['priority']}>"
                line += f"  @ {to_display(parse_iso(t['date']))}"
                f.write(line + "\n")
        return path
    elif fmt.lower() == "html":
        path = f"{out_dir}/todo_export.html"
        with open(path, "w", encoding="utf-8") as f:
            f.write("<html><head><meta charset='utf-8'><title>TaskLine Export</title></head><body>\n")
            f.write("<h1>TaskLine Export</h1>\n<ol>\n")
            for t in tasks:
                line = f"<li>[{t.get('status','pending').upper()}] {t['task']}"
                if t.get("timerange"): line += f" ({t['timerange']})"
                if t.get("priority"): line += f" &lt;{t['priority']}&gt;"
                line += f" @ {to_display(parse_iso(t['date']))}"
                line += "</li>\n"
                f.write(line)
            f.write("</ol>\n</body></html>")
        return path
    else:
        return ""

# ---- Reminders ----
def remind_once():
    data = load_data()
    matches = tasks_starting_now(data["tasks"])
    fired = 0
    for t in matches:
        if not t.get("remind"): 
            continue
        ok = notify_windows("Task starting", f"{t['task']} — {t.get('timerange','')}")
        if ok: 
            fired += 1
    return fired

def watch_loop(interval_sec: int = 60):
    try:
        from rich.console import Console
        c = Console()
        c.print("Watching for task start times... (Ctrl+C to stop)")
        while True:
            fired = remind_once()
            if fired:
                c.print(f"Notified {fired} task(s).")
            time.sleep(interval_sec)
    except KeyboardInterrupt:
        pass

# ---- Pomodoro ----
def focus_timer(minutes: int):
    from rich.progress import Progress, BarColumn, TimeRemainingColumn
    total = minutes * 60
    with Progress("[progress.description]{task.description}", BarColumn(), "[progress.percentage]{task.percentage:>3.0f}%", TimeRemainingColumn()) as progress:
        task = progress.add_task("Focusing", total=total)
        start = time.time()
        while True:
            elapsed = time.time() - start
            progress.update(task, completed=min(elapsed, total))
            if elapsed >= total:
                break
            time.sleep(0.2)
    # Optional toast at end (best-effort)
    notify_windows("Focus complete", f"Good job. {minutes} minutes completed.")
