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
    for t in catalog["tasks"]:
        n, mod = dates.parse(t["due"])
        tasks.append({
            "id": t["id"], "title": t["title"], "days": n, "mod": mod,
            "phase": dates.phase(t["due"]),
            "owner": t["owner"], "reviewer": t.get("reviewer"), "helpers": t.get("helpers") or [],
        })
    tasks.sort(key=lambda t: (t["days"], 1 if t["mod"] else 0))
    return {
        "repo": latest.get("tracking_repo", "Caesarsage/k8s-docs-guide"),
        "existing": [d.name for d in dirs],
        "suggested": f"{major}.{minor + 1}",
        "latest": {k: latest.get(k) for k in ("release", "cut_utc", "people", "assign", "skip")},
        "roles": config.ROLE_LABELS,
        "phases": dates.PHASES,
        "tasks": tasks,
    }


def write(path):
    path.write_text(json.dumps(build(), indent=1, default=str) + "\n")
    return path
