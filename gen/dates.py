"""Due offsets: when a Task is due, counted from a Key date.

Forms: "R", "R-2", "R+14", "R-2 AoE", "R-1 cut-24h", "docs-freeze-7", "placeholder AoE", "start+7".
"""

import datetime as dt
import re

# Key dates a Due offset can count from: (name, label, days from R when the Release config
# doesn't give the date). The defaults are the v1.38 timeline.
KEY_DATES = [
    ("start", "Start of the cycle", -107),
    ("enhancements-freeze", "Enhancements Freeze", -78),
    ("placeholder", "Docs deadline: placeholder PRs open", -48),
    ("code-freeze", "Code Freeze", -30),
    ("ready-for-review", "Docs deadline: PRs ready for review", -22),
    ("docs-freeze", "Docs Freeze", -13),
]
_DEFAULT = {name: days for name, _, days in KEY_DATES}
KEY_LABELS = {name: label for name, label, _ in KEY_DATES}

_OFFSET = re.compile(r"^(R|" + "|".join(_DEFAULT) + r")(?:([+-])(\d+))?(?:\s+(AoE|cut-24h))?$")


def short(d):
    return f"{d:%a} {d.day} {d:%b}"


def long(d):
    return f"{d:%A} {d.day} {d:%B}"


def parse(offset):
    """Return (anchor, days, modifier)."""
    m = _OFFSET.match(str(offset).strip())
    if not m:
        raise ValueError(f"bad due offset {offset!r} (want R, R-2, R+14, 'R-2 AoE', 'R-1 cut-24h', "
                         f"or a key date such as docs-freeze-7; key dates: {', '.join(_DEFAULT)})")
    anchor, sign, days, mod = m.groups()
    n = int(days or 0) * (-1 if sign == "-" else 1)
    return anchor, n, mod


def key_date(name, release_date, key_dates=None):
    """Return (date, estimated) for a Key date; estimated when the Release config doesn't set it."""
    if name == "R":
        return release_date, False
    given = (key_dates or {}).get(name)
    if given:
        return given, False
    return release_date + dt.timedelta(days=_DEFAULT[name]), True


def due(offset, release_date, cut_utc=None, key_dates=None):
    """Return {date, label, sort, estimated} for an offset. label is what the Plan shows."""
    anchor, n, mod = parse(offset)
    base, estimated = key_date(anchor, release_date, key_dates)
    d = base + dt.timedelta(days=n)
    if mod == "AoE":
        # Anywhere on Earth ends at 12:00 UTC the next day.
        nxt = d + dt.timedelta(days=1)
        label = f"{short(d)} AoE ({short(nxt)}, 12:00 UTC)"
    elif mod == "cut-24h":
        label = f"{short(d)}, {cut_utc} UTC" if cut_utc else f"{short(d)}, 24h before the cut"
    else:
        label = short(d)
    if estimated:
        label = "~" + label
    return {"date": d, "label": label, "sort": (d, 1 if mod else 0), "estimated": estimated}


def due_for(task, release_date, cut_utc=None, key_dates=None):
    """A Task's due date. A repeating Task shows its first and last dates."""
    first = due(task["due"], release_date, cut_utc, key_dates)
    if not task.get("repeats"):
        return first
    last = due(task["until"], release_date, cut_utc, key_dates)
    estimated = first["estimated"] or last["estimated"]
    label = f"{task['repeats']}, {short(first['date'])} to {short(last['date'])}"
    return {"date": first["date"], "label": ("~" if estimated else "") + label,
            "sort": first["sort"], "estimated": estimated}


def phase(offset):
    """Which Plan section an offset belongs to."""
    anchor, n, _ = parse(offset)
    if anchor == "start":
        return "early"
    if anchor == "docs-freeze":
        return "late"
    if anchor != "R":
        return "middle"
    if n < -1:
        return "before"
    if n == -1:
        return "day-before"
    if n == 0:
        return "release-day"
    return "after"


PHASES = [
    ("early", "Start of the cycle"),
    ("middle", "Middle of the cycle"),
    ("late", "Around Docs Freeze"),
    ("before", "Release week"),
    ("day-before", "Day before the release (R−1)"),
    ("release-day", "Release day (R)"),
    ("after", "After the release"),
]
