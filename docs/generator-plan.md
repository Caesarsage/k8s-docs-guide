# Plan generator: implementation plan

Status: all seven phases are built. What is still open is under [Open items](#open-items).

Turns one Release config into a Plan page and a Tracking issue, refreshed from GitHub. Terms are
defined in [CONTEXT.md](../CONTEXT.md); the tick-state decision is
[ADR 0001](adr/0001-tick-state-in-a-github-issue.md).

## Files

```
tasks.yaml                       Task catalog (release-agnostic)
releases/v1.39/release.yaml      Release config (one per release)
gen/                             generator (Python 3, PyYAML)
  config.py                      load + validate config, merge catalog overrides
  dates.py                       Due offset -> date (R, R-1, AoE, cut-24h)
  tmpl.py                        {{ dotted.path }} templating
  github.py                      small GitHub REST client
  discover.py                    Discovered facts from the GitHub API, and Detections
  render.py                      Plan markdown + Tracking issue body
  issue.py                       create/update Tracking issue, keep ticks
  new_release.py                 scaffold: copy last config, bump version
  form_data.py                   data for the "Start a release" page
assets/plan.js                   page script: read issue ticks, show progress
assets/new-release.js            the "Start a release" form and plan preview
.github/workflows/site.yml       build + discover + deploy Pages + sync issue
.github/workflows/check.yml      on a PR: configs load, plans render, tests pass
```

`build.sh` keeps running pandoc; it gains a `gen` step before it. Generated HTML is no longer
committed (remove `*.html` from git except the hand-written `index.html`/`slides.html`).

## Release config (sketch)

```yaml
release: "1.39"
release_date: 2027-04-21        # R
cut_utc: null                   # "16:00" once the Branch Manager confirms
dates:                          # Key dates; any left out is estimated from R and marked ~
  start: 2027-01-11
  enhancements-freeze: 2027-02-09
  placeholder: 2027-03-04
  code-freeze: 2027-03-22
  ready-for-review: 2027-03-30
  docs-freeze: 2027-04-08
people:
  lead:     {gh: someone, slack: "Some One"}
  chielo:   {gh: ChieloChi, slack: Chielo, role: shadow}
  chair:    {gh: katcosgrove, slack: "Kat Cosgrove", role: chair}
assign:                          # task id -> owner/reviewer (roster keys)
  sunset-prs: chielo
  ref-docs-api: {owner: chielo, reviewer: yashasvi}
skip: []                         # task ids not used this cycle
add: []                          # extra one-off tasks, same shape as catalog
facts: {}                        # overrides for Discovered facts
tracking_issue: null             # filled by the generator on first run
```

## Task catalog entry (sketch)

```yaml
- id: freeze
  title: Freeze k/website
  due: R-1 cut-24h              # or docs-freeze-7, "placeholder AoE", start+7
  owner: lead
  handbook: https://github.com/kubernetes/sig-release/blob/master/release-team/role-handbooks/docs/README.md#...
  guide: guide/release-week.md#the-day-before-r1
  commands: |
    gh issue create -R kubernetes/website --title "Freeze k/website for Kubernetes v{{release}} release" ...
  drafts:
    - channel: "#sig-docs"
      body: |
        :loudspeaker: *Notice from the v{{release}} Release Docs team*
        ... {{facts.freeze_issue_url}} ...
        {{cc}}
        Thank you!
  detect: freeze_issue_open
```

House rules built into rendering, not left to each template: Slack drafts end with the cc line
from the Roster directly above "Thank you!"; public output uses GitHub handles; links are full
URLs; no names in thanks.

## Discovered facts (v1)

| Fact | Lookup |
|---|---|
| `freeze_issue` | open/closed issue in k/website, label `tide/merge-blocker`, title contains `v{{release}}` |
| `integration_pr` | PR in k/website, head `dev-{{release}}`, base `main` |
| `integration_merge_hash` | that PR's merge commit |
| `sunset_prs` | PRs titled `Updates v1.N hugo.toml for release v{{release}}`, keyed by base branch |
| `schedule_pr` | PR touching `data/releases/schedule.yaml` titled `Add v{{release}}` |
| `prev_release_hash` | head of `release-{{prev}}` (recorded at sync time) |
| `final_notes_pr` | sig-release PR touching `releases/release-{{release}}/release-notes/` |
| `release_tag` | `v{{release}}.0` exists in kubernetes/kubernetes |
| `modules_published` | `v0.{{minor}}.0` tag exists in kubernetes/api |
| `milestone` | k/website milestone titled `{{release}}`: number, state, open count |

## Detections (v1)

Shown as a hint next to the task; never tick.

| Task | Evidence |
|---|---|
| freeze | freeze issue open with label |
| release-branch | `release-{{prev}}` exists |
| sync | `dev-{{release}}` behind `main` by 0 |
| final-notes | final notes PR merged |
| integration-merge | integration PR merged; show hash |
| sunset-prs, schedule | each PR merged |
| unfreeze | freeze issue closed |
| close-milestone | milestone closed |
| snapshot-tags | both tags exist; release `snapshot-initial-v{{release}}` exists |
| dev-next | `dev-{{next}}` exists; milestone `{{next}}` exists |

## Tracking issue

- Title `v{{release}} Release Docs tracking`, in this repo; number saved to the config by the
  first run (the workflow opens a PR for that one line, or the Lead adds it).
- Body fully generated: one checkbox per task, grouped by phase, each with
  `<!-- task:<id> -->`, owner, due date, Detection hint and a link to the Plan section.
- On rewrite: parse existing checkboxes by task id, keep their state, drop removed tasks, add new
  ones unticked.

## Plan page

- Generated `releases/v{{release}}/plan.md`: phases by Due offset, each task with owner/reviewer,
  due date (UTC and AoE where relevant), Handbook link, then Guide link, commands, drafts
  (copy button), Detection hint.
- `assets/plan.js` fetches the issue body from the public API on load, marks tasks done and draws
  a progress bar; each checkbox links to the issue. Falls back to "status unavailable" on rate
  limit.

## Workflow

`.github/workflows/site.yml`, on push to main, every 30 minutes, and manual dispatch:

1. Install pandoc, Python deps.
2. For each release whose R+30 days hasn't passed: discover facts, render Plan, sync issue
   (`GITHUB_TOKEN`, `issues: write`).
3. Run `build.sh`, upload the Pages artifact, deploy.

Past releases build from their last committed config with discovery off.

## Phases

1. **Catalog from v1.38.** Write `tasks.yaml` from the 36 rows of the hand-written v1.38 plan,
   plus the tasks added in release week and after it (test-infra applier PR, late CHANGELOG fix,
   shadow evaluations, successor nomination).
2. **Render without GitHub.** Config + catalog + dates -> Plan markdown. Test: v1.38 config
   reproduces the hand-written page's tasks, owners and dates.
3. **Discovery + Detections** against v1.38 (all facts exist now). Test: every fact in the
   table resolves to what happened this week.
4. **Tracking issue sync** with tick preservation. Test on a throwaway issue: tick, rerun,
   tick survives; remove a task, it disappears.
5. **Page mirror** (`plan.js`).
6. **Workflow + Pages deploy**; stop committing HTML.
7. **Scaffold** `new_release.py 1.39` and the "Start a release" page; hand the 1.39 Lead the PR.

## Open items

- The Handbook has no section for generating the reference docs, so the three `ref-docs-*` tasks
  link only the Guide. Raise it under `handbook-fixes`.
- A repeating task (`repeats:` + `until:`) is one entry and one tick. If a Lead wants a tick per
  week, that needs dated instances.
- The estimates for Key dates are the v1.38 timeline's offsets from release day. Recheck them
  against the next two timelines.
- The "update Slack" and "reassign" steps need defining (asked of Kat).
