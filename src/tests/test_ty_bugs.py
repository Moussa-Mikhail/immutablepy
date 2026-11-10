"""Pins the patched `ty` against a still-open upstream bug it works around.

Subscript assignment on a `Mut` receiver (`xs[0] = 1`) is rejected by stock `ty`: its
`Type::Intersection` branch in `validate_subscript_assignment_impl` tries each member of
`list[int] & MutMarker` alone, and neither satisfies a `self: Mut[S]` receiver. Patch 0008
takes the whole-receiver `__setitem__` call instead, so the fork accepts it. Drop the patch
once upstream fixes this; see docs/decisions.md's "`ty` bug: subscript assignment..." section.

The other two `ty` bugs once pinned here (`Self` through a generic type alias) were fixed
upstream by astral-sh/ruff#28890 and released in `ty` 0.0.85.
"""

from _checkers import FIXTURES_DIR, check

SUBSCRIPT_ASSIGNMENT = FIXTURES_DIR / "mut_check_ty_bug_subscript_assignment.py"


def test_subscript_assignment_on_mut_receiver_is_accepted() -> None:
    """`xs[0] = 1` on a `Mut[list[int]]` receiver type-checks clean, like `xs.__setitem__(0, 1)`."""
    diagnostics = check(SUBSCRIPT_ASSIGNMENT)

    assert diagnostics == [], "\n\n".join(d.text for d in diagnostics)
