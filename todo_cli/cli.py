import argparse, sys
from .commands import (
    add_task, mark_done, remove_task, change_priority, delete_all, delete_specific,
    list_tasks, show_today, show_all, show_history_cmd, stats_cmd, score_cmd, streak_cmd,
    pick_cmd, countdown_cmd, digest_cmd, export_cmd, remind_once, watch_loop, focus_timer
)
from .display import cheat_sheet

def main():
    parser = argparse.ArgumentParser(description="TaskLine – Terminal To-Do App")
    sub = parser.add_subparsers(dest="cmd")

    # Add
    p_add = sub.add_parser("add", aliases=["a"], help="Add a new task")
    p_add.add_argument("task", nargs="+", help="Task description")
    p_add.add_argument("--p", dest="priority", choices=["high","medium","low"], default="medium")
    p_add.add_argument("--remind", action="store_true", help="Enable reminder at start time (with 'remind' or 'watch')")

    p_at = sub.add_parser("at", help="Add a task with time range")
    p_at.add_argument("task", help="Task description")
    p_at.add_argument("timerange", help="Time range like '12:00 PM to 02:00 PM'")
    p_at.add_argument("--p", dest="priority", choices=["high","medium","low"], default="medium")
    p_at.add_argument("--remind", action="store_true", help="Enable reminder at start time (with 'remind' or 'watch')")

    # List / filters
    p_list = sub.add_parser("list", aliases=["l"], help="List tasks")
    p_list.add_argument("--from", dest="from_date", help="ISO date start (YYYY-MM-DD)")
    p_list.add_argument("--to", dest="to_date", help="ISO date end (YYYY-MM-DD)")
    p_list.add_argument("--pending", action="store_true", help="Only pending")

    sub.add_parser("today", aliases=["t"], help="Show today's tasks")
    sub.add_parser("all", help="Show all tasks grouped by date")

    # Remove / done / priority
    p_remove = sub.add_parser("remove", aliases=["r"], help="Remove a task (soft)")
    p_remove.add_argument("number", type=int)

    p_done = sub.add_parser("done", aliases=["d"], help="Mark a task as done")
    p_done.add_argument("number", type=int)
    p_done.add_argument("--git", action="store_true", help="Attempt git commit message")

    p_prio = sub.add_parser("priority", aliases=["p"], help="Change task priority")
    p_prio.add_argument("number", type=int)
    p_prio.add_argument("priority", choices=["high","medium","low"])

    # Delete permanently
    sub.add_parser("delall", help="Delete all tasks and history permanently")
    p_delone = sub.add_parser("delone", help="Delete one task permanently")
    p_delone.add_argument("number", type=int)

    # History / stats / search-like extras
    sub.add_parser("history", aliases=["h"], help="Show last 7 days history")
    sub.add_parser("stats", help="Show stats")
    sub.add_parser("score", help="Show score")
    sub.add_parser("streak", help="Show current streak")
    sub.add_parser("pick", help="Suggest a task to do next")
    sub.add_parser("countdown", help="Show countdown to the next upcoming task")
    sub.add_parser("digest", help="Show today's agenda (time-bound tasks)")

    p_export = sub.add_parser("export", help="Export tasks")
    p_export.add_argument("format", choices=["md","html"])

    # Reminders
    sub.add_parser("remind", help="Check tasks starting now and send toast")
    sub.add_parser("watch", help="Watch for task start and notify (Ctrl+C to stop)")

    # Pomodoro focus
    p_focus = sub.add_parser("focus", help="Run a focus timer (minutes)")
    p_focus.add_argument("minutes", type=int)

    args = parser.parse_args()

    if args.cmd in (None, "help"):
        cheat_sheet()
        return

    if args.cmd in ("add", "a"):
        add_task(" ".join(args.task), None, args.priority, args.remind)
    elif args.cmd == "at":
        add_task(args.task, args.timerange, args.priority, args.remind)
    elif args.cmd in ("list","l"):
        list_tasks(args.from_date, args.to_date, include_done=not args.pending)
    elif args.cmd in ("today","t"):
        show_today()
    elif args.cmd == "all":
        show_all()
    elif args.cmd in ("remove","r"):
        ok, msg = remove_task(args.number)
        print(msg)
    elif args.cmd in ("done","d"):
        ok, msg = mark_done(args.number, args.git)
        print(msg)
    elif args.cmd in ("priority","p"):
        ok, msg = change_priority(args.number, args.priority)
        print(msg)
    elif args.cmd == "delall":
        delete_all()
        print("All tasks and history permanently deleted.")
    elif args.cmd == "delone":
        ok, msg = delete_specific(args.number)
        print(msg)
    elif args.cmd in ("history","h"):
        show_history_cmd()
    elif args.cmd == "stats":
        stats_cmd()
    elif args.cmd == "score":
        score_cmd()
    elif args.cmd == "streak":
        streak_cmd()
    elif args.cmd == "pick":
        pick_cmd()
    elif args.cmd == "countdown":
        countdown_cmd()
    elif args.cmd == "digest":
        digest_cmd()
    elif args.cmd == "export":
        path = export_cmd(args.format)
        print(f"Exported to: {path}" if path else "Invalid format.")
    elif args.cmd == "remind":
        fired = remind_once()
        print(f"Notified {fired} task(s).")
    elif args.cmd == "watch":
        watch_loop()
    elif args.cmd == "focus":
        focus_timer(args.minutes)
    else:
        cheat_sheet()

if __name__ == "__main__":
    main()
