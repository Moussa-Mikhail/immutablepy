"""
Invoke the bundled `ty` binary and parse its output into `Diagnostic`s.

Uses `ty`'s default (human-oriented) rendering, not a machine-readable
`--output-format`, so that a diagnostic's `Diagnostic.text` is exactly what
`ty check` itself would print -- `immut check`'s output should look like
`ty check`'s. Diagnostics are separated by blank lines; each starts with a
`severity[code]: message` header and has its primary location on the next
`--> file:line:col` line.

Invoked with `--color=always` unconditionally: `ty`'s own `--color=auto`
decides based on whether *its* stdout is a terminal, but that's always
false here since it's captured through a pipe -- forcing color is the only
way `Diagnostic.text` ever carries it, so it can be preserved and later
shown (or stripped, per `_ansi.strip_ansi`) by whoever actually writes to
the real terminal (`cli.py`). Parsing below matches against a stripped copy
of each line, per `_ansi`'s docstring -- `ty`'s color codes land inside the
literal text `_HEADER`/`_LOCATION` match against (e.g. between `]` and `:`
on the header line), not just around it.

This is the only module that knows the result comes from `ty` at all.
"""

import os
import re
import subprocess
import sys
from pathlib import Path

from immutablepy import Mut
from mut_check._ansi import strip_ansi
from mut_check._diagnostics import Diagnostic

_TY_PROJECT_DIR = Path(__file__).resolve().parent / "_ty_project"
_REPO_ROOT = Path(__file__).resolve().parents[2]
_FORK_BINARY = _REPO_ROOT / ".ty-fork" / "ty"
_BUILD_SCRIPT = _REPO_ROOT / "ty-patches" / "build.sh"

_HEADER = re.compile(r"^(error|warning|info)\[([a-z0-9-]+)\]:")
_LOCATION = re.compile(r"^\s*--> (?P<file>.+):(?P<line>\d+):(?P<col>\d+)$")


def _parse(stdout: str) -> Mut[list[Diagnostic]]:
    diagnostics: Mut[list[Diagnostic]] = []
    for block in stdout.split("\n\n"):
        lines = block.splitlines()
        if not lines:
            continue
        header = _HEADER.match(strip_ansi(lines[0]))
        if not header:
            continue
        for line_text in lines[1:]:
            location = _LOCATION.match(strip_ansi(line_text))
            if location:
                diagnostics.append(
                    Diagnostic(
                        severity=header.group(1),
                        code=header.group(2),
                        file=Path(location["file"]),
                        line=int(location["line"]),
                        col=int(location["col"]),
                        text=block,
                    ),
                )
                break
    return diagnostics


def _build_fork() -> None:
    """Build the patched `ty` from a source checkout, streaming progress to stderr."""
    sys.stderr.write("patched ty not found; building it (first run fetches ruff and compiles, several minutes)\n")
    result = subprocess.run(["bash", str(_BUILD_SCRIPT)], stdout=sys.stderr, check=False)  # noqa: S603, S607 # fixed argv
    if result.returncode != 0:
        msg = f"building the patched ty failed (exit {result.returncode}); see the output above"
        raise FileNotFoundError(msg)


def _launcher() -> list[str]:
    """
    Pick the patched `ty`: `IMMUT_TY`, else `ty-patches/build.sh`'s output, building it if absent.

    There is no fallback to stock `ty`: it lacks the fork's rules (e.g. `mutability-required`),
    so it would silently accept code the patched build rejects.
    """
    override = os.environ.get("IMMUT_TY")
    if override is not None:
        return [override]
    if not _FORK_BINARY.is_file() and _BUILD_SCRIPT.is_file():
        _build_fork()
    if _FORK_BINARY.is_file():
        return [str(_FORK_BINARY)]
    msg = f"patched ty not found at {_FORK_BINARY}; build it with ty-patches/build.sh or set IMMUT_TY"
    raise FileNotFoundError(msg)


def run(*paths: str | Path) -> Mut[list[Diagnostic]]:
    """Run the private, intersection-based check against `paths`."""
    launcher = _launcher()
    result = subprocess.run(  # noqa: S603 # fixed argv, no shell, `paths` are just file arguments
        [
            *launcher,
            "check",
            "--project",
            str(_TY_PROJECT_DIR),
            "--color=always",
            *(str(p) for p in paths),
        ],
        capture_output=True,
        text=True,
        check=False,
    )
    return _parse(result.stdout)
