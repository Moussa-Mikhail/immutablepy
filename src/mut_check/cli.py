"""
Command-line entry point for the `immut` script.

Uses an explicit `check` subcommand, matching `ruff check`/`ty check`, since CLAUDE.md already
commits to a second, fundamentally different mode later (driving the bundled `ty` as a language
server instead of one-shot invocation) -- the same relationship as `ty check` vs `ty server`.

`check` runs the patched `ty` on the paths and passes its output and exit status through, so
`immut check` looks exactly like `ty check` (color, `All checks passed!`, the `Found N diagnostics`
trailer).

`--untyped=strict` enables the fork's `reassignment-in-untyped-scope` rule so that scopes
declaring no `Mut` are checked too; `permissive` and `ignored` disable it. Without the flag the
project's `[tool.ty.rules]` decides, and the rule is off by default.
"""

import subprocess
import sys

from mut_check import UntypedMode, _ty

_USAGE = "usage: immut check [--untyped=strict|permissive|ignored] <path> [<path> ...]"

_UNTYPED_MODES: frozenset[UntypedMode] = frozenset({"strict", "permissive", "ignored"})


def _parse_untyped_mode(value: str) -> UntypedMode | None:
    if value in _UNTYPED_MODES:
        return value
    return None


def main() -> int:
    """Dispatch the `immut` subcommand given on the command line."""
    match sys.argv[1:]:
        case ["check", *rest] if rest:
            flags = [arg for arg in rest if arg.startswith("--untyped=")]
            paths = [arg for arg in rest if not arg.startswith("--untyped=")]
            untyped = _parse_untyped_mode(flags[-1].removeprefix("--untyped=")) if flags else None
            if (flags and untyped is None) or not paths:
                sys.stderr.write(_USAGE + "\n")
                return 2

            try:
                argv = _ty.command(paths, check_untyped_scopes=None if untyped is None else untyped == "strict")
            except FileNotFoundError as error:
                sys.stderr.write(f"error: {error}\n")
                return 2
            return subprocess.run(argv, check=False).returncode  # noqa: S603 # fixed argv, no shell
        case _:
            sys.stderr.write(_USAGE + "\n")
            return 2


if __name__ == "__main__":
    sys.exit(main())
