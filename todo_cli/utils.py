from datetime import datetime, date, timedelta
from typing import Optional, Tuple

DISPLAY_FMT = "%d/%m/%Y %I:%M %p"  # dd/mm/yyyy 12h clock

def now():
    return datetime.now()

def to_display(dt: datetime) -> str:
    return dt.strftime(DISPLAY_FMT)

def parse_iso(dt_str: str) -> datetime:
    return datetime.fromisoformat(dt_str)

def parse_time_range(timerange: str) -> Optional[Tuple[datetime, datetime]]:
    """
    Parse "hh:mm AM/PM to hh:mm AM/PM" into datetimes on TODAY's date.
    Returns (start_dt, end_dt) or None if invalid.
    """
    try:
        parts = [p.strip() for p in timerange.split("to")]
        if len(parts) != 2:
            return None
        start_s, end_s = parts
        today = date.today()
        start = datetime.strptime(f"{today.isoformat()} {start_s}", "%Y-%m-%d %I:%M %p")
        end = datetime.strptime(f"{today.isoformat()} {end_s}", "%Y-%m-%d %I:%M %p")
        if end <= start:
            # assume end is later same day; if not, reject
            return None
        return start, end
    except Exception:
        return None

def minutes_until(dt: datetime) -> int:
    delta = dt - now()
    return int(delta.total_seconds() // 60)
