"""Only meaningful under `mut_check`'s private, intersection-based view.

Pre-declared for-loop target, per CLAUDE.md's "no post-assignment
annotation" pattern -- pre-declaring `Mut[int]` is actually justified here
(unlike mut_check_for_loop_mutable_type_read_only.py) because the loop body
reassigns `i` (`i += 1`); a loop that only reads its target needs no `Mut`
at all. The patched `ty` accepts the implicit per-iteration binding of a
pre-declared loop target, and the augmented assignment because `int` is
immutable, so `check()` must come back clean.
"""

from typing import reveal_type

from immutablepy import Mut

i: Mut[int]
for i in range(5):
    i += 1
    reveal_type(i)
