#!/usr/bin/env bash
# Apply the patch series onto a ruff checkout at the SHA pinned in BASE.
# usage: ty-patches/apply.sh <path-to-ruff-checkout>
# On conflict, `git am` stops; fix, `git am --continue`, then re-run
# `git format-patch` into this directory and update BASE.
set -euo pipefail
here="$(cd "$(dirname "$0")" && pwd)"
ruff="${1:?usage: apply.sh <ruff checkout>}"
. "$here/BASE"
git -C "$ruff" checkout -q "$ruff_sha"
git -C "$ruff" switch -q -C immut-patches
git -C "$ruff" am --3way "$here"/*.patch
