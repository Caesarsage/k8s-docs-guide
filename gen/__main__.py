"""Usage:

  python -m gen render [--discover] [--sync-issue] [--write-issue] [vX.Y ...]
  python -m gen issue vX.Y [--discover]        print the Tracking issue body
  python -m gen new X.Y                         scaffold releases/vX.Y/release.yaml
  python -m gen form-data                       write assets/new-release.json for the Start a release page

render writes releases/vX.Y/<plan_file> for every release with a release.yaml (or the ones named).
--discover    look up facts and Detections on GitHub (read-only)
--sync-issue  show what the Tracking issue would become (dry run)
--write-issue actually create/update the Tracking issue (used by the workflow)
"""

import datetime as dt
import sys

from . import config, discover, form_data, issue, new_release, render


def _selected(args):
    names = [a for a in args if a.startswith("v")]
    dirs = config.release_dirs()
    if names:
        dirs = [d for d in dirs if d.name in names]
        if len(dirs) != len(names):
            raise SystemExit(f"unknown release in {names}")
    return dirs


def _active(cfg):
    """Discovery runs until 30 days after release day; older plans stay as last rendered."""
    return dt.date.today() <= cfg["release_date"] + dt.timedelta(days=30)


def _facts(cfg, want):
    if not want or not _active(cfg):
        return None
    return discover.discover(config.base_context(cfg), cfg.get("facts") or {})


def cmd_render(args):
    catalog = config.load_catalog()
    for d in _selected(args):
        cfg = config.load_release(d)
        tasks = config.bind_tasks(catalog, cfg)
        facts = _facts(cfg, "--discover" in args)
        tracking = None
        if facts is None and "--discover" in args:
            # Past R+30: no discovery, but keep mirroring ticks from the Tracking issue.
            tracking = issue.lookup(cfg)
        synced = None
        if facts is not None and ("--sync-issue" in args or "--write-issue" in args):
            # Before rendering, so a just-created issue is linked from the plan straight away.
            action, result = issue.sync(cfg, tasks, facts, cfg.get("tracking_repo", "Caesarsage/k8s-docs-guide"),
                                        dry_run="--write-issue" not in args)
            synced = f"  tracking issue: {action}" + ("" if action.startswith("would") else f" {result}")
            if action == "created":
                facts["tracking_issue"] = {"number": int(result.rsplit("/", 1)[1]), "url": result}
        md, warnings = render.plan_markdown(cfg, catalog, tasks, facts, tracking)
        out = d / cfg.get("plan_file", "plan.md")
        out.write_text(md + "\n")
        print(f"{out.relative_to(config.ROOT)}: {len(tasks)} tasks" + (" (with discovery)" if facts else ""))
        if synced:
            print(synced)
        for w in warnings:
            print(f"  warning: {w}", file=sys.stderr)


def cmd_issue(args):
    catalog = config.load_catalog()
    for d in _selected(args):
        cfg = config.load_release(d)
        tasks = config.bind_tasks(catalog, cfg)
        facts = _facts(cfg, "--discover" in args)
        print(render.issue_body(cfg, tasks, facts))


def main(argv):
    if not argv or argv[0] in ("-h", "--help"):
        print(__doc__)
        return
    cmd, args = argv[0], argv[1:]
    try:
        if cmd == "render":
            cmd_render(args)
        elif cmd == "issue":
            cmd_issue(args)
        elif cmd == "form-data":
            print(form_data.write(config.ROOT / "assets" / "new-release.json").relative_to(config.ROOT))
        elif cmd == "new":
            print(new_release.scaffold(args[0]))
        else:
            raise SystemExit(f"unknown command {cmd!r}\n{__doc__}")
    except config.ConfigError as e:
        raise SystemExit(f"config error: {e}")


main(sys.argv[1:])
