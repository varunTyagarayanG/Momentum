from datetime import datetime, date, timedelta
from typing import Optional, Tuple
import re

DISPLAY_FMT = "%d/%m/%Y %I:%M %p"  # dd/mm/yyyy 12h clock

def now():
    return datetime.now()

def to_display(dt: datetime) -> str:
    return dt.strftime(DISPLAY_FMT)

def parse_iso(dt_str: str) -> datetime:
    return datetime.fromisoformat(dt_str)

def parse_time_range(timerange: str) -> Optional[Tuple[datetime, datetime]]:
    """
    Parse a time range string into two datetime objects (start, end).

    Supports:
      * "hh:mm AM/PM to hh:mm AM/PM" → assumed today
      * "dd/mm/yyyy hh:mm AM/PM to hh:mm AM/PM" → explicit date

    The separator 'to' is case-insensitive and tolerant of spacing.
    Examples:
        "06:00 PM TO 08:00 PM"
        "6:00 am to 7:30 am"
        "02/10/2025 09:00 AM to 11:00 AM"
    """
    try:
        # Split on the standalone word 'to' ignoring case
        parts = [p.strip() for p in re.split(r"\bto\b", timerange, flags=re.IGNORECASE) if p.strip()]
        if len(parts) != 2:
            return None

        start_s, end_s = parts

        # Check if start includes a date (dd/mm/yyyy ...)
        tokens = start_s.split()
        first_token = tokens[0] if tokens else ""
        if "/" in first_token:
            date_part, start_time = start_s.split(" ", 1)
            day = datetime.strptime(date_part, "%d/%m/%Y").date()
            end_time = end_s.strip()
        else:
            start_time, end_time = start_s, end_s
            day = date.today()

        start_dt = datetime.strptime(f"{day.isoformat()} {start_time}", "%Y-%m-%d %I:%M %p")
        end_dt = datetime.strptime(f"{day.isoformat()} {end_time}", "%Y-%m-%d %I:%M %p")

        if end_dt <= start_dt:
            return None
        return start_dt, end_dt
    except Exception:
        return None

def minutes_until(dt: datetime) -> int:
    delta = dt - now()
    return int(delta.total_seconds() // 60)
