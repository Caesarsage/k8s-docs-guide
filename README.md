# K8s Docs Guide

Training and working notes for the Docs subteam of the Kubernetes Release Team.

Not an official Kubernetes release site. The source of truth is the
[Docs role handbook](https://github.com/kubernetes/sig-release/tree/master/release-team/role-handbooks/docs).

Site: https://caesarsage.github.io/k8s-docs-guide/

## Layout

| Path | What |
|---|---|
| `index.md` | Home page |
| `guide/*.md` | Release-agnostic guide pages |
| `releases/<version>/` | One folder per release: onboarding (`index.html`), slides, plan (`plan.md`) |
| `build/nav.html` | The nav bar, shared by every page |
| `build/template.html`, `build/filter.lua` | Pandoc template and link filter for the `.md` pages |
| `assets/` | Shared nav styles, the light/dark toggle, and `plan.js` (ticks and copy buttons on plan pages) |
| `tasks.yaml` | Task catalog: every Docs task in the cycle, its due offset from a key date, commands and drafts |
| `releases/<version>/release.yaml` | Release config: release date, key dates, people, assignments, fact overrides |
| `gen/` | Plan generator (`python -m gen --help`) |
| `CONTEXT.md`, `docs/` | Glossary, decisions, and the generator plan |

## Build

Needs pandoc 3.8+, python3 and PyYAML.

```shell
python3 -m venv .venv && .venv/bin/pip install pyyaml   # once
```

```shell
./build.sh
GEN_FLAGS=--discover ./build.sh   # same, with facts and Detections from GitHub
python3 -m http.server   # then open http://localhost:8000/
.venv/bin/python -m unittest discover tests
```

Edit the `.md` files and `build/nav.html`, not the generated `.html`. The hand-written pages in
`releases/<version>/` keep their own content; `build.sh` only refreshes their nav.

The `.html` built from `.md` isn't committed. The `site` workflow builds and deploys on every push
to `main` and every 30 minutes.

## Release plans

1. The new Lead opens **Guide → Start a release** on the site, fills in the release date, the key
   dates from the release timeline (or leaves them to be estimated) and the team, and checks the
   plan preview. Submitting opens GitHub with `releases/vX.Y/release.yaml` filled in; propose it
   as a PR. (CLI alternative: `.venv/bin/python -m gen new 1.39`.)
2. The `check` workflow validates the PR. After it merges, the workflow renders the plan and creates the
   "v1.39 Release Docs tracking" issue in this repo. The Lead ticks tasks there; the plan page mirrors
   the ticks. Detections (✅ ◐) are hints and never tick anything.
3. The Lead needs to be a collaborator here, so they can tick the issue.

Discovery runs until 30 days after release day. After that the plan keeps its last facts and still
mirrors the issue's ticks.

## One-time switch to the workflow

1. Settings → Pages → Source: **GitHub Actions**.
2. Stop tracking the built HTML (the hand-written release pages stay):

   ```shell
   git rm --cached index.html guide/*.html releases/v1.38/plan.html
   ```
