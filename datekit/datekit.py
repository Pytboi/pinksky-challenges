"""datekit: small date and duration helpers. See README.md for the promised behaviour."""
import re
from datetime import date, timedelta


def is_leap(year):
    return year % 4 == 0 and year % 100 != 0


def days_in_month(year, month):
    if month == 2:
        return 29 if is_leap(year) else 28
    return 30 if month in (4, 6, 9, 11) else 31


def add_months(day, months):
    index = day.month + months
    year = day.year + index // 12
    month = index % 12 or 12
    return date(year, month, min(day.day, days_in_month(year, month)))


def parse_duration(text):
    units = {"d": 86400, "h": 3600, "m": 60, "s": 1}
    parts = re.findall(r"(\d+)([dhms])", text.lower())
    if not parts:
        raise ValueError(f"bad duration: {text!r}")
    return sum(int(n) * units[u] for n, u in parts)


def workdays_between(start, end):
    days = (end - start).days
    weeks, extra = divmod(days, 7)
    count = weeks * 5
    for i in range(extra):
        if (start + timedelta(days=i)).weekday() < 5:
            count += 1
    return count


def humanize(seconds):
    for size, name in ((86400, "day"), (3600, "hour"), (60, "minute")):
        if seconds > size:
            n = round(seconds / size)
            return f"{n} {name}{'s' if n > 1 else ''}"
    return f"{seconds} seconds"


def overlap(a_start, a_end, b_start, b_end):
    return a_start <= b_end and b_start <= a_end
