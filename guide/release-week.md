# Release week and release day

Everything the Docs subteam does from the week before the release until the day after, as reusable
steps. The [Docs handbook](https://github.com/kubernetes/sig-release/blob/master/release-team/role-handbooks/docs/Release-Timeline.md)
is the source of truth; this page adds the details and the traps that past cycles hit.

On this page, **N** is the release being shipped (for example 1.38) and **N-1** is the release
currently on `kubernetes.io` (1.37). For a worked example with every number filled in, see the
[v1.38 release-week plan](../releases/v1.38/plan.md).

## The week at a glance

| When | What |
|---|---|
| R−7 days (rc.1) | Final release notes in review; open every release-day PR, on hold |
| R−2 (Mon, AoE) | **Final release notes merged.** Later than this and `k/k` ships a stale CHANGELOG |
| R−1 (day before) | Write access, **website freeze**, `release-N-1` branch, Netlify, final branch syncs |
| R (release day) | Integration merge, site check, release blog, unfreeze, close milestone (~4 hours) |
| R+1 onwards | `dev-N+1`, clean-up, **reference docs**, retro |

Get the **exact release cut time** from the Branch Manager early. The freeze is 24 hours before it,
and every release-day step waits for it.

## Before the release

### Final release notes (lead)

Covered in [Release notes: step by step](release-notes-walkthrough.md) and
[how it works](release-notes.md). The final PR needs SIG review: post the handbook template in
`#chairs-and-techleads`, and have `lgtm` + `approved` at least a day before it must merge.

### The four `hugo.toml` sunset PRs

Each archived docs site (`v1-xx.docs.kubernetes.io`) builds from its own `release-1.xx` branch with its
own `hugo.toml`. When N ships, the archives for **N-1, N-2, N-3 and N-4** must say "vN is latest" and
list the new version set. One PR per branch, all **on hold until release day**.

In every one of the four:

- `latest = "vN"`
- `githubbranch` under `version` → that branch's latest patch tag
- The `[[params.versions]]` list becomes: vN (`githubbranch = "vN.0"`, `docsbranch = "main"`,
  `url = "https://kubernetes.io"`), then N-1 to N-4 with their latest patch and their **versioned URL**
  (`https://v1-xx.docs.kubernetes.io`). N-5 drops off.

The N-1 PR has extra changes, because its branch doesn't exist yet and `main` still looks like the
live site:

- `baseURL = "https://v1-<N-1>.docs.kubernetes.io/"`
- `githubbranch` = latest N-1 patch, `docsbranch = "release-1.<N-1>"`, `deprecated = true`
- Open it against `main`, then retarget it to `release-1.<N-1>` once that branch is created (R−1).
  Opening it on release day directly against the new branch also works.

Find the latest patch tags:

```shell
gh api repos/kubernetes/kubernetes/git/matching-refs/tags/v1.37. --jq '.[].ref'
```

Description, as past cycles used it:

```
This PR updates the hugo.toml for v1.36 ahead of the v1.38 release.

/hold for v1.38 release day
```

> **Trap from v1.37:** the newly archived entry kept `url = "https://kubernetes.io"`
> ([#57188](https://github.com/kubernetes/website/pull/57188)). Always use the versioned URL for
> anything that isn't vN.

### Patch versions on `dev-N`

The integration PR carries `dev-N`'s own `hugo.toml`. Its version list is usually right, but the
patch numbers go stale during the cycle. One small PR to `dev-N` that updates only the `githubbranch`
values in `[[params.versions]]`.

> **Trap from v1.37:** this PR was opened and closed without being redone
> ([#57055](https://github.com/kubernetes/website/pull/57055)), so the live dropdown kept pointing at
> old patches.

### `schedule.yaml`

Adds vN to [kubernetes.io/releases](https://kubernetes.io/releases/). File:
`data/releases/schedule.yaml`, PR to `dev-N`, merged on release day.

1. Sync `main` into `dev-N` first. Release Managers update this file on `main` after every patch
   release, so an old base conflicts.
2. Write the entry by hand. `schedule-builder` (named in the file header) doesn't add a new release.
3. Add it as the **first** entry under `schedules:`:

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

| Field | Rule |
|---|---|
| `targetDate` | Patch releases land on the **2nd Tuesday** of the month (the handbook says Wednesday; the file says Tuesday) |
| `cherryPickDeadline` | The Friday before `targetDate` |
| `endOfLifeDate` | The 28th, 14 months after the release month |
| `maintenanceModeStartDate` | 2 months before EOL |

4. Tag `@kubernetes/release-managers` to confirm the dates. A Release Manager `/lgtm` is required,
   and holiday months often move.

Example: [#57050](https://github.com/kubernetes/website/pull/57050) (v1.37).

### Messages to send

**kubeadm**, in [#sig-cluster-lifecycle](https://kubernetes.slack.com/messages/sig-cluster-lifecycle/):

```
Hi #sig-cluster-lifecycle :wave: v1.38 Release Docs team here. Can someone confirm that all kubeadm documentation (upgrade guides, installation docs, changes) is in place for the v1.38 release on Wednesday 16 December?

cc: <the Release Docs team, by Slack handle>
Thank you!
```

**Localization teams**, on the localization discussion opened at the start of the cycle:

```
Hello localization team leads! :wave:

No action needed from you, but a heads-up: the kubernetes/website repo will be frozen from Tuesday 15 December for the v1.38 release on Wednesday 16 December. Branches main and dev-1.38 are up to date.

Let me know if I can help with anything. Thanks!
```

**SIG Docs**, in `#sig-docs`: ask for a release-day point of contact (a chair who can create the
release branch, set up Netlify and help publish the blog).

### Clear the milestone

List what's still open and decide what moves out. Blogs target `main` and don't count.

```shell
gh pr list -R kubernetes/website --search 'milestone:1.38' --state open
gh pr list -R kubernetes/website --base dev-1.38 --state open
```

## The day before (R−1)

Order matters.

1. `kubernetes/org` PR adding the lead to `website-maintainers`; a SIG Docs chair approves. Then
   `git remote set-url --push upstream no_push`.
2. **Freeze `k/website`:** file an issue with the `tide/merge-blocker` label (use the Labels gear icon,
   not a `/tide` command). Announce it in `#release-docs`, `#sig-docs`, `#sig-release` and
   `#kubernetes-contributors`.
3. Check no stale `release-1.<N-1>` branch exists, then create it from `main` (needs write access).
4. A chair creates the Netlify site for `release-1.<N-1>` at `v1-<N-1>.docs.kubernetes.io`.
5. Merge `main` into `dev-N` and into `release-1.<N-1>`, both with **Create a merge commit**.
   **Record the last commit hash of `release-1.<N-1>`.**
6. Retarget the N-1 sunset PR to `release-1.<N-1>`.
7. `lgtm` + `approved` on the integration PR, the release blog, the sunset PRs and `schedule.yaml`.

## Release day (R)

Coordinate the timing of each step with the Branch Manager, the SIG Docs chair and the Release Lead.
Don't start until the release is cut.

1. Merge the integration PR (`dev-N` → `main`) with **Create a merge commit**. **Don't delete
   `dev-N`** when GitHub offers. **Record the merge commit hash.**
2. Watch the [Netlify build](https://app.netlify.com/sites/kubernetes-io-main-staging/deploys), then
   check the live site:
   - [ ] Version dropdown shows vN as latest; vN-1 links to its archive site
   - [ ] [Supported doc versions](https://kubernetes.io/docs/home/supported-doc-versions/) lists vN
   - [ ] [API reference](https://kubernetes.io/docs/reference/) opens
   - [ ] A few new feature pages load; click around the nav
3. Merge the release blog (merge commit) and send the link to the release team.
4. Merge `schedule.yaml`; post `/hold cancel` on the four sunset PRs.
5. **Unfreeze:** remove `tide/merge-blocker`, close the issue, announce in the same four channels.
6. **Close** (never delete) the vN milestone.
7. Tag `snapshot-final-v<N-1>` (the hash from R−1) and `snapshot-initial-vN` (the merge hash), push,
   and draft the GitHub release. This can wait a day.

## After the release

- Create `dev-N+1`, update the prow milestone applier, create the N+1 milestone, point Netlify's
  vnext site at `dev-N+1`, update Slack.
- Remove the lead's temporary `website-maintainers` access.
- **Reference docs:** generated from the final `vN.0` tag, with website PRs against `main`. See
  [Reference docs](reference-docs.md) and the
  [release-generation guide](https://kubernetes.io/docs/contribute/generate-ref-docs/release-generation/).
  That guide's examples are written as "current version + 1", so after release day they show N+1:
  use N everywhere.
- **Late release notes fixes:** if a release notes PR merged after the cut, make the same change by
  hand in `CHANGELOG/CHANGELOG-N.md` in `kubernetes/kubernetes`. A Release Manager approves it.
- **Shadow evaluations:** fill in the form the Release Lead sends, one entry per shadow.
- **Nominate the next lead:** confirm with the nominee, then comment on the "Assemble Kubernetes
  vN+1 Release Team" issue in `kubernetes/sig-release` once the Release Lead has posted theirs.
- Retro with SIG Docs, handbook updates, transition call with the next lead.

## Keep people informed

Post progress in **#release-docs**, not only in the team's private group:

Every Slack message, whoever posts it, tags the whole Release Docs team with a `cc:` line just
before "Thank you!", so the team sees replies and anyone can follow up.

| When | Post |
|---|---|
| Start of release week | Release notes status, final notes and freeze dates |
| Pre-release PRs open | Sunset, `schedule.yaml` and patch-version PRs; freeze time confirmed |
| R−2 | Final notes merged; freeze heads-up (also `#sig-docs`) |
| R−1 | Freeze announcement (four channels) |
| R | Release complete, unfreeze (four channels), thanks |
| After | Reference-docs progress until every PR merges |
