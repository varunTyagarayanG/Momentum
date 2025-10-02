from dataclasses import dataclass, field
from typing import Optional

@dataclass
class Task:
    task: str
    date: str                # ISO created-at
    timerange: Optional[str] # raw string "hh:mm AM/PM to hh:mm AM/PM"
    priority: str            # high|medium|low
    status: str              # pending|done
