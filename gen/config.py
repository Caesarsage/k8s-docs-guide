"""Load the Task catalog and a Release config, and bind tasks to people and dates."""

import datetime as dt
import pathlib

import yaml

from . import dates

ROOT = pathlib.Path(__file__).resolve().parent.parent
CATALOG = ROOT / "tasks.yaml"
RELEASES = ROOT / "releases"

# Roles a task can name instead of a roster key.
ROLE_LABELS = {
    "lead": "Release Docs Lead",
    "shadow": "a shadow",
    "chair": "a SIG Docs chair",
    "branch-manager": "the Branch Manager",
    "release-manager": "a Release Manager",
    "release-lead": "the Release Lead",
    "comms": "Comms",
}
TEAM_ROLES = ("lead", "shadow")
# Key dates the release timeline gives as "Anywhere on Earth" deadlines.
AOE_KEY_DATES = ("enhancements-freeze", "placeholder", "code-freeze", "docs-freeze")


class ConfigError(Exception):
    pass


def load_catalog():
    data = yaml.safe_load(CATALOG.read_text())
    tasks = data["tasks"]
    seen = set()
    for t in tasks:
        for key in ("id", "title", "due", "owner"):
            if key not in t:
                raise ConfigError(f"tasks.yaml: task {t.get('id', '?')} has no {key!r}")
        if t["id"] in seen:
            raise ConfigError(f"tasks.yaml: duplicate task id {t['id']!r}")
        seen.add(t["id"])
        try:
            dates.parse(t["due"])
            if t.get("repeats") or t.get("until"):
                if not (t.get("repeats") and t.get("until")):
                    raise ValueError("a repeating task needs both 'repeats' and 'until'")
                dates.parse(t["until"])
        except ValueError as e:
            raise ConfigError(f"tasks.yaml: task {t['id']}: {e}") from None
    return data


def release_dirs():
    return sorted(p.parent for p in RELEASES.glob("v*/release.yaml"))


def load_release(release_dir):
    path = pathlib.Path(release_dir) / "release.yaml"
    cfg = yaml.safe_load(path.read_text()) or {}
    for key in ("release", "release_date", "people"):
        if not cfg.get(key):
            raise ConfigError(f"{path}: {key!r} is required")
    if not isinstance(cfg["release_date"], dt.date):
        raise ConfigError(f"{path}: release_date must be a date like 2027-04-21")
    cfg["dates"] = cfg.get("dates") or {}
    for name, value in cfg["dates"].items():
        if name not in dates.KEY_LABELS:
            raise ConfigError(f"{path}: dates.{name} is not a key date (use {', '.join(dates.KEY_LABELS)})")
        if not isinstance(value, dt.date):
            raise ConfigError(f"{path}: dates.{name} must be a date like 2027-04-08")
    leads = [k for k, p in cfg["people"].items() if p.get("role", k) == "lead"]
    if len(leads) != 1:
        raise ConfigError(f"{path}: people needs exactly one person with role lead (found {leads})")
    for key, p in cfg["people"].items():
        if not p.get("gh") or not p.get("slack"):
            raise ConfigError(f"{path}: people.{key} needs both gh and slack")
        p.setdefault("role", key)
        p["key"] = key
    cfg["_dir"] = pathlib.Path(release_dir)
    cfg["_path"] = path
    return cfg


def version_parts(release):
    major, minor = (int(x) for x in str(release).split("."))
    return major, minor


def key_date_labels(cfg):
    """Each Key date as the Plan shows it, by name."""
    out = {}
    for name in dates.KEY_LABELS:
        offset = f"{name} AoE" if name in AOE_KEY_DATES else name
        out[name] = dates.due(offset, cfg["release_date"], key_dates=cfg.get("dates"))["label"]
    return out


def base_context(cfg):
    """Values every template can use."""
    major, minor = version_parts(cfg["release"])
    r = cfg["release_date"]
    v = lambda m: f"{major}.{m}"
    archived = [v(minor - i) for i in range(1, 5)]  # N-1 .. N-4 keep archive sites
    people = cfg["people"]
    lead = next(p for p in people.values() if p["role"] == "lead")
    cut = cfg.get("cut_utc")
    freeze_day = r - dt.timedelta(days=1)
    ctx = {
        "release": str(cfg["release"]),
        "release_dash": str(cfg["release"]).replace(".", "-"),
        "minor": minor,
        "prev": v(minor - 1),
        "prev_dash": v(minor - 1).replace(".", "-"),
        "next": v(minor + 1),
        "archived": ", ".join(archived),
        "oldest_archived": archived[-1],
        "dropped": v(minor - 5),
        "r_iso": r.isoformat(),
        "r_short": dates.short(r),
        "r_long": dates.long(r),
        "freeze_short": dates.short(freeze_day),
        "freeze_long": dates.long(freeze_day) + (f", {cut} UTC" if cut else ""),
        "cut_utc": cut,
        "notes_review_by": dates.short(r - dt.timedelta(days=3)),
        "notes_merge_by": dates.due("R-2 AoE", r)["label"],
        # {{key.docs_freeze}} and friends.
        "key": {name.replace("-", "_"): label for name, label in key_date_labels(cfg).items()},
        "team_gh": ", ".join("@" + p["gh"] for p in people.values() if p["role"] in TEAM_ROLES),
        "blog_url": f"https://kubernetes.io/blog/{r:%Y/%m/%d}/kubernetes-v{v(minor).replace('.', '-')}-release/",
        "people": people,
        "lead": lead,
        "tracking_repo": cfg.get("tracking_repo", "Caesarsage/k8s-docs-guide"),
        "site": cfg.get("site", "https://caesarsage.github.io/k8s-docs-guide"),
    }
    return ctx


def person_label(ref, people, public=True):
    """A roster key or role -> '@gh' (public) or '@slack'; unknown roles -> a readable label."""
    if ref in people:
        p = people[ref]
        return "@" + (p["gh"] if public else p["slack"])
    match = [p for p in people.values() if p["role"] == ref]
    if len(match) == 1:
        p = match[0]
        return "@" + (p["gh"] if public else p["slack"])
    return ROLE_LABELS.get(ref, ref)


def bind_tasks(catalog, cfg):
    """Apply skip/add/assign from the Release config and compute due dates."""
    tasks = [dict(t) for t in catalog["tasks"] if t["id"] not in set(cfg.get("skip") or [])]
    for extra in cfg.get("add") or []:
        tasks.append(dict(extra))
    ids = {t["id"] for t in tasks}
    for tid, a in (cfg.get("assign") or {}).items():
        if tid not in ids:
            raise ConfigError(f"{cfg['_path']}: assign.{tid} names no task")
        t = next(t for t in tasks if t["id"] == tid)
        if isinstance(a, str):
            t["owner"] = a
        else:
            t.update({k: v for k, v in a.items() if k in ("owner", "reviewer", "helpers")})
    for t in tasks:
        for ref in [t["owner"], t.get("reviewer")] + list(t.get("helpers") or []):
            if ref and ref not in cfg["people"] and ref not in ROLE_LABELS:
                raise ConfigError(f"task {t['id']}: {ref!r} is neither a roster key nor a role")
        t["_due"] = dates.due_for(t, cfg["release_date"], cfg.get("cut_utc"), cfg.get("dates"))
        t["_phase"] = dates.phase(t["due"])
    tasks.sort(key=lambda t: t["_due"]["sort"])
    return tasks


def team(cfg):
    """Lead and shadows, in roster order."""
    return [p for p in cfg["people"].values() if p["role"] in TEAM_ROLES]
