"""Only meaningful under `mut_check`'s private, intersection-based view.

The receiver of `__init__` and `__post_init__` is implicitly `Mut`, as if declared
`self: Mut[Self]`: a constructor can write its fields, mutate them in place and call
`Mut[Self]` methods on `self`, with no annotation. Ordinary methods keep a plain `self`
(see mut_check_field_write_plain_owner_bad.py).
"""

from dataclasses import dataclass
from typing import Self

from immutablepy import Mut


class Bag:
    items: list[int]
    total: int

    def __init__(self) -> None:
        self.items = []
        self.items.append(1)
        self.total = 0
        self.total += 1
        self.fill()

    def fill(self: Mut[Self]) -> None:
        self.items.append(2)


@dataclass
class Tagged:
    tags: list[str]

    def __post_init__(self) -> None:
        self.tags.append("new")
