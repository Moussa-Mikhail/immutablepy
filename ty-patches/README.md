# ty patch series

Patches against `astral-sh/ruff` (where `ty` lives), applied in order with
`git am --3way`. `BASE` pins the ty release and the ruff commit it was cut from
(the ruff SHA is the `ruff` submodule pointer at that tag of `astral-sh/ty`).

Rules, so rebases stay cheap (see docs/decisions.md, "Forking `ty`"):

- New logic goes in new files; hooks into existing code stay a few lines.
- Every patch ships mdtests in ty's own format.
- Generic fixes (not specific to `Mut`) are kept in their own patches so they
  can be upstreamed and dropped.

Bumping: take the new ty tag, read its ruff SHA, update `BASE`, run
`apply.sh`, resolve conflicts, run `cargo test -p ty_python_semantic --test
mdtest` plus `./check.sh`, then regenerate the series with `git format-patch`.

| Patch | Kind | Upstream |
|---|---|---|
| 0001 intersection writes require every declaring element | generic | not yet filed |
