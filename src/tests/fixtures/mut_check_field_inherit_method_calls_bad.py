"""Only meaningful under `mut_check`'s private, intersection-based view.

Guards the fork's attribute lookup on `Mut` owners: methods are not fields, so if
it ever added the marker to them, or collapsed them to `Never`, the
wrong-argument calls below could silently stop being reported.

Covers instance, static and class methods.
"""

from typing import Self

from immutablepy import Mut


class Util:
    def instance(self: Mut[Self], x: int) -> None: ...

    @staticmethod
    def static(x: int) -> None: ...

    @classmethod
    def klass(cls, x: int) -> None: ...


def wrong_args(u: Mut[Util]) -> None:
    u.instance("a")
    u.static("b")
    u.klass("c")
