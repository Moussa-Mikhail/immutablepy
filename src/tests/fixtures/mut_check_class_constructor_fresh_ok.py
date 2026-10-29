"""Only meaningful under `mut_check`'s private, intersection-based view.

Instantiating the class through its `cls` parameter, or allocating it with
`super().__new__(cls)`, is a fresh value like naming the class, so it can be bound to a `Mut` local.
"""

from typing import Self

from immutablepy import Mut


class Box:
    x: int

    def __new__(cls) -> Self:
        obj: Mut[Self] = super().__new__(cls)
        obj.x = 0
        return obj

    @classmethod
    def with_x(cls, x: int) -> Self:
        obj: Mut[Self] = cls()
        obj.x = x
        return obj
