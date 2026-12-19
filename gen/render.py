"""Render the Plan page (Markdown for pandoc) and the Tracking issue body."""

import re

from . import config, dates, discover, tmpl

ICON = {"done": "✅", "partial": "◐", "pending": "·"}


class Rendered:
    def __init__(self):
        self.warnings = []


def _people(refs, people, public=True):
    return ", ".join(config.person_label(r, people, public) for r in refs if r)


def _poster(task, people):
    """The roster person who posts a task's drafts, if the owner names exactly one."""
    ref = task["owner"]
    if ref in people:
        return people[ref]
    match = [p for p in people.values() if p["role"] == ref]
    return match[0] if len(match) == 1 else None


def _cc(task, cfg):
    poster = _poster(task, cfg["people"])
    names = ["@" + p["slack"] for p in config.team(cfg) if p is not poster]
    return "cc: " + " ".join(names)


def _draft(task, d, ctx, cfg, out):
    body = tmpl.render(d["body"], ctx).rstrip()
    out.warnings += [f"{task['id']}: {m}" for m in tmpl.missing(d["body"], ctx)]
    if d.get("kind", "slack") == "slack":
        body += f"\n\n{_cc(task, cfg)}\nThank you!"
    return body


def _detection(task, facts, ctx):
    if facts is None or not task.get("detect"):
        return "", ""
    status, evidence = discover.detect(task["detect"], facts, ctx)
    if status == "pending" and not evidence:
        return status, ""
    return status, f"{ICON[status]} {evidence}".strip()


def _task_ctx(ctx, facts):
    c = dict(ctx)
    c["facts"] = facts or {}
    return c


def _link(path):
    return path if path.startswith("http") else "../../" + path


def plan_markdown(cfg, catalog, tasks, facts, tracking_issue=None):
    """Return (markdown, warnings). tracking_issue is used when facts weren't discovered."""
    out = Rendered()
    ctx = _task_ctx(config.base_context(cfg), facts)
    people = cfg["people"]
    rel = ctx["release"]
    issue = (facts or {}).get("tracking_issue") or tracking_issue
    lines = [f"# v{rel} release plan", ""]
    lines += [
        f"Generated from [`releases/v{rel}/release.yaml`](https://github.com/{ctx['tracking_repo']}/blob/main/releases/v{rel}/release.yaml)"
        f" and the [Task catalog](https://github.com/{ctx['tracking_repo']}/blob/main/tasks.yaml)."
        " Don't edit this page: change the config or the catalog by PR. Facts and the Detected column"
        " refresh from GitHub every 30 minutes.",
        "",
    ]
    if issue:
        lines += [f"Progress is ticked in the [Tracking issue]({issue['url']}) by the Lead.", ""]
    lines += [f'<div id="plan-progress" data-repo="{ctx["tracking_repo"]}" data-issue="{issue["number"] if issue else ""}"></div>', ""]

    shadows = [p for p in people.values() if p["role"] == "shadow"]
    lines += [
        f"**Lead:** @{ctx['lead']['gh']} · **Shadows:** " + ", ".join("@" + p["gh"] for p in shadows),
        "",
        f"**Release:** {ctx['r_long']} · **Cut:** {ctx['cut_utc'] + ' UTC' if ctx['cut_utc'] else 'not confirmed yet'}"
        f" · **Freeze:** {ctx['freeze_long'] if ctx['cut_utc'] else ctx['freeze_short'] + ', 24h before the cut'}",
        "",
    ]

    if facts:
        lines += ["## Key facts", "", "| | |", "| --- | --- |"]
        f = facts

        def pr(key):
            p = f.get(key)
            return f"[#{p['number']}]({p['url']}) ({p['state']})" if p else "not found yet"
        rows = [
            ("Final release notes", pr("final_notes_pr")),
            ("Integration PR", pr("integration_pr")),
            ("Integration merge hash", f"`{f['integration_pr']['merge_sha']}`" if (f.get("integration_pr") or {}).get("merge_sha") else "not merged yet"),
            ("Freeze issue", f"[#{f['freeze_issue']['number']}]({f['freeze_issue']['url']}) ({f['freeze_issue']['state']})" if f.get("freeze_issue") else "not opened yet"),
            ("Sunset PRs", (f.get("sunset_prs") or {}).get("list", "not found yet")),
            ("`schedule.yaml` PR", pr("schedule_pr")),
            (f"`release-{ctx['prev']}` hash", f"`{f['prev_release_hash']}`" if f.get("prev_release_hash") else "not created yet"),
            (f"`v{rel}.0` tag", "out" if f.get("release_tag") else "not yet"),
            (f"`v0.{ctx['minor']}.0` modules", "published" if f.get("modules_published") else "not yet"),
        ]
        lines += [f"| {k} | {v} |" for k, v in rows] + [""]

    shown = config.key_date_labels(cfg)
    lines += ["| Key date | When |", "| --- | --- |"]
    lines += [f"| {label} | {shown[name]} |" for name, label, _ in dates.KEY_DATES] + [""]
    if any(t["_due"]["estimated"] for t in tasks):
        lines += ["Dates marked `~` are estimates from the release date. Add the real key dates under"
                  " `dates:` in `release.yaml` once the release timeline is published.", ""]

    by_phase = {}
    for t in tasks:
        by_phase.setdefault(t["_phase"], []).append(t)

    for key, heading in dates.PHASES:
        group = by_phase.get(key)
        if not group:
            continue
        lines += [f"## {heading}", "", "| Done | Task | Owner | Reviewer | Due | Detected |",
                  "| :--: | --- | --- | --- | --- | --- |"]
        for t in group:
            title = tmpl.render(t["title"], ctx)
            owner = _people([t["owner"]] + list(t.get("helpers") or []), people)
            reviewer = _people([t.get("reviewer")], people)
            _, det = _detection(t, facts, ctx)
            box = f'<input type="checkbox" disabled data-task="{t["id"]}" aria-label="Done">'
            lines.append(f"| {box} | [{title}](#t-{t['id']}) | {owner} | {reviewer} | {t['_due']['label']} | {det} |")
        lines.append("")

    lines += ["## Task details", ""]
    hb_base = catalog.get("handbook", "")
    for key, heading in dates.PHASES:
        for t in by_phase.get(key, []):
            title = tmpl.render(t["title"], ctx)
            lines += [f'<a id="t-{t["id"]}"></a>', "", f"### {title}", ""]
            meta = [f"**Owner:** {_people([t['owner']] + list(t.get('helpers') or []), people)}"]
            if t.get("reviewer"):
                meta.append(f"**Reviewer:** {_people([t['reviewer']], people)}")
            meta.append(f"**Due:** {t['_due']['label']}")
            lines += [" · ".join(meta), ""]
            links = []
            if t.get("handbook"):
                hb = t["handbook"]
                links.append(f"[Official handbook ↗]({hb if hb.startswith('http') else hb_base + hb})")
            if t.get("guide"):
                links.append(f"[Guide ↗]({_link(t['guide'])})")
            if links:
                lines += [" · ".join(links), ""]
            _, det = _detection(t, facts, ctx)
            if det:
                lines += [f"**Detected:** {det}", ""]
            if t.get("notes"):
                lines += [tmpl.render(t["notes"], ctx).rstrip(), ""]
                out.warnings += [f"{t['id']}: {m}" for m in tmpl.missing(t["notes"], ctx)]
            if t.get("commands"):
                lines += ["**Commands**", "", "```shell", tmpl.render(t["commands"], ctx).rstrip(), "```", ""]
                out.warnings += [f"{t['id']}: {m}" for m in tmpl.missing(t["commands"], ctx)]
            for d in t.get("drafts") or []:
                kind = {"slack": "Slack", "dm": "Slack DM", "github": "GitHub comment", "agenda": "Meeting agenda"}[d.get("kind", "slack")]
                lines += [f"**Draft · {kind} · {tmpl.render(d.get('to', ''), ctx)}**", "", "```text",
                          _draft(t, d, ctx, cfg, out), "```", ""]
    warnings = sorted(set(out.warnings))
    if facts is None:  # facts.* can't resolve without discovery; only flag the rest
        warnings = [w for w in warnings if ": facts." not in w]
    return "\n".join(lines), warnings


