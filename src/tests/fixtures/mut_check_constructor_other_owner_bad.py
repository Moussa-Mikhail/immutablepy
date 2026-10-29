"""Only meaningful under `mut_check`'s private, intersection-based view.

The implicit `Mut` of an initializer covers only its own `self`: a plain parameter
is still read-only inside `__init__`.
"""


class Box:
    x: int


class Holder:
    def __init__(self, box: Box) -> None:
        box.x = 1
