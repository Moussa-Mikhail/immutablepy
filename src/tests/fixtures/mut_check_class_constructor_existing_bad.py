"""Only meaningful under `mut_check`'s private, intersection-based view.

A classmethod's existing argument is not fresh just because it is in a classmethod.
"""

from typing import Self

from immutablepy import Mut


class Box:
    x: int

    @classmethod
    def adopt(cls, other: Self) -> Self:
        obj: Mut[Self] = other
        return obj
