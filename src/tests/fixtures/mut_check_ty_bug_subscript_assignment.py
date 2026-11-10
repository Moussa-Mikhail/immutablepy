"""Only meaningful under `mut_check`'s private, intersection-based view.

`xs[0] = 1` on a genuinely `Mut[list[int]]` receiver. Stock `ty` rejects it although the
equivalent `xs.__setitem__(0, 1)` is accepted; patch 0008 fixes that. See test_ty_bugs.py.
"""

from immutablepy import Mut


def subscript_assignment_on_mut_receiver(xs: Mut[list[int]]) -> None:
    xs[0] = 1
