# Kubernetes Release Docs guide

Training and working notes for the **Docs subteam of the Kubernetes Release Team**: the people who
track every enhancement's documentation, write the release notes, and ship `kubernetes.io` on release
day. The official process lives in the
[Docs role handbook](https://github.com/kubernetes/sig-release/tree/master/release-team/role-handbooks/docs);
this site is the hands-on companion to it.

> **This is not an official Kubernetes release site.** It's community notes kept by past Docs
> Leads. When anything here disagrees with the
> [Docs role handbook](https://github.com/kubernetes/sig-release/tree/master/release-team/role-handbooks/docs),
> the handbook wins.

## Guide

These pages apply to any release.

| Page | What it covers |
|---|---|
| [Release notes: step by step](guide/release-notes-walkthrough.md) | Running `krel release-notes` from install to PR |
| [Release notes: how it works](guide/release-notes.md) | Maps, the pipeline, where state lives, with labs |
| [Reference docs](guide/reference-docs.md) | Regenerating the API, component, kubectl, kubeadm and config references |
| [Release week & release day](guide/release-week.md) | Every task from the week before the release to the day after |
| [Start a release](guide/start-a-release.md) | The form that sets up the next cycle's plan |

## Releases

Each cycle keeps its own onboarding, slides and plan under `releases/`. The plan is generated from
the task catalog and that release's config, and shows progress from its tracking issue.

| Release | Released | Pages |
|---|---|---|
| **v1.38** | Wed 16 Dec 2026 | [Onboarding](releases/v1.38/index.html) · [Slides](releases/v1.38/slides.html) · [Release plan](releases/v1.38/plan-generated.md) · [Release-week notes](releases/v1.38/plan.md) |

## Adding the next release

For the incoming Docs Lead:

1. Open [Start a release](guide/start-a-release.md), fill in the release date, the key dates and
   the team, and check the plan preview. Submitting opens a PR that adds
   `releases/v1.39/release.yaml`.
2. After it merges, the plan page and the tracking issue appear within 30 minutes.
3. In `build/nav.html`, change the release group to the new version, and add a row to the table above.
4. Onboarding pages and slides are hand-written: copy `releases/v1.38/index.html` and `slides.html`
   if you want them.

The guide pages stay where they are; fix them in place when the process changes.
