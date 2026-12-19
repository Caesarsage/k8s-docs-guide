"""Discovered facts and Detections.

Facts are looked up from GitHub (read-only) and merged under the Release config's `facts:`
overrides. Detections turn facts into a hint per Task; they never tick anything.
"""

import re

from .github import GitHub, http_ok

WEBSITE = "kubernetes/website"


def _pr(gh, repo, number):
    pr = gh.get(f"/repos/{repo}/pulls/{number}")
    if not pr:
        return None
    return {
        "number": pr["number"],
        "url": pr["html_url"],
        "title": pr["title"],
        "state": "merged" if pr.get("merged_at") else pr["state"],
        "base": pr["base"]["ref"],
        "merge_sha": pr.get("merge_commit_sha") if pr.get("merged_at") else None,
        "labels": [l["name"] for l in pr["labels"]],
    }


def _first_pr(gh, q, repo=WEBSITE):
    items = [i for i in gh.search_issues(q) if "pull_request" in i]
    return _pr(gh, repo, items[0]["number"]) if items else None


def _ref_sha(gh, repo, ref):
    r = gh.get(f"/repos/{repo}/git/ref/{ref}")
    return r["object"]["sha"] if r else None


def _milestone(gh, title):
    for state in ("open", "closed"):
        for m in gh.get(f"/repos/{WEBSITE}/milestones", state=state, per_page=100) or []:
            if m["title"] == title:
                return {"number": m["number"], "state": m["state"], "open": m["open_issues"],
                        "url": m["html_url"]}
    return None


def discover(ctx, overrides=None):
    gh = GitHub()
    rel, prev, nxt, minor = ctx["release"], ctx["prev"], ctx["next"], ctx["minor"]
    overrides = overrides or {}
    f = {}

    items = gh.search_issues(f'repo:{WEBSITE} is:issue in:title "Freeze k/website" "v{rel}"')
    if items:
        i = items[0]
        f["freeze_issue"] = {"number": i["number"], "url": i["html_url"], "state": i["state"],
                             "blocking": i["state"] == "open"
                             and any(l["name"] == "tide/merge-blocker" for l in i["labels"])}

    f["integration_pr"] = _first_pr(gh, f"repo:{WEBSITE} is:pr head:dev-{rel} base:main")

    sunset = {}
    for i in gh.search_issues(f'repo:{WEBSITE} is:pr in:title "hugo.toml for release v{rel}"'):
        pr = _pr(gh, WEBSITE, i["number"])
        m = re.match(r"Updates? (v\d+\.\d+) hugo\.toml", pr["title"]) if pr else None
        if m and pr["state"] != "closed":
            sunset.setdefault(m.group(1), pr)
    if sunset:
        f["sunset_prs"] = {"by_version": sunset,
                           "list": ", ".join(f"[#{p['number']}]({p['url']}) ({v})"
                                             for v, p in sorted(sunset.items(), reverse=True))}

    f["schedule_pr"] = _first_pr(gh, f'repo:{WEBSITE} is:pr in:title "Add v{rel} to release schedule"')

    notes = overrides.get("final_notes_pr")
    if isinstance(notes, int):
        f["final_notes_pr"] = _pr(gh, "kubernetes/sig-release", notes)

    f["release_tag"] = bool(_ref_sha(gh, "kubernetes/kubernetes", f"tags/v{rel}.0"))
    f["modules_published"] = bool(_ref_sha(gh, "kubernetes/api", f"tags/v0.{minor}.0"))

    prev_sha = _ref_sha(gh, WEBSITE, f"heads/release-{prev}")
    f["release_prev"] = {"exists": bool(prev_sha), "sha": prev_sha}
    final_tag = gh.get(f"/repos/{WEBSITE}/git/ref/tags/snapshot-final-v{prev}")
    if final_tag:
        obj = final_tag["object"]
        if obj["type"] == "tag":
            obj = gh.get(f"/repos/{WEBSITE}/git/tags/{obj['sha']}")["object"]
        f["prev_release_hash"] = obj["sha"]
    elif prev_sha:
        f["prev_release_hash"] = prev_sha
    f["snapshot_initial"] = bool(_ref_sha(gh, WEBSITE, f"tags/snapshot-initial-v{rel}"))
    f["snapshot_final"] = bool(final_tag)
    f["snapshot_release"] = bool(gh.get(f"/repos/{WEBSITE}/releases/tags/snapshot-initial-v{rel}"))

    dev = gh.get(f"/repos/{WEBSITE}/compare/main...dev-{rel}")
    if dev:
        f["dev_behind_main"] = dev["behind_by"]

    f["milestone"] = _milestone(gh, rel)
    f["next_milestone"] = _milestone(gh, nxt)
    f["dev_next"] = bool(_ref_sha(gh, WEBSITE, f"heads/dev-{nxt}"))
    f["applier_pr"] = _first_pr(gh, f'repo:kubernetes/test-infra is:pr in:title "dev-{nxt}"',
                                repo="kubernetes/test-infra")
    f["archive_live"] = http_ok(f"https://v{ctx['prev_dash']}.docs.kubernetes.io/")

    t = gh.search_issues(f'repo:{ctx["tracking_repo"]} is:issue in:title "v{rel} Release Docs tracking"')
    if t:
        f["tracking_issue"] = {"number": t[0]["number"], "url": t[0]["html_url"]}

    return merge(f, overrides)


def merge(found, overrides):
    """Release config `facts:` win over discovery; an int PR override keeps discovered details."""
    out = dict(found)
    for k, v in (overrides or {}).items():
        if isinstance(v, int) and isinstance(out.get(k), dict):
            continue
        out[k] = v
    return out


