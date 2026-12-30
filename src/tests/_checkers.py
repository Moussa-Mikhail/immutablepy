"""Shared helper for running real type checkers against a fixture file."""

import re
import sys
from collections.abc import Sequence
from contextlib import chdir
from dataclasses import dataclass
from pathlib import Path
from subprocess import CompletedProcess, run

import pytest

from immutablepy import Mut
from mut_check import UntypedMode, _ty

REPO_ROOT = Path(__file__).resolve().parents[2]
FIXTURES_DIR = Path(__file__).resolve().parent / "fixtures"

CHECKERS = [
    pytest.param(["mypy"], id="mypy"),
    pytest.param(["pyright"], id="pyright"),
    pytest.param(["ty", "check"], id="ty"),
]


@dataclass(frozen=True)
class Diagnostic:
    """One diagnostic, parsed from `ty`'s default text output."""

    severity: str  # "error" | "warning" | "info"
    code: str
    file: Path
    line: int
    col: int
    text: str

    def is_blocking(self) -> bool:
        """Whether this diagnostic alone should make a check fail."""
        return self.severity in {"error", "warning"}


def run_checker(checker_args: list[str], fixture: Path) -> CompletedProcess[str]:
    """Run `checker_args` (e.g. `["mypy"]`) against `fixture` via `python -m`."""
    return run(
        [sys.executable, "-m", *checker_args, str(fixture)],
        cwd=REPO_ROOT,
        capture_output=True,
        text=True,
        check=False,
    )


def diagnostics_text(diagnostics: Sequence[Diagnostic]) -> str:
    """Join diagnostics into one searchable block, for substring assertions."""
    return "\n\n".join(d.text for d in diagnostics)


def is_clean(diagnostics: Sequence[Diagnostic]) -> bool:
    """Whether `diagnostics` contains nothing that should fail a check."""
    return not any(d.is_blocking() for d in diagnostics)


_HEADER = re.compile(r"^(error|warning|info)\[([a-z0-9-]+)\]:")
_LOCATION = re.compile(r"^\s*--> (?P<file>.+):(?P<line>\d+):(?P<col>\d+)$")


def _parse(stdout: str) -> list[Diagnostic]:
    diagnostics: Mut[list[Diagnostic]] = []
    for block in stdout.split("\n\n"):
        lines = block.splitlines()
        if not lines:
            continue
        header = _HEADER.match(lines[0])
        if not header:
            continue
        for line_text in lines[1:]:
            location = _LOCATION.match(line_text)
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


def check(*paths: str | Path, untyped: UntypedMode = "permissive") -> list[Diagnostic]:
    """Run the patched `ty` (as `immut check` does) against `paths` and parse its diagnostics."""
    # `command` takes the project from the working directory.
    with chdir(FIXTURES_DIR):
        argv: Mut[list[str]] = _ty.command(paths, check_untyped_scopes=untyped == "strict")
    argv.insert(argv.index("check") + 1, "--color=never")
    result = run(argv, cwd=FIXTURES_DIR, capture_output=True, text=True, check=False)  # fixed argv, no shell
    return _parse(result.stdout)
