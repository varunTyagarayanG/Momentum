import json, os
from typing import Dict, Any

DATA_FILE = os.path.expanduser("~/.todo_data.json")
BACKUP_FILE = os.path.expanduser("~/.todo_backup.json")

DEFAULT_DATA = {"tasks": [], "history": [], "score": 0, "streak": {"dates_done": []}}

def load_data() -> Dict[str, Any]:
    if os.path.exists(DATA_FILE):
        with open(DATA_FILE, "r") as f:
            try:
                data = json.load(f)
            except Exception:
                data = DEFAULT_DATA.copy()
    else:
        data = DEFAULT_DATA.copy()

    # Ensure keys exist
    if "score" not in data: data["score"] = 0
    if "streak" not in data: data["streak"] = {"dates_done": []}
    if "tasks" not in data: data["tasks"] = []
    if "history" not in data: data["history"] = []
    return data

def save_data(data: Dict[str, Any]) -> None:
    with open(DATA_FILE, "w") as f:
        json.dump(data, f, indent=2)
    with open(BACKUP_FILE, "w") as f:
        json.dump(data, f, indent=2)

def restore_from_backup() -> bool:
    if os.path.exists(BACKUP_FILE):
        with open(BACKUP_FILE, "r") as f:
            backup = json.load(f)
        save_data(backup)
        return True
    return False    
