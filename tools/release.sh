#!/bin/sh
# SPDX-License-Identifier: GPL-3.0-only
# A release of Christmas mode: tags the current commit xmas-YYYY-MM-DD-SHA (today, the commit's short SHA) with a note,
# and pushes main and the tag. The workflow (.github/workflows/rainbow.yml) then builds both packages, makes the GitHub
# release with them and both manuals, and the site's installers serve it.
#   tools/release.sh "What is new"
set -e
[ -n "$1" ] || { echo "usage: tools/release.sh \"what is new\""; exit 1; }
[ -z "$(git status --porcelain --untracked-files=no)" ] || { echo "release: commit first (the tree has changes)"; exit 1; }
[ "$(git rev-parse --abbrev-ref HEAD)" = main ] || { echo "release: on main only"; exit 1; }
tag="xmas-$(date +%Y-%m-%d)-$(git rev-parse --short=7 HEAD)"
git tag -a "$tag" -m "Christmas mode $(date +%Y-%m-%d)

$1"
git push origin main "$tag"
echo "release: $tag pushed; the workflow makes the release"
