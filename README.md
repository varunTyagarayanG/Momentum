# TaskLine – Terminal To-Do App

TaskLine is a **terminal-native task manager** for Windows, built in Python.  
Create, prioritize, schedule, track, export, and complete tasks directly from your command line.  
Fast, persistent, and designed for focused work.

---

## Installation (Windows)

1) Create a folder and copy the code
```powershell
mkdir C:\taskline
cd C:\taskline
```

2) Install Python dependencies
```powershell
pip install rich win10toast
```

3) Add the folder to your PATH (once)
```powershell
[System.Environment]::SetEnvironmentVariable("Path", $env:Path + ";C:\taskline", "User")
```
Restart PowerShell after this step.

4) Use the included `todo.bat` so you can run `todo` from anywhere.

> Note: The batch file uses a relative-safe path expansion so it works on any machine without editing.

---

## Quick Start

```powershell
todo
```
Shows a concise command reference with examples.

---

## Commands

### Add Tasks
```powershell
todo a "Buy groceries" --p high
todo at "Project VAR" "12:00 PM to 02:00 PM" --p medium --remind
```
- `--p` priority: `high|medium|low`
- `at` accepts a time range in the format `hh:mm AM/PM to hh:mm AM/PM`
- `--remind` triggers Windows toast at the start time (when using `todo remind` or `todo watch`).

### List / Filter
```powershell
todo l
todo l --pending
todo l --from 2025-10-01 --to 2025-10-05
todo t
todo all
```

### Complete / Remove / Priority
```powershell
todo d 2
todo r 3
todo p 1 high
```

### History / Stats / Search
```powershell
todo h
todo stats
todo s "project"
```

### Permanent Delete
```powershell
todo delall
todo delone 3
```

### Score / Streak / Random Picker
```powershell
todo score
todo streak
todo pick
```

### Countdown to Next Task / Daily Digest
```powershell
todo countdown
todo digest
```

### Export
```powershell
todo export md
todo export html
```
Outputs `todo_export.md` or `todo_export.html` in the current directory.

### Git Commit Integration
```powershell
todo d 2 --git
```
Marks task #2 done and attempts a `git commit -m "Completed: <task>"` in the current repo (safe no-op if not in a git repo).

### Pomodoro Focus Timer
```powershell
todo focus 25
```
Runs a 25‑minute terminal timer with a live countdown bar.

### Reminders
```powershell
todo remind       # checks tasks starting now and shows Windows toast
todo watch        # watches every 60s and notifies when a task start time arrives (press Ctrl+C to stop)
```

---

## Data & Persistence

- All data is stored in a JSON file at: `~/.todo_data.json`
- Automatic backup is kept at: `~/.todo_backup.json`
- Score, streak, and history are part of the same JSON.

---

## Notes

- Reminders require Windows; notifications use `win10toast`.
- The watch loop runs in the foreground; stop with Ctrl+C.
- Time format for display is `DD/MM/YYYY hh:mm AM/PM`.
- Time range parsing expects the string format: `hh:mm AM/PM to hh:mm AM/PM`.
    
