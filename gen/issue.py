"""Create or update a release's Tracking issue, keeping the Lead's ticks."""

from . import render
from .github import GitHub


def find(gh, repo, title):
    for state in ("open", "closed"):
        for i in gh.get(f"/repos/{repo}/issues", state=state, per_page=100) or []:
            if i["title"] == title and "pull_request" not in i:
                return i
    return None


def lookup(cfg):
    """The Tracking issue as {number, url}, or None."""
    i = find(GitHub(), cfg.get("tracking_repo", "Caesarsage/k8s-docs-guide"), render.issue_title(cfg))
    return {"number": i["number"], "url": i["html_url"]} if i else None


def sync(cfg, tasks, facts, repo, dry_run=True):
    """Return (action, url_or_body). Never runs unless dry_run is False."""
    gh = GitHub()
    title = render.issue_title(cfg)
    existing = find(gh, repo, title)
    body = render.issue_body(cfg, tasks, facts, existing["body"] if existing else "")
    if dry_run:
        return ("would update" if existing else "would create"), body
    if existing:
        if existing["body"] == body:
            return "unchanged", existing["html_url"]
        gh.request("PATCH", f"/repos/{repo}/issues/{existing['number']}", {"body": body})
        return "updated", existing["html_url"]
    made = gh.request("POST", f"/repos/{repo}/issues", {"title": title, "body": body})
    return "created", made["html_url"]
