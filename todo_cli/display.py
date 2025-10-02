from rich.console import Console
from rich.table import Table
from rich.text import Text
from datetime import datetime, date
from .utils import parse_iso, to_display

console = Console()

def pretty_priority(priority: str) -> str:
    colors = {"high": "[red]HIGH[/red]", "medium": "[yellow]MED[/yellow]", "low": "[green]LOW[/green]"}
    return colors.get(priority, "-")

def show_tasks(tasks, title="To-Do List"):
    if not tasks:
        console.print("No tasks found.")
        return

    table = Table(title=title)
    table.add_column("No.", justify="right", style="cyan")
    table.add_column("Task", style="magenta")
    table.add_column("Status", style="cyan")
    table.add_column("Priority", style="red")
    table.add_column("Time Range", style="blue")
    table.add_column("Created At", style="green")

    for i, t in enumerate(tasks, 1):
        created_at = to_display(parse_iso(t["date"]))
        timerange = t.get("timerange") or "-"
        priority = pretty_priority(t.get("priority", "medium"))
        if t.get("status") == "done":
            text_task = Text(t["task"], style="dim")
            text_task.stylize("strike")
            status = "Done"
        else:
            text_task = Text(t["task"])
            status = "Pending"
        table.add_row(str(i), text_task, status, priority, timerange, created_at)

    console.print(table)

def show_history(history):
    if not history:
        console.print("No history in the last 7 days.")
        return
    table = Table(title="History (last 7 days)")
    table.add_column("Time", style="green")
    table.add_column("Action", style="cyan")
    table.add_column("Task", style="magenta")
    table.add_column("Time Range", style="blue")
    table.add_column("Priority", style="red")
    for h in history:
        task_text = Text(h["task"])
        if h.get("action") == "removed":
            task_text.stylize("strike")
        table.add_row(h["display_time"], h["action"].upper(), task_text, h.get("timerange") or "-", h.get("priority", "-"))
    console.print(table)

def show_stats_table(stats):
    table = Table(title="Stats")
    table.add_column("Metric", style="cyan")
    table.add_column("Value", style="magenta")
    for k, v in stats:
        table.add_row(k, str(v))
    console.print(table)

def cheat_sheet():
    today = date.today().strftime("%d/%m/%Y")
    lines = [
        f"\nTerminal To-Do | Today: {today}\n",
        "Commands with examples:",
        '  add (a)       → todo a "Buy groceries" --p high',
        '  at            → todo at "Project VAR" "12:00 PM to 02:00 PM" --p medium --remind',
        '  list (l)      → todo l --pending',
        '  today (t)     → todo t',
        '  all           → todo all',
        '  remove (r)    → todo r 2',
        '  done (d)      → todo d 1',
        '  priority (p)  → todo p 1 high',
        '  delete-all    → todo delall',
        '  delete-one    → todo delone 3',
        '  history (h)   → todo h',
        '  stats         → todo stats',
        '  search (s)    → todo s "project"',
        '  score         → todo score',
        '  streak        → todo streak',
        '  pick          → todo pick',
        '  countdown     → todo countdown',
        '  digest        → todo digest',
        '  export        → todo export md  |  todo export html',
        '  remind        → todo remind',
        '  watch         → todo watch',
        '  focus         → todo focus 25',
        "",
        "Tip: run `todo` anytime to see this reference.\n"
    ]
    Console().print("\n".join(lines))
