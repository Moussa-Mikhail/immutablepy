"""Only meaningful under `mut_check`'s private, intersection-based view.

Writing a *declared* attribute through a `Mut` owner (`T & MutMarker`) is
accepted: assigning a literal, a plain value, an augmented assignment, and a
fresh container -- from a function with a `Mut` parameter and from `self` in a
`Mut[Self]` method.

This documents an upstream `ty` rule we currently rely on, not our own code.
For an intersection, `ty` accepts an attribute write if *any* positive element
accepts it (`AttributeWriteRequirement::Any`), so `User` alone decides and
`MutMarker` has no say. That is looser than `ty`'s reads, which intersect every
element, so `ty` may reasonably tighten it. This fixture is the early signal if
it does.

If writes ever require every element to accept (without skipping elements that
don't declare the attribute), the marker would need to accept the write too.
Expected adjustment, untested against such a `ty`: give `MutMarker` a
`__setattr__(self, name: str, value: Any) -> None`. Not added now: it would also
let writes to *undeclared* attributes on a `Mut` owner pass silently, which
they currently don't.
"""

from typing import Self

from immutablepy import Mut


class User:
    name: str
    age: int
    tags: list[str]

    def rename(self: Mut[Self], new: str) -> None:
        self.name = new


def writes(u: Mut[User], s: str) -> None:
    u.name = "literal"
    u.name = s
    u.age = 2
    u.age += 1
    u.tags = []
