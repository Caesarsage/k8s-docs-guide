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
| `assets/` | Shared nav styles and the light/dark toggle |

## Build

Needs pandoc 3.8+ and python3.

```shell
./build.sh
python3 -m http.server   # then open http://localhost:8000/
```

Edit the `.md` files and `build/nav.html`, not the generated `.html`. The hand-written pages in
`releases/<version>/` keep their own content; `build.sh` only refreshes their nav.
