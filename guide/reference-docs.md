# Reference documentation generation

Six reference sets, three generators, nine pull requests: three to
`kubernetes-sigs/reference-docs` and six to `kubernetes/website`. It is the last large task of the
cycle, and the one most likely to depend on a single person.

**The authoritative process is the published page**, [Generating Reference Documentation for a
Release](https://kubernetes.io/docs/contribute/generate-ref-docs/release-generation/). Every
command lives there. **This page does not repeat it.** It adds what that page doesn't carry: when in
the cycle, who does which set, what to rehearse, and the problems that only show up on a real
machine.

That page writes its examples as "current version + 1". After release day they show N+1: use N, the
release that just shipped, everywhere.

---

## 1. When

The reference docs are generated **after the release**, from the final `vN.0` tag, with the website
PRs against `main`. v1.35, v1.37 and v1.38 all did it this way.

Everything else in the cycle is a deadline you can chase people about. This is a build that waits
on artifacts:

| Needs | Available | Blocks |
|---|---|---|
| The `vN.0` tag in `kubernetes/kubernetes` | At the cut on release day | Everything |
| The `k8s.io/*` staging modules at `v0.N.0` | A few hours after the tag | `gen-compdocs`, `genref` |

The module lag surprises people: `go get k8s.io/kubernetes@vN.0` succeeds while `k8s.io/api@v0.N.0`
still returns 404. Check before you debug:

```shell
K8S_RELEASE=1.38.0   # the release that just shipped
git ls-remote --tags https://github.com/kubernetes/api.git "v0.${K8S_RELEASE#*.}"
```

An empty result means wait. The two Kubernetes API sets read only the OpenAPI spec, so they can
start as soon as the tag exists.

| When | Step |
|---|---|
| Release day, after the cut | Prepare the OpenAPI spec. Start the two API sets. |
| A few hours later | Module tags appear. Start the component and configuration API sets. |
| R+1 to R+2 | All nine PRs open. Each website PR is on hold behind its reference-docs PR. |
| When a reference-docs PR merges | Lift the hold on its website PRs. |

In v1.38 all nine PRs merged within two days of the release.

### Rehearse before Code Freeze

Do one throwaway run from the latest pre-release tag while there is still slack. Nothing is merged.
The point is to hit every problem a month early:

- [ ] Everyone who will generate a set gets their local setup working (section 3)
- [ ] `make createversiondirs` for the new version
- [ ] The OpenAPI spec is prepared and `hack/verify-enum-swagger.sh` passes
- [ ] Each person builds their set once and previews it
- [ ] `genref/config.yaml` is checked for new configuration API versions (section 4)
- [ ] Note how long each build takes

---

## 2. Who

The split follows the generators.

| Generator | Sets | Website PRs | reference-docs PR |
|---|---|---|---|
| `gen-apidocs` | Kubernetes API (HTML) · Kubernetes API (Markdown) | 2 | 1: `gen-apidocs/config/vN_M/`, the config and the OpenAPI spec |
| `gen-compdocs` | Components · kubectl · kubeadm | 3 | 1: `gen-compdocs/go.mod` and `go.sum` |
| `genref` | Configuration APIs | 1 | 1: `genref/go.mod`, `config.yaml` and `output/md/` |

- **`gen-apidocs` goes first.** It needs only the OpenAPI spec, so its owner works through the
  module lag. One generator run gives both website PRs.
- **`gen-compdocs` has the most PRs and the least judgement.** Each `copycomp-*` target rebuilds
  every component page, which takes several minutes. Run `make copycomp` once, then split the
  result across three branches.
- **`genref` needs a judgement call** (section 4). Give it to the Lead or a returning shadow: it is
  the only step where a wrong answer silently drops a whole page.

Give each set an owner and a reviewer from the team. The goal is that each owner runs their
generator end to end without the Lead driving it.

---

## 3. Local setup

**Three clones and three variables.** The Makefile finds the Kubernetes and website clones through
`K8S_ROOT` and `K8S_WEBROOT`, and needs `K8S_RELEASE`:

```shell
export K8S_ROOT=~/src/k8s.io/kubernetes
export K8S_WEBROOT=~/src/k8s.io/website
export K8S_RELEASE=1.38.0
```

**Check out the release tag in `K8S_ROOT`.** A checkout that doesn't match the release gives output
that builds and is quietly wrong.

**Bump the Go modules with `make update-mod`.** It replaces the page's manual `go get` steps and
bumps `gen-compdocs` and `genref` together. When two people split those sets, each keeps only their
own generator's `go.mod` and `go.sum`:

```shell
make update-mod
git checkout -- genref/go.mod genref/go.sum               # the gen-compdocs owner
git checkout -- gen-compdocs/go.mod gen-compdocs/go.sum   # the genref owner
```

**Tooling for `updateapispec-enums-from-source`:** `jq`, `curl`, `openssl`, network access, and free
TCP ports **2379** (etcd) and **8050** (a temporary API server). Override them with `ETCD_PORT` and
`API_PORT`. It downloads etcd and builds `kube-apiserver`, so the first run takes several minutes.
To keep its temporary checkout for debugging: `KEEP_TMP=1 make updateapispec-enums-from-source`.

**Preview with one language.** `make container-serve` in the website repo builds every language
into a tmpfs inside the container and fails with `no space left on device`. It isn't your disk:

```shell
make container-serve segments=en
```

**Run the page's shell snippets under `bash`.** In `zsh`, `read -r pkg path` overwrites `PATH`
(`path` is tied to it), and unquoted variables don't word-split, so a `for m in $mods` loop runs
once.

**Work in a git worktree** of your reference-docs clone when you test someone else's PR, so your
own working tree stays untouched.

---

## 4. The one step that isn't automated

The API surface is detected automatically: the build targets pass `--auto-detect`, so `gen-apidocs`
reads API groups and resources from the OpenAPI spec. New resources appear without anyone touching
the config.

**`genref` is different.** It generates one page per entry in `genref/config.yaml`, and each entry
names a Go package and a version path by hand:

```yaml
  - name: kubelet-config
    title: Kubelet Configuration (v1)
    package: k8s.io/kubelet
    path: config/v1
```

If a component starts serving a new configuration API version and nobody adds the entry, **that
page doesn't exist** and nothing fails. v1.38 needed a new `kuberc (v1)` entry and a new package in
two existing entries' `includes`.

The page has a shell loop that compares every `config.yaml` entry with the version directories in
the source. Run it at the rehearsal and again for the real run:

```shell
cd <rdocs-base>/genref && go mod download
bash   # the loop uses `read -r pkg path`, which breaks zsh
# ...the loop from the page's "Check for new API versions" section
```

Every line it prints is a candidate, not a gap. Several older versions are left out on purpose, and
the comments in `config.yaml` say why. Add an entry when a component serves a version that readers
configure; keep an older entry while the component still serves it.

The same file holds the link target for the Kubernetes API reference (`kubernetes-api/vN.M/`).
Update it to the new release too. After regenerating, confirm no page disappeared compared with the
last release.

---

## 5. When the output looks wrong

People find rendering bugs and assume the generator is at fault. Usually it isn't. Check in this
order:

1. **Search the OpenAPI spec for the broken text**, in `gen-apidocs/config/vN_M/swagger.json`. If
   it is already there, the bug is upstream in `kubernetes/kubernetes` and nothing downstream can
   fix it correctly.
2. If the spec is clean, look at the generator: `markdown.go`, `resource.tmpl`, the escape function.
3. If both look right, it is the Hugo template or Docsy.

Known bugs, so nobody investigates them again:

| Symptom | Cause | Where the fix belongs |
|---|---|---|
| A literal `*` in prose instead of a bullet list: *"X binds together: * a * b * c"* | `fmtRawDoc` in `apimachinery/pkg/runtime/swagger_doc_generator.go` joins multi-line Go doc comments with a space, dropping the newlines | **Upstream in k/k.** Don't re-inject newlines downstream: there are too many false positives (emphasis, globs, multiplication). |
| A resource name appears twice: an `<h1>` from the front matter and an `<h2>` from the body | `gen-apidocs/generators/templates/resource.tmpl` always emits `## {{.Title}}` for the root section, and Docsy already renders the title | **In reference-docs.** Emit only the anchor for the first section; sub-sections keep `##`. |
| kubeadm pages gain flags that aren't kubeadm's, such as `--storage-driver-*` | `gen-compdocs` builds every component into one binary, so the process-wide Go flag set holds cadvisor's flags from the kubelet import | **In reference-docs**, fixed in v1.38 ([#482](https://github.com/kubernetes-sigs/reference-docs/pull/482)): only `--v` and `--vmodule` are added. If a kubeadm page gains an unfamiliar flag, look there first. |
| Examples in a configuration API page render as a list | The Go comment in the source package isn't formatted as a code block | **Upstream**, in the package's `types.go`. |

**Never hand-edit a generated page.** The next release overwrites it. Fix it upstream in k/k, or in
the generator.

---

## 6. Three backends, none deprecated

The Makefile has `api`, `apimd` and `apimd-hugo`. None of them is legacy:

- **`html`** (`make api`, `make copyapi`) builds the single-page API reference published at
  `kubernetes.io/docs/reference/generated/kubernetes-api/vN.M/`.
- **`markdown`** (`make apimd`, `make copyapimd`) builds the Hugo pages under
  `content/en/docs/reference/kubernetes-api/`.
- **`hugo-md`** (`make apimd-hugo`) is an opt-in variant whose tables carry classes for the
  website's render hooks. It is part of a separate rollout, **not** part of release generation.

For a release: `copyapi` and `copyapimd` only.

---

## 7. Pull requests

Every website PR says how the output was produced, so a reviewer can reproduce it:

```text
Regenerated the kubectl reference for v1.38.0.

- Generated with `make copycomp-kubectl` from kubernetes-sigs/reference-docs at commit <commit>
- Generator changes: kubernetes-sigs/reference-docs#<pull request>
- Generated files only, with no hand edits
```

- **Titles** come from the table at the end of the page, for example "Update the kubeadm reference
  for v1.38".
- **Hold** each website PR until its reference-docs PR merges. Put `/hold` in a comment: Prow
  doesn't pick it up from a description edited after the PR is created.
- **For the two API sets**, say how the OpenAPI spec was produced: generated from source with
  `OpenAPIEnums=true`, or copied from a clone. The output doesn't reveal which, and it decides
  whether enum values are present.
- **Check the enums landed.** Open a resource such as Pod in the preview and search for
  `Possible enum values`. If it is missing, the whole API reference is missing every enumerated
  field's allowed values.

---

## 8. What "done" means

- [ ] Rehearsal finished before Code Freeze, with what broke written down
- [ ] `genref/config.yaml` checked for new configuration API versions
- [ ] New `vN_M` config directory created; OpenAPI spec prepared; `hack/verify-enum-swagger.sh` passes
- [ ] Three reference-docs PRs and six website PRs against `main`, each website PR held behind its generator PR
- [ ] `Possible enum values` present in the HTML API reference
- [ ] No configuration API page disappeared compared with the last release
- [ ] All nine merged
- [ ] **Each owner ran their generator end to end without the Lead driving it**

That last box is the reason for splitting the work. Reference generation has been a single-person
dependency for several cycles; when two or three people can run it unaided, it stops being one.
