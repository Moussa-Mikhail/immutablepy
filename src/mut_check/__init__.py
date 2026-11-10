"""
mut_check: the tool's own private, intersection-based static check.

A wrapper around a patched build of `ty` (see `ty-patches/`), configured (via
`_ty_project/ty.toml`) to resolve `immutablepy` to the intersection-based internal stub
(`stubs/internal/`) instead of the plain public alias real type checkers see. Every rule lives
in the fork, so `immut check` runs it and shows its output unchanged.
"""

from typing import Literal

type UntypedMode = Literal["strict", "permissive", "ignored"]

__all__ = ["UntypedMode"]
