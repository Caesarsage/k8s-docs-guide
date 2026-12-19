"""Scaffold releases/vX.Y/release.yaml from the latest existing one."""

import pathlib

import yaml

from . import config

HEADER = """\
# Release config for v{release}. Everything on the Plan page and in the Tracking issue is generated
# from this file, the Task catalog (tasks.yaml) and facts discovered on GitHub.
#
# Fill in release_date now and cut_utc once the Branch Manager confirms it. Update people and
# assign for this cycle's team. Edit by PR; ticks happen in the Tracking issue, not here.
"""


def scaffold(release):
    dirs = config.release_dirs()
    if not dirs:
        raise SystemExit("no existing releases/v*/release.yaml to copy from")
    src = yaml.safe_load((dirs[-1] / "release.yaml").read_text())
    target = config.RELEASES / f"v{release}"
    path = target / "release.yaml"
    if path.exists():
        raise SystemExit(f"{path} already exists")
    cfg = {
        "release": str(release),
        "release_date": None,
        "cut_utc": None,
        "dates": {},
        "tracking_repo": src.get("tracking_repo", "Caesarsage/k8s-docs-guide"),
        "people": src.get("people", {}),
        "assign": src.get("assign", {}),
        "skip": [],
        "facts": {},
    }
    target.mkdir(parents=True, exist_ok=True)
    text = HEADER.format(release=release) + "\n" + yaml.safe_dump(cfg, sort_keys=False, allow_unicode=True)
    text = text.replace("release_date: null", "release_date: null   # REQUIRED, e.g. 2027-04-21")
    text = text.replace("dates: {}", "dates: {}   # key dates from the release timeline: "
                        + ", ".join(config.dates.KEY_LABELS))
    path.write_text(text)
    return pathlib.Path(path)
