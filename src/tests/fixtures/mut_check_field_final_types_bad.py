"""Fields of `@final` types and unknown attributes are still checked through a `Mut` owner."""

from immutablepy import Mut


class Box:
    flag: bool
    value: int | None

    def __init__(self) -> None:
        self.flag = True
        self.value = None


def f(b: Mut[Box]) -> None:
    wrong_flag: str = b.flag
    wrong_value: int = b.value
    print(wrong_flag, wrong_value, b.flga)
