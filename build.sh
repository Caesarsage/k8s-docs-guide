#!/usr/bin/env bash
# Builds the site. Needs pandoc 3.8+ and python3. Re-run after editing any .md page or build/nav.html.
#
#   index.md                  -> index.html                  (home)
#   guide/*.md                -> guide/*.html                (release-agnostic guide)
#   releases/<v>/*.md         -> releases/<v>/*.html         (one folder per release)
#   releases/<v>/index.html, slides.html are hand-written; their nav is refreshed from build/nav.html.
#   releases/<v>/handover.html is hand-written and has no site nav.
set -euo pipefail

cd "$(dirname "$0")"

# Release plans: releases/<v>/release.yaml + tasks.yaml -> releases/<v>/<plan_file>.
# GEN_FLAGS="--discover" adds GitHub facts; the workflow also passes --write-issue.
if compgen -G "releases/*/release.yaml" >/dev/null; then
  py=python3
  [ -x .venv/bin/python ] && py=.venv/bin/python
  # shellcheck disable=SC2086
  "$py" -m gen render ${GEN_FLAGS:-}
  "$py" -m gen form-data
fi

render() { # <md> <root> <eyebrow>
  local md=$1 root=$2 eyebrow=$3
  local out="${md%.md}.html"
  pandoc "$md" \
    --from gfm --to html5 --standalone \
    --template build/template.html \
    --lua-filter build/filter.lua \
    --syntax-highlighting=none \
    --variable "root=$root" \
    --variable "eyebrow=$eyebrow" \
    --output "$out"
  echo "$out"
}

render index.md "./" "Kubernetes Release Team · Docs"

for md in guide/*.md; do
  render "$md" "../" "Guide"
done

for dir in releases/*/; do
  version=$(basename "$dir")
  for md in "$dir"*.md; do
    [ -e "$md" ] || continue
    render "$md" "../../" "$version · Release"
  done

  # Hand-written pages: replace everything between <!-- nav --> and <!-- /nav -->.
  for html in "$dir"index.html "$dir"slides.html; do
    [ -e "$html" ] || continue
    python3 - "$html" <<'PY'
import re, sys
path = sys.argv[1]
nav = open("build/nav.html").read().replace("$root$", "../../")
page = open(path).read()
new = re.sub(r"<!-- nav -->.*?<!-- /nav -->", "<!-- nav -->\n" + nav + "<!-- /nav -->", page, flags=re.S)
if new == page and "<!-- nav -->" not in page:
    sys.exit(f"{path}: missing <!-- nav --> markers")
open(path, "w").write(new)
print(path)
PY
  done
done
