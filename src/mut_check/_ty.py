"""
Locate (building it if needed) and invoke the patched `ty` binary.

Every rule lives in the fork (see `ty-patches/`), so `immut check` is `ty check` with the
project configuration (`_ty_project/ty.toml`, which resolves `immutablepy` to the
intersection-based stub and points at the vendored typeshed) and the `--untyped` mode applied.
`ty` prints its own diagnostics; this module only builds the command line.

This is the only module that knows the checker is `ty` at all.
"""

import hashlib
import os
import subprocess
import sys
from collections.abc import Sequence
from pathlib import Path

from immutablepy import Mut

_TY_PROJECT_DIR = Path(__file__).resolve().parent / "_ty_project"
_REPO_ROOT = Path(__file__).resolve().parents[2]
_FORK_BINARY = _REPO_ROOT / ".ty-fork" / "ty"
_FORK_STAMP = _REPO_ROOT / ".ty-fork" / "ty.stamp"
_PATCH_DIR = _REPO_ROOT / "ty-patches"
_BUILD_SCRIPT = _PATCH_DIR / "build.sh"


def _patch_series_hash() -> str:
    """Hash `BASE` and the patches, matching what `build.sh` writes to `ty.stamp`."""
    digest = hashlib.sha256()
    for path in [_PATCH_DIR / "BASE", *sorted(_PATCH_DIR.glob("*.patch"))]:
        digest.update(path.read_bytes())
    return digest.hexdigest()


def _fork_is_current() -> bool:
    """Say whether `.ty-fork/ty` was built from the patches as they are now."""
    return _FORK_STAMP.is_file() and _FORK_STAMP.read_text().strip() == _patch_series_hash()


def _build_fork(reason: str) -> None:
    """Build the patched `ty` from a source checkout, streaming progress to stderr."""
    sys.stderr.write(f"{reason}; building it (first run fetches ruff and compiles, several minutes)\n")
    result = subprocess.run(["bash", str(_BUILD_SCRIPT)], stdout=sys.stderr, check=False)  # noqa: S603, S607 # fixed argv
    if result.returncode != 0:
        msg = f"building the patched ty failed (exit {result.returncode}); see the output above"
        raise FileNotFoundError(msg)


def _launcher() -> list[str]:
    """
    Pick the patched `ty`: `IMMUT_TY`, else `ty-patches/build.sh`'s output, building it if absent or stale.

    There is no fallback to stock `ty`: it lacks the fork's rules (e.g. `mutability-required`),
    so it would silently accept code the patched build rejects.
    """
    override = os.environ.get("IMMUT_TY")
    if override is not None:
        return [override]
    if _BUILD_SCRIPT.is_file():
        if not _FORK_BINARY.is_file():
            _build_fork("patched ty not found")
        elif not _fork_is_current():
            _build_fork("patched ty is older than ty-patches/")
    if _FORK_BINARY.is_file():
        return [str(_FORK_BINARY)]
    msg = f"patched ty not found at {_FORK_BINARY}; build it with ty-patches/build.sh or set IMMUT_TY"
    raise FileNotFoundError(msg)


def command(paths: Sequence[str | Path], *, check_untyped_scopes: bool = False) -> Mut[list[str]]:
    """
    Return the argv that checks `paths` with the patched `ty`.

    `check_untyped_scopes` enables the fork's `reassignment-in-untyped-scope` rule, which is
    off by default: scopes that declare no `Mut` are then checked for reassignment too.
    """
    rule_args = ["--error", "reassignment-in-untyped-scope"] if check_untyped_scopes else []
    return [
        *_launcher(),
        "check",
        "--project",
        str(_TY_PROJECT_DIR),
        *rule_args,
        *(str(p) for p in paths),
    ]
