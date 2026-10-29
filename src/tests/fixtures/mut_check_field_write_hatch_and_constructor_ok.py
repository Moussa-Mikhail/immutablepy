"""Only meaningful under `mut_check`'s private, intersection-based view.

Writes that need no `Mut` owner: a field annotated with an outer `Mut` is
writable through any owner (interior mutability), and `self.x = ...` inside
`__init__`/`__post_init__`/`__new__` is exempt (placeholder for the undesigned
constructor-write rule).
"""

from immutablepy import Mut


class Counter:
    hits: Mut[list[int]]
    label: str

    def __init__(self) -> None:
        self.hits = []
        self.label = "c"

    def __post_init__(self) -> None:
        self.label = "d"

    def bump(self) -> None:
        self.hits = [1]


def reset(c: Counter) -> None:
    c.hits = []
