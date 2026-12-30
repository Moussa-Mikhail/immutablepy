# ty patch series

Patches against `astral-sh/ruff` (where `ty` lives), applied in order with
`git am --3way`. `BASE` pins the ty release and the ruff commit it was cut from (the ruff SHA is the `ruff` submodule
pointer at that tag of `astral-sh/ty`).

Rules, so rebases stay cheap (see docs/decisions.md, "Forking `ty`"):

- New logic goes in new files; hooks into existing code stay a few lines.
- Every patch ships mdtests in ty's own format.
- Generic fixes (not specific to `Mut`) are kept in their own patches so they
  can be upstreamed and dropped.

Bumping: take the new ty tag, read its ruff SHA, update `BASE`, run
`apply.sh`, resolve conflicts, run `cargo test -p ty_python_semantic --test
mdtest` plus `./check.sh`, then regenerate the series with `git format-patch`.

For editing the fork with rust-analyzer from the repo root, `shim.sh <ruff checkout>` generates a
machine-local, git-ignored `Cargo.toml` that loads only `ty` and its dependencies. Its `Cargo.lock` is a
copy of the checkout's, so it needs refreshing when that changes. Git hooks in the checkout
(`post-checkout`, `post-merge`, `post-rewrite`, each running `shim.sh`) can do that after a checkout,
merge or rebase; they aren't versioned, so install them per machine. Otherwise, or after a
`Cargo.lock` change made without git (`cargo update`), run it by hand.

| Patch | Kind | Upstream |
|---|---|---|
| 0001 attribute writes require a `Mut` owner | immutablepy-specific | not applicable |
| 0002 `__init__`/`__post_init__` receive an implicitly `Mut` `self` | immutablepy-specific | not applicable |
| 0003 writes through a `Mut` owner are checked as for a plain owner | immutablepy-specific | not applicable |
| 0004 immutable values and `for`/`with` targets satisfy `Mut` positions | immutablepy-specific | not applicable |
| 0005 fresh values are typed `Mut` where `Mut` is requested | immutablepy-specific | not applicable |
| 0006 reassigning a name that already holds a value requires `Mut` | immutablepy-specific | not applicable |
| 0007 opt-in `reassignment-in-untyped-scope` rule for scopes with no `Mut` | immutablepy-specific | not applicable |
| 0008 `xs[i] = v` calls `__setitem__` on the whole `Mut` receiver | bug fix; drop when upstream fixes subscript assignment on intersections | astral-sh/ty issue 4752 and astral-sh/ruff PR 29476, both open |
| 0009 shared `MutMarker` predicates and a `with_mut_marker` helper | immutablepy-specific cleanup | not applicable |
| 0010 `for`/`with` targets are never reassignments | immutablepy-specific | not applicable |
| 0011 port to the ty 1.5.0 internals (type context, `use_def_map`, constraint builder) | immutablepy-specific | not applicable |
| 0012 attributes of a `Mut` owner are `Mut`; `MutMarker` is never disjoint from another type | immutablepy-specific | not applicable |

Rejected upstream, don't re-add: requiring every declaring element of an intersection to accept an
attribute write (astral-sh/ruff#29804, astral-sh/ty#4862). `A & B <: A` must accept writes valid for
`A` alone; owner capability is a separate question, handled by 0001.
