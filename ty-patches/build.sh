#!/usr/bin/env bash
# Build the patched `ty` and install it where `mut_check._ty` looks for it by default.
# usage: ty-patches/build.sh [path-to-ruff-checkout]
# Without a checkout, fetches ruff at the SHA pinned in BASE into <repo>/.ty-fork/ruff.
# Applies the series (see apply.sh), builds `ty` in release mode, copies it to <repo>/.ty-fork/ty
# with a ty.stamp hash of BASE and the patches.
set -euo pipefail
here="$(cd "$(dirname "$0")" && pwd)"
. "$here/BASE"
ruff="${1:-$here/../.ty-fork/ruff}"
if [ ! -e "$ruff/.git" ]; then
    git init -q "$ruff"
    git -C "$ruff" remote add origin https://github.com/astral-sh/ruff.git
    git -C "$ruff" fetch -q --depth 1 origin "$ruff_sha"
fi
"$here/apply.sh" "$ruff"
cargo build --release --manifest-path "$ruff/Cargo.toml" -p ty
mkdir -p "$here/../.ty-fork"
cp "$ruff/target/release/ty" "$here/../.ty-fork/ty"
# Records which patches built the binary, so `mut_check._ty` can tell when it is stale.
cat "$here/BASE" "$here"/*.patch | sha256sum | cut -d' ' -f1 > "$here/../.ty-fork/ty.stamp"
