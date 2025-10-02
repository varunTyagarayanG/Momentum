from typing import List, Dict
from datetime import datetime
from .utils import parse_time_range, now
def notify_windows(title: str, msg: str) -> bool:
    try:
        from win10toast import ToastNotifier
        toaster = ToastNotifier()
        toaster.show_toast(title, msg, duration=5, threaded=False)
        return True
    except Exception:
        return False

def tasks_starting_now(tasks: List[Dict]) -> List[Dict]:
    """
    Return tasks whose time-range start matches current minute.
    """
    current = now()
    matched = []
    for t in tasks:
        tr = t.get("timerange")
        if not tr: 
            continue
        rng = parse_time_range(tr)
        if not rng: 
            continue
        start, _ = rng
        if start.replace(second=0, microsecond=0) == current.replace(second=0, microsecond=0):
            matched.append(t)
    return matched

def upcoming_within(tasks: List[Dict], minutes: int) -> List[Dict]:
    """
    Return tasks starting within N minutes from now.
    """
    current = now()
    results = []
    for t in tasks:
        tr = t.get("timerange")
        if not tr: 
            continue
        rng = parse_time_range(tr)
        if not rng: 
            continue
        start, _ = rng
        delta = (start - current).total_seconds() / 60.0
        if 0 <= delta <= minutes:
            results.append(t)
    return results
