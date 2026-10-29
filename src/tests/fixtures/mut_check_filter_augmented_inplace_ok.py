"""Only meaningful under `mut_check`'s private, intersection-based view.

Augmented assignment rebinds the target to what `__iadd__` returns, so a `Mut` target stays
`Mut` when the declared return type is `Self`, `Mut[...]`, or an immutable type.
"""

from typing import Self

from immutablepy import Mut


class Plain:
    def __iadd__(self, other: int) -> Self:
        return self


class Marked:
    def __iadd__(self, other: int) -> Mut["Marked"]:
        return Marked()


def accumulate(items: Mut[list[int]], plain: Mut[Plain], marked: Mut[Marked], total: Mut[int]) -> None:
    items += [1]
    plain += 1
    marked += 1
    total += 1
