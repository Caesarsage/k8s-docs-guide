# Release Docs Guide

A guide for the Kubernetes Release Docs team: release-agnostic how-to pages plus a generated
plan for each release cycle.

## Language

**Guide**:
The release-agnostic pages that explain how each Release Docs task is done.
_Avoid_: Handbook (that is SIG Release's `release-team/role-handbooks/docs`)

**Handbook**:
SIG Release's official Release Docs role handbook in `kubernetes/sig-release`. Tasks link it first when a matching section exists, then the Guide.
_Avoid_: Docs, process doc

**Plan**:
The per-release page listing every task with its owner, due date and the exact commands for that release.
_Avoid_: Checklist, tracker

**Task catalog**:
The release-agnostic list of every Release Docs task from the start of the cycle to after the release, each with a title, owner role, due offset, commands, Guide link and Detection rule. Changes rarely, and benefits every later release.
_Avoid_: Template, checklist

**Task**:
One entry in the Task catalog; in a Plan it is bound to a person, a date and that release's facts.
_Avoid_: Step, item, action

**Due offset**:
When a Task is due, counted from a Key date (for example R-7, R-2 AoE, R-1 cut-24h, docs-freeze-7, start+7).
_Avoid_: Deadline, date

**Key date**:
A date in the release timeline that Due offsets count from: release day (R), the start of the cycle, Enhancements Freeze, the two docs deadlines, Code Freeze and Docs Freeze. Set in the Release config; estimated from R, and marked `~`, until it is.
_Avoid_: Milestone (that is the GitHub milestone), deadline

**Repeating task**:
A Task done many times in a cycle (weekly branch sync, release notes for each pre-release). It has one entry and one tick; who does it each time is in the team's sign-up sheet.
_Avoid_: Recurring task, series

**Draft**:
A paste-ready message (Slack post, GitHub comment, issue body) attached to a Task and filled from the Roster and facts. Drafts are never sent by the generator.
_Avoid_: Template (the catalog form), notification

**Release config**:
The one file per release holding the facts that vary between cycles (dates, people, PR and issue numbers, hashes); the Plan and Tracking issue are generated from it.
_Avoid_: Settings, inputs, variables

**Discovered fact**:
A release fact that is looked up from GitHub during the cycle (freeze issue, sunset PRs, merge hashes) rather than written in the Release config; the config can override it.
_Avoid_: Auto value, live data

**Tracking issue**:
A public GitHub issue in the guide repo, one per release, holding a checkbox per task; the shared record of what is done. Only the Lead ticks it; shadows report in Slack.

**Detection**:
Evidence the generator finds that a task looks done (a merge, a closed issue, a tag), shown next to the task as a hint. It never ticks the box.
_Avoid_: Auto-tick, check

**Roster**:
The people in one release's Release config, each with a GitHub handle, a Slack handle and a role (lead, shadow, chair, release manager). Public pages use GitHub handles; Slack drafts use Slack handles.
_Avoid_: Team list, contacts

**Lead**:
The Release Docs Lead for one cycle, added as a temporary collaborator on the guide repo for that cycle only.
_Avoid_: Owner, admin
_Avoid_: Board, state
