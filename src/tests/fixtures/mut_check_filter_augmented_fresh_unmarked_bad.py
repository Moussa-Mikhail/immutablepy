"""Only meaningful under `mut_check`'s private, intersection-based view.

An `__iadd__` declared to return a plain class is a prior commitment, whatever its body
returns: `Fresh()` here is not treated as a fresh value, so the `Mut` target is rejected.
"""

from immutablepy import Mut


class Fresh:
    def __iadd__(self, other: int) -> "Fresh":  # noqa: PYI034 # the plain return type is the point
        return Fresh()


def accumulate(fresh: Mut[Fresh]) -> None:
    fresh += 1
