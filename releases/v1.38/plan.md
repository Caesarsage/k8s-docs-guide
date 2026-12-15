# v1.38 release-week plan

Who owns what from 9 Dec until after the release on Wed 16 Dec 2026. Written Wed 9 Dec, after Docs
Freeze (62/62 merged, 7 no docs needed, 0 open). The reusable version of these steps, without the
v1.38 numbers, is [Release week & release day](../../guide/release-week.md).

**Lead:** @Caesarsage

**Shadows:** @ChieloChi, @AnshumanTripathi, @yashasvimisra2798, @whtssub

## State on 15 Dec

|                |                                                                                                                                                        |
| -------------- | ------------------------------------------------------------------------------------------------------------------------------------------------------ |
| rc.0           | Tagged; `release-1.38` cut 6 Dec. rc.0 notes merged 9 Dec: [sig-release#3151](https://github.com/kubernetes/sig-release/pull/3151) (@AnshumanTripathi) |
| rc.1           | Tagged 9 Dec. rc.1 notes folded into the final release notes ([sig-release#3157](https://github.com/kubernetes/sig-release/pull/3157), @Caesarsage)                                      |
| Integration PR | [#57502](https://github.com/kubernetes/website/pull/57502) (`dev-1.38` → `main`, on hold). Needs `lgtm` + `approved`. `dev-1.38` synced with `main` in [#61075](https://github.com/kubernetes/website/pull/61075)        |
| #59986         | Closed, milestone cleared; author can reopen against `main` after release                                                                              |
| #57398         | Closed 12 Dec. Only [#60757](https://github.com/kubernetes/website/pull/60757) (`schedule.yaml`) is open on `dev-1.38`                                                                           |
| Freeze         | **Frozen Tue 15 Dec, 20:00 UTC** ([#61074](https://github.com/kubernetes/website/issues/61074)). Cut at about 16:00 UTC on Wed 16 Dec                                                                |

### `dev-1.38` patch versions (fix before release day)

|       | In #57502 | Latest tag (9 Dec) |
| ----- | --------- | ------------------ |
| v1.37 | v1.37.0   | v1.37.4            |
| v1.36 | v1.36.4   | v1.36.8            |
| v1.35 | v1.35.8   | v1.35.12           |
| v1.34 | v1.34.11  | v1.34.13           |

Recheck on 15 Dec in case another patch ships. The four sunset PRs need the same numbers.

## Pre-release (9 – 15 Dec)

| Done | Task                                                                                                                                               | Owner                                                           | By             |
| :--: | -------------------------------------------------------------------------------------------------------------------------------------------------- | --------------------------------------------------------------- | -------------- |
| [x]  | Merge rc.0 notes ([#3151](https://github.com/kubernetes/sig-release/pull/3151))                                                                    | @AnshumanTripathi, @Caesarsage reviews                          | Wed 9          |
| [x]  | rc.1 release notes (folded into the final PR, [sig-release#3157](https://github.com/kubernetes/sig-release/pull/3157)) · [More info](../../guide/release-notes-walkthrough.md)                                                                         | @Caesarsage                                                     | Fri 11         |
| [x]  | Final release notes: style pass, review PR ([#3157](https://github.com/kubernetes/sig-release/pull/3157)), #chairs-and-techleads post                                                                             | **@Caesarsage**                                                 | PR by Thu 10   |
| [x]  | Final release notes **merged**; close the Known Issues issue                                                                                       | **@Caesarsage**                                                 | **Mon 14 AoE** |
| [x]  | Four `hugo.toml` sunset PRs (1.37 → `main` then `release-1.37`; 1.36; 1.35; 1.34), all on hold · [More info](#four-hugotoml-sunset-prs--chielochi) | @ChieloChi                                                      | Fri 11         |
| [x]  | `dev-1.38` patch-version fix (table above), merged in [#60601](https://github.com/kubernetes/website/pull/60601) · [More info](#dev-138-patch-version-fix--chielochi)                                                    | @ChieloChi                                                      | Fri 11         |
| [x]  | `schedule.yaml` PR on `dev-1.38` ([#60757](https://github.com/kubernetes/website/pull/60757), on hold) · [More info](#scheduleyaml-pr--anshumantripathi)                                                                 | @AnshumanTripathi; @Caesarsage gets the Release Manager `/lgtm` | Fri 11         |
| [ ]  | Release blog ready for review                                                                                                                      | @Caesarsage, with Comms                                         | Thu 10 AoE     |
| [x]  | Release-day PoC from SIG Docs (Netlify, branch creation, blog)                                                                                     | @Caesarsage                                                     | Fri 11         |
| [x]  | Release cut time from the Branch Manager (about 16:00 UTC Wed 16)                                                                                                           | @Caesarsage                                                     | Fri 11         |
| [x]  | kubeadm docs confirmation in #sig-cluster-lifecycle (handbook template), confirmed complete · [More info](#kubeadm-confirmation--whtssub)                              | @whtssub                                                        | Fri 11         |
| [x]  | Localization discussion comment with freeze + release dates (handbook template) · [More info](#localization-notice--caesarsage)                    | @Caesarsage                                                     | Mon 14         |
| [x]  | #sig-docs freeze notice with freeze + release dates · [More info](#sig-docs-freeze-notice--caesarsage)                                             | @Caesarsage                                                     | Mon 14         |
| [x]  | Follow #57398 off `dev-1.38` · [More info](#follow-57398-off-dev-138--yashasvimisra2798)                                                           | @Caesarsage                                                     | Mon 14         |
| [x]  | `website-maintainers` access ([k/org#6629](https://github.com/kubernetes/org/pull/6629), already merged)                                           | @Caesarsage                                                     | Mon 14         |
| [x]  | Milestone review: list what's still on 1.38 · [More info](#milestone-list--anshumantripathi-mon-14-dec)                                            | @AnshumanTripathi lists, @Caesarsage decides                    | Mon 14         |
| [x]  | Release team status update                                                                                                                         | @Caesarsage                                                     | Mon 14         |

## Tue 15 Dec — day before

| Done | Task                                                                                                                                 | Owner                                  |
| :--: | ------------------------------------------------------------------------------------------------------------------------------------ | -------------------------------------- |
| [x]  | Freeze `k/website` ([#61074](https://github.com/kubernetes/website/issues/61074)) · [More info](../../guide/release-week.md#the-day-before-r1)                         | @Caesarsage                            |
| [ ]  | Create `release-1.37` (done) + Netlify site `k8s-v1-37` (Kat, Wed before the cut)                                                                                     | @Caesarsage + SIG Docs chair           |
| [x]  | Retarget the 1.37 sunset PR to `release-1.37` · [More info](#retarget-the-137-sunset-pr--chielochi-tue-15-dec)                       | @ChieloChi                             |
| [x]  | Sync `main` → `dev-1.38` ([#61075](https://github.com/kubernetes/website/pull/61075)) and → `release-1.37` (merge commits); last `release-1.37` hash `fb6f79ec`                                   | @Caesarsage                            |
| [ ]  | `lgtm` + `approved` on #57502 (sunset PRs and `schedule.yaml` done) · [More info](#chase-reviews--chielochi-mon-14--tue-15-dec) | @Caesarsage; @ChieloChi chases reviews |

## Wed 16 Dec — release day

| Done | Task                                                                                                                                                     | Owner                                                     |
| :--: | -------------------------------------------------------------------------------------------------------------------------------------------------------- | --------------------------------------------------------- |
| [ ]  | Merge #57502 (merge commit, keep `dev-1.38`, record the hash) · [More info](../../guide/release-week.md#release-day-r)                                   | @Caesarsage                                               |
| [ ]  | Live-site click-through: nav, version dropdown, API reference, supported versions · [More info](#live-site-check--yashasvimisra2798--whtssub-wed-16-dec) | @yashasvimisra2798 + @whtssub check, @Caesarsage confirms |
| [ ]  | Publish the release blog; send the link to the release team                                                                                              | @Caesarsage                                               |
| [ ]  | Merge `schedule.yaml` and the four sunset PRs                                                                                                            | @Caesarsage                                               |
| [ ]  | Unfreeze `k/website`; close the 1.38 milestone (never delete)                                                                                            | @Caesarsage                                               |
| [ ]  | Snapshot tags + GitHub release (can slip to 17 Dec)                                                                                                      | @Caesarsage                                               |

## After the release

| Done | Task                                                                                                                                                     | Owner                                                                     |
| :--: | -------------------------------------------------------------------------------------------------------------------------------------------------------- | ------------------------------------------------------------------------- |
| [ ]  | `dev-1.39`, prow milestone applier, 1.39 milestone, Netlify, Slack, reassign                                                                             | @Caesarsage + chair                                                       |
| [ ]  | Remove @Caesarsage's temporary `website-maintainers` access                                                                                              | @Caesarsage                                                               |
| [ ]  | Reference docs: Kubernetes API, HTML + Markdown · [More info](https://kubernetes.io/docs/contribute/generate-ref-docs/release-generation/)               | @ChieloChi                                                                |
| [ ]  | Reference docs: components, kubectl, kubeadm · [More info](https://kubernetes.io/docs/contribute/generate-ref-docs/release-generation/)                  | @AnshumanTripathi                                                         |
| [ ]  | Reference docs: configuration API (`genref`) · [More info](https://kubernetes.io/docs/contribute/generate-ref-docs/release-generation/)                  | @yashasvimisra2798                                                        |
| [ ]  | Reference docs: review all PRs                                                                                                                           | @Caesarsage                                                               |
| [ ]  | Reference docs preview checks                                                                                                                            | @whtssub                                                                  |
| [ ]  | Handbook + release-generation guide fixes (below)                                                                                                        | @Caesarsage, or @ChieloChi drafts                                         |
| [ ]  | Retro, transition call with the 1.39 lead                                                                                                                | @Caesarsage                                                               |

## How to do the delegated tasks

Reference docs have their own guide
([release-generation](https://kubernetes.io/docs/contribute/generate-ref-docs/release-generation/));
use `1.38` even when the page shows `1.39`. The rest are below.

Patch versions used below are from 9 Dec. Recheck the latest tags on 15 Dec:
`gh api repos/kubernetes/kubernetes/git/matching-refs/tags/v1.37. --jq '.[].ref'` (same for 1.36, 1.35, 1.34).

### Four `hugo.toml` sunset PRs — @ChieloChi

Each archived site (`v1-37`, `v1-36`, `v1-35`, `v1-34`.docs.kubernetes.io) builds from its own
`release-1.xx` branch and has its own `hugo.toml`. These PRs make each archived site say "v1.38 is
latest" and list the new version set. **Hold all four; merge none before the release.**

**v1.37 cycle examples** (all merged on release day, 26 Aug 2026, after `/hold cancel`):
[#57134](https://github.com/kubernetes/website/pull/57134) (1.33),
[#57135](https://github.com/kubernetes/website/pull/57135) (1.34),
[#57136](https://github.com/kubernetes/website/pull/57136) (1.35),
[#57188](https://github.com/kubernetes/website/pull/57188) (1.36, the newly archived branch).
They first opened a set on 18 Aug (#57051–#57054), closed them the same day, and reopened on 23 Aug.
The newly archived one was opened on release day straight against `release-1.36` instead of
retargeted; either way works.

⚠️ #57188 left the `v1.36` list entry as `url = "https://kubernetes.io"`, and `release-1.36` still
has that today. Don't copy it: the list below uses the versioned URL, so our 1.36 PR fixes it.

PR description, as they used it:

```
This PR updates the hugo.toml for v1.36 ahead of the v1.38 release.

/hold for v1.38 release day
```

**Every one of the four PRs, in `hugo.toml`:**

- `latest = "v1.38"`
- `githubbranch` under `version` → that branch's latest patch (`v1.36.8` on `release-1.36`, and so on)
- Replace the `[[params.versions]]` list with exactly this:

```toml
[[params.versions]]
version = "v1.38"
githubbranch = "v1.38.0"
docsbranch = "main"
url = "https://kubernetes.io"

[[params.versions]]
version = "v1.37"
githubbranch = "v1.37.4"
docsbranch = "release-1.37"
url = "https://v1-37.docs.kubernetes.io"

[[params.versions]]
version = "v1.36"
githubbranch = "v1.36.8"
docsbranch = "release-1.36"
url = "https://v1-36.docs.kubernetes.io"

[[params.versions]]
version = "v1.35"
githubbranch = "v1.35.12"
docsbranch = "release-1.35"
url = "https://v1-35.docs.kubernetes.io"

[[params.versions]]
version = "v1.34"
githubbranch = "v1.34.13"
docsbranch = "release-1.34"
url = "https://v1-34.docs.kubernetes.io"
```

(v1.33 drops off the list.)

**Extra changes on the 1.37 one only** (it's `main` today, so it still looks like the live site):

- `baseURL = "https://v1-37.docs.kubernetes.io/"`
- `githubbranch = "v1.37.4"`, `docsbranch = "release-1.37"`, `deprecated = true`
- `release-1.37` doesn't exist until 15 Dec, so open it against `main` and retarget it then

| PR  | Base                              | Title                                     |
| --- | --------------------------------- | ----------------------------------------- |
| 1   | `main` → `release-1.37` on 15 Dec | Updates v1.37 hugo.toml for release v1.38 |
| 2   | `release-1.36`                    | Updates v1.36 hugo.toml for release v1.38 |
| 3   | `release-1.35`                    | Updates v1.35 hugo.toml for release v1.38 |
| 4   | `release-1.34`                    | Updates v1.34 hugo.toml for release v1.38 |

On release day @Caesarsage posts "/hold cancel" on all four once the site is unfrozen, as the v1.37 lead did.
Check each Netlify preview: the version dropdown shows v1.38 as latest and the archive banner shows.

### `dev-1.38` patch-version fix — @ChieloChi

The integration PR [#57502](https://github.com/kubernetes/website/pull/57502) carries `dev-1.38`'s
`hugo.toml`. Its version list is right but its patch numbers are old. One PR to `dev-1.38` that
changes only the `githubbranch` values in `[[params.versions]]`:

| Entry | From       | To         |
| ----- | ---------- | ---------- |
| v1.37 | `v1.37.0`  | `v1.37.4`  |
| v1.36 | `v1.36.4`  | `v1.36.8`  |
| v1.35 | `v1.35.8`  | `v1.35.12` |
| v1.34 | `v1.34.11` | `v1.34.13` |

Leave the v1.38 entry and everything above the list alone. Title: "Update patch versions in hugo.toml for v1.38".

The v1.37 cycle opened this ([#57055](https://github.com/kubernetes/website/pull/57055)) but closed
it and never redid it. That's why the live site's dropdown still points at `v1.36.0`, `v1.35.3`,
`v1.34.6`. Don't skip it this time.

### `schedule.yaml` PR — @AnshumanTripathi

Adds v1.38 to [kubernetes.io/releases](https://kubernetes.io/releases/). File:
`data/releases/schedule.yaml`. Merged by @Caesarsage on release day.

1. Make sure `dev-1.38` has the latest `main` first: Release Managers updated this file on `main`
   today (9 Dec), and an outdated base causes conflicts.
2. Write the entry by hand. The file header mentions `schedule-builder`, but in the v1.37 cycle it
   didn't add a new release ([#57050](https://github.com/kubernetes/website/pull/57050), hand-written,
   same shape as below).
3. Add this as the **first** entry under `schedules:`:

```yaml
- endOfLifeDate: "2028-02-28"
  maintenanceModeStartDate: "2027-12-28"
  next:
    cherryPickDeadline: "2027-01-08"
    release: 1.38.1
    targetDate: "2027-01-12"
  release: "1.38"
  releaseDate: "2026-12-16"
```

How the dates are worked out:

- `targetDate`: patch releases in this file land on the **2nd Tuesday** of the month
  (1.37.1 on 15 Sep, 1.37.2 on 13 Oct, 1.37.4 on 8 Dec), so Jan 2027 → 12 Jan.
  The handbook says "2nd Wednesday"; the file says otherwise.
- `cherryPickDeadline`: the Friday before (8 Jan)
- `endOfLifeDate`: the 28th, 14 months after the release month (1.37: Aug 2026 → Oct 2027;
  1.38: Dec 2026 → Feb 2028)
- `maintenanceModeStartDate`: 2 months before EOL

4. PR to `dev-1.38`, title "Add v1.38 to release schedule". Then tag `@kubernetes/release-managers`
   to confirm the 1.38.1 date, as @dipesh-rawat did on #57050 — January dates often move for the
   holidays. A Release Manager `/lgtm` on the dates is required.

### Retarget the 1.37 sunset PR — @ChieloChi (Tue 15 Dec)

Once @Caesarsage has created `release-1.37`: on the PR, **Edit** next to the title → change base to
`release-1.37`. If the diff then shows more than `hugo.toml`, rebase onto `release-1.37`.

### Chase reviews — @ChieloChi (Mon 14 – Tue 15 Dec)

Every PR in this file needs `lgtm` + `approved` before 16 Dec. Tag
`@kubernetes/sig-docs-en-owners` on any that doesn't have both by Monday and post the list in the thread.

### kubeadm confirmation — @whtssub

Post in [#sig-cluster-lifecycle](https://kubernetes.slack.com/messages/sig-cluster-lifecycle/):

```
Hi #sig-cluster-lifecycle :wave: v1.38 Release Docs team here. Can someone confirm that all kubeadm documentation (upgrade guides, installation docs, changes) is in place for the v1.38 release on Wednesday 16 December?

cc: @Destiny Erhabor @subhasmita @Yashasvi Misra @anshuman @Chielo
Thank you!
```

Report the answer in our thread. If anything's missing, tell @Caesarsage straight away.

### Localization notice — @Caesarsage

Comment on the localization discussion from the start of the cycle:

```
Hello localization team leads! :wave:

No action needed from you, but a heads-up: the kubernetes/website repo will be frozen from Tuesday 15 December, 16:00 UTC, for the v1.38 release on Wednesday 16 December. Branches main and dev-1.38 are up to date.

Let me know if I can help with anything. Thanks!
```

### #sig-docs freeze notice — @Caesarsage

Post in #sig-docs:

```
:loudspeaker: *Notice from the v1.38 Release Docs team*

Hi #sig-docs team :wave: heads-up: kubernetes/website will be frozen from Tuesday 15 December, 16:00 UTC, for the v1.38 release on Wednesday 16 December. No PRs will merge during the freeze. We'll post here again once the release is out and the repo is unfrozen.

cc: @subhasmita @Yashasvi Misra @anshuman @Chielo
Thank you!
```

### Follow #57398 off `dev-1.38` — @yashasvimisra2798

@katcosgrove asked the author on 2 Dec whether it can be closed. If there's no reply by Fri 11, comment:

```
Hi @wasylkowski-a :wave: v1.38 Docs team here. We're freezing dev-1.38 for the release, so we're closing this for now. Please reopen it against dev-1.39 once the feature gate removal is scheduled. Thank you!

/close
```

### Milestone list — @AnshumanTripathi (Mon 14 Dec)

List every **open** PR in the [1.38 milestone](https://github.com/kubernetes/website/milestone) and
every open PR with base `dev-1.38`. Exclude blogs (they target `main`). Post the list in our thread
with one line each: what it is and whether it's ready. @Caesarsage decides what moves out.

```shell
gh pr list -R kubernetes/website --search 'milestone:1.38' --state open
gh pr list -R kubernetes/website --base dev-1.38 --state open
```

### Live-site check — @yashasvimisra2798 + @whtssub (Wed 16 Dec)

After @Caesarsage posts "integration merged" in the thread, open https://kubernetes.io and check, then report
✅ or ❌ for each:

- [ ] Version dropdown shows v1.38 as latest, and v1.37 links to `v1-37.docs.kubernetes.io`
- [ ] [Supported doc versions](https://kubernetes.io/docs/home/supported-doc-versions/) lists v1.38
- [ ] [API reference](https://kubernetes.io/docs/reference/) opens without errors
- [ ] A few new 1.38 pages load (e.g. [Dynamic Containers](https://kubernetes.io/docs/concepts/workloads/pods/dynamic-containers/), [EvictionRequest API](https://kubernetes.io/docs/concepts/scheduling-eviction/evictionrequest-api/))
- [ ] Click around the nav for a few minutes; note anything broken

## Channel updates

Post in **#release-docs**, not only the private group:

Every Slack message tags the team: put `cc: @Destiny Erhabor @subhasmita @Yashasvi Misra @anshuman @Chielo` on the line before "Thank you!".

- **Wed 9:** rc.0 notes in review, rc.1 notes next, final notes + freeze dates
- **Fri 11:** pre-release PRs open (sunset, `schedule.yaml`, patch fix), freeze time confirmed
- **Mon 14:** final notes merged, freeze heads-up (also #sig-docs)
- **Tue 15:** freeze announcement (also #sig-docs, #sig-release, #kubernetes-contributors)
- **Wed 16:** release complete, unfreeze (same four channels), thanks
- **After:** reference-docs progress until all PRs merge

## What changed from the original plan

- **Reference docs are generated after the release, not before.** The real run uses
  `K8S_RELEASE=1.38.0` from the final tag, with website PRs against `main`. This matches v1.35
  (#53693, #53749–#53757 merged 19–24 Dec 2025) and v1.37 (#57202–#57209 merged 28 Aug–2 Sep).
  The earlier plan said "from rc.0, into `dev-1.38`, merged by 14 Dec"; follow this page instead.
- **The release-generation guide shows the wrong version after release day.** Its examples use
  `{{< skew currentVersionAddMinor 1 >}}`, which renders 1.38 today and 1.39 once `main` is v1.38.
  Tell the team to use 1.38 everywhere.
- **Ownership.** The sunset PRs were lead-only in the original plan; they're delegated to @ChieloChi. @Caesarsage took the
  final release notes from the shadows; the rc.1 notes were folded into the final PR to save time.

### For the retro / handbook

- Handbook "Generated docs readiness" (late steps) implies reference docs are ready before release;
  practice is after. Reword it, and add "after the release, target `main`" to the
  [release-generation guide](https://kubernetes.io/docs/contribute/generate-ref-docs/release-generation/).
- `release_phases.md` says _any_ outstanding docs PR after the freeze needs an exception, which
  catches follow-ups for KEPs whose docs are complete (#59986). Worth clarifying.
