"""Due offsets: when a Task is due, relative to release day R.

Forms: "R", "R-2", "R+14", "R-2 AoE", "R-1 cut-24h".
"""

import datetime as dt
import re

_OFFSET = re.compile(r"^R(?:([+-])(\d+))?(?:\s+(AoE|cut-24h))?$")


def short(d):
    return f"{d:%a} {d.day} {d:%b}"


def long(d):
    return f"{d:%A} {d.day} {d:%B}"


def parse(offset):
    m = _OFFSET.match(offset.strip())
    if not m:
        raise ValueError(f"bad due offset {offset!r} (want R, R-2, R+14, 'R-2 AoE', 'R-1 cut-24h')")
    sign, days, mod = m.groups()
    n = int(days or 0) * (-1 if sign == "-" else 1)
    return n, mod


def due(offset, release_date, cut_utc=None):
    """Return {date, label, sort} for an offset. label is what the Plan shows."""
    n, mod = parse(offset)
    d = release_date + dt.timedelta(days=n)
    if mod == "AoE":
        # Anywhere on Earth ends at 12:00 UTC the next day.
        nxt = d + dt.timedelta(days=1)
        label = f"{short(d)} AoE ({short(nxt)}, 12:00 UTC)"
    elif mod == "cut-24h":
        label = f"{short(d)}, {cut_utc} UTC" if cut_utc else f"{short(d)}, 24h before the cut"
    else:
        label = short(d)
    return {"date": d, "label": label, "sort": (n, 1 if mod else 0)}


def phase(offset):
    """Which Plan section an offset belongs to."""
    n, _ = parse(offset)
    if n < -1:
        return "before"
    if n == -1:
        return "day-before"
    if n == 0:
        return "release-day"
    return "after"


PHASES = [
    ("before", "Before the release"),
    ("day-before", "Day before the release (R−1)"),
    ("release-day", "Release day (R)"),
    ("after", "After the release"),
]