TICK = re.compile(r"^- \[([ xX])\] .*<!-- task:([\w-]+) -->\s*$", re.M)


def ticks(body):
    """task id -> ticked, from an existing Tracking issue body."""
    return {tid: mark.lower() == "x" for mark, tid in TICK.findall(body or "")}


def issue_title(cfg):
    return f"v{cfg['release']} Release Docs tracking"


def issue_body(cfg, tasks, facts, previous_body=""):
    ctx = _task_ctx(config.base_context(cfg), facts)
    kept = ticks(previous_body)
    plan = f"{ctx['site']}/releases/v{ctx['release']}/{cfg.get('plan_file', 'plan.md').replace('.md', '.html')}"
    lines = [
        "<!-- Generated from releases/v{0}/release.yaml. Text is rewritten on every run; ticks are kept. Notes go in comments. -->".format(ctx["release"]),
        f"Plan with commands and drafts: {plan}",
        "",
        "Only the Lead ticks. ✅ / ◐ are Detections from GitHub: hints, not ticks.",
        "",
    ]
    by_phase = {}
    for t in tasks:
        by_phase.setdefault(t["_phase"], []).append(t)
    for key, heading in dates.PHASES:
        group = by_phase.get(key)
        if not group:
            continue
        lines += [f"### {heading}", ""]
        for t in group:
            mark = "x" if kept.get(t["id"]) else " "
            title = tmpl.render(t["title"], ctx)
            owner = _people([t["owner"]] + list(t.get("helpers") or []), cfg["people"])
            _, det = _detection(t, facts, ctx)
            det = f" — {det}" if det else ""
            lines.append(f"- [{mark}] **{title}** · {owner} · {t['_due']['label']} · [details]({plan}#t-{t['id']}){det} <!-- task:{t['id']} -->")
        lines.append("")
    return "\n".join(lines)
