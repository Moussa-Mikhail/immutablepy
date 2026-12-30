"""Control case: reusing a name as the target of several `for` loops is not a reassignment.

Each iteration binds its target afresh, so no `Mut` is needed for the ints (or the unpacked
names) even in a scope that opts in with another `Mut` declaration.
"""

from immutablepy import Mut


def f(xs: list[int], pairs: list[tuple[int, str]]) -> int:
    total: Mut[int] = 0
    for x in xs:
        total += x
    for x in xs:
        print(x)
    for a, b in pairs:
        print(a, b)
    for a, b in pairs:
        print(a, b)
    return total
