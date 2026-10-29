"""Only meaningful under `mut_check`'s private, intersection-based view.

Attribute writes through a plain (read-only) owner are rejected as
`mutability-required`: on a plain parameter, via `self` in a method whose `self`
isn't `Mut`, augmented, and at the end of an attribute chain. The write's value
is irrelevant -- owner capability is checked separately from assignability.
"""

from immutablepy import Mut


class Inner:
    count: int


class User:
    name: str
    inner: Inner

    def rename(self, new: str) -> None:
        self.name = new


def write(u: User) -> None:
    u.name = "x"


def augmented(u: User) -> None:
    u.inner.count += 1


def keep_mut_import(u: Mut[User]) -> None:
    u.name = "ok"
