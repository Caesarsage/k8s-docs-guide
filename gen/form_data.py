"""Data for the "Start a release" page: the Task catalog and the latest Release config."""

import json

import yaml

from . import config, dates


def build():
    catalog = config.load_catalog()
    dirs = config.release_dirs()
    latest = yaml.safe_load((dirs[-1] / "release.yaml").read_text()) if dirs else {}
    major, minor = config.version_parts(latest.get("release", "1.37"))
    tasks = []
    estimate = {name: days for name, _, days in dates.KEY_DATES}
    estimate["R"] = 0
    for t in catalog["tasks"]:
        anchor, n, mod = dates.parse(t["due"])
        until = None
        if t.get("repeats"):
            a, d, _ = dates.parse(t["until"])
            until = {"anchor": a, "days": d}
        tasks.append({
            "id": t["id"], "title": t["title"], "anchor": anchor, "days": n, "mod": mod,
            "repeats": t.get("repeats"), "until": until,
            "phase": dates.phase(t["due"]),
            "owner": t["owner"], "reviewer": t.get("reviewer"), "helpers": t.get("helpers") or [],
        })
    tasks.sort(key=lambda t: (estimate[t["anchor"]] + t["days"], 1 if t["mod"] else 0))
    return {
        "repo": latest.get("tracking_repo", "Caesarsage/k8s-docs-guide"),
        "existing": [d.name for d in dirs],
        "suggested": f"{major}.{minor + 1}",
        "latest": {k: latest.get(k) for k in ("release", "cut_utc", "people", "assign", "skip")},
        "key_dates": [{"name": n, "label": l, "days": d} for n, l, d in dates.KEY_DATES],
        "roles": config.ROLE_LABELS,
        "phases": dates.PHASES,
        "tasks": tasks,
    }


def write(path):
    path.write_text(json.dumps(build(), indent=1, default=str) + "\n")
    return path