# --- Detections --------------------------------------------------------------------------------

def _merged(pr):
    return bool(pr) and pr["state"] == "merged"


def _link(pr):
    return f"[#{pr['number']}]({pr['url']})"


def detect(name, f, ctx):
    """Return (status, evidence). status: done | partial | pending."""
    fn = DETECTORS.get(name)
    return fn(f, ctx) if fn else ("pending", "")


def _freeze(f, ctx):
    i = f.get("freeze_issue")
    if not i:
        return "pending", "no freeze issue yet"
    if i["blocking"]:
        return "done", f"[#{i['number']}]({i['url']}) open with `tide/merge-blocker`"
    return "done", f"[#{i['number']}]({i['url']}) (now closed)"


def _unfreeze(f, ctx):
    i = f.get("freeze_issue")
    if i and i["state"] == "closed":
        return "done", f"[#{i['number']}]({i['url']}) closed"
    return "pending", ""


def _pr_state(key, want="merged"):
    def fn(f, ctx):
        pr = f.get(key)
        if not pr:
            return "pending", "no PR found yet"
        if want == "merged":
            ok = _merged(pr)
        else:
            ok = pr["state"] in ("open", "merged")
        extra = f", `{pr['merge_sha'][:8]}`" if pr.get("merge_sha") else ""
        return ("done" if ok else "partial"), f"{_link(pr)} {pr['state']}{extra}"
    return fn


def _sunset(want):
    def fn(f, ctx):
        s = (f.get("sunset_prs") or {}).get("by_version", {})
        if not s:
            return "pending", "no sunset PRs found yet"
        n = sum(1 for p in s.values() if (p["state"] == "merged" if want == "merged" else True))
        status = "done" if n == 4 else "partial"
        verb = "merged" if want == "merged" else "opened"
        return status, f"{n}/4 {verb}: {f['sunset_prs']['list']}"
    return fn


def _retarget(f, ctx):
    p = ((f.get("sunset_prs") or {}).get("by_version") or {}).get(f"v{ctx['prev']}")
    if not p:
        return "pending", ""
    ok = p["base"] == f"release-{ctx['prev']}"
    return ("done" if ok else "pending"), f"{_link(p)} base `{p['base']}`"


def _reviews(f, ctx):
    prs = [f.get("integration_pr"), f.get("schedule_pr")]
    prs += list(((f.get("sunset_prs") or {}).get("by_version") or {}).values())
    prs = [p for p in prs if p]
    if not prs:
        return "pending", ""
    ready = [p for p in prs if p["state"] == "merged" or {"lgtm", "approved"} <= set(p["labels"])]
    missing = [_link(p) for p in prs if p not in ready]
    status = "done" if not missing else "partial"
    return status, f"{len(ready)}/{len(prs)} ready" + (f"; waiting: {', '.join(missing)}" if missing else "")


def _release_branch(f, ctx):
    rp = f.get("release_prev") or {}
    if not rp.get("exists"):
        return "pending", ""
    live = " · archive site live" if f.get("archive_live") else " · archive site not live yet"
    return "done", f"`release-{ctx['prev']}` at `{rp['sha'][:8]}`{live}"


def _sync(f, ctx):
    if (f.get("integration_pr") or {}).get("state") == "merged":
        return "done", f"`dev-{ctx['release']}` merged into `main`"
    b = f.get("dev_behind_main")
    if b is None:
        return "pending", ""
    return ("done" if b == 0 else "pending"), f"`dev-{ctx['release']}` {b} behind `main`"


def _tags(f, ctx):
    got = [f.get("snapshot_final"), f.get("snapshot_initial"), f.get("snapshot_release")]
    if all(got):
        return "done", "both tags and the GitHub release exist"
    if any(got):
        return "partial", "some tags exist"
    return "pending", ""


def _milestone_closed(f, ctx):
    m = f.get("milestone")
    if not m:
        return "pending", ""
    if m["state"] == "closed":
        return "done", f"[{ctx['release']} milestone]({m['url']}) closed"
    return "pending", f"{m['open']} items still open"


def _flag(key, text):
    def fn(f, ctx):
        return ("done", text) if f.get(key) else ("pending", "")
    return fn


def _dev_next(f, ctx):
    parts = []
    if f.get("dev_next"):
        parts.append(f"`dev-{ctx['next']}` exists")
    if f.get("next_milestone"):
        parts.append(f"{ctx['next']} milestone exists")
    return ("done" if len(parts) == 2 else "partial" if parts else "pending"), ", ".join(parts)


def _cut(f, ctx):
    return ("done", f"{ctx['cut_utc']} UTC") if ctx.get("cut_utc") else ("pending", "")


DETECTORS = {
    "freeze": _freeze,
    "unfreeze": _unfreeze,
    "final_notes_merged": _pr_state("final_notes_pr"),
    "final_notes_open": _pr_state("final_notes_pr", "open"),
    "integration_open": _pr_state("integration_pr", "open"),
    "integration_merged": _pr_state("integration_pr"),
    "schedule_open": _pr_state("schedule_pr", "open"),
    "schedule_merged": _pr_state("schedule_pr"),
    "sunset_open": _sunset("open"),
    "sunset_merged": _sunset("merged"),
    "retarget": _retarget,
    "reviews": _reviews,
    "release_branch": _release_branch,
    "sync": _sync,
    "tags": _tags,
    "milestone_closed": _milestone_closed,
    "release_tag": _flag("release_tag", "release tag is out"),
    "modules": _flag("modules_published", "Go modules published"),
    "dev_next": _dev_next,
    "applier": _pr_state("applier_pr", "open"),
    "cut": _cut,
}
