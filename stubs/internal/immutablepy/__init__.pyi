"""
Internal-only stub, never shipped to users.

Fed to the tool's private, pinned `ty` binary as an extra search path so that it
resolves the `immutablepy` module to this intersection-based definition
instead of the plain public one in `src/immutablepy/__init__.py`. This is
what lets `ty` natively enforce `Mut[T] <: T` (a `Mut[T]` value is accepted
where `T` is expected) while the value still preserves the type through
generic substitution and inheritance.

The reverse direction — plain `T` where `Mut[T]` is expected — is rejected
because `T` lacks `MutMarker`. The `ty` fork (`ty-patches/`) makes the
exceptions: immutable values, fresh values and pre-declared `for`/`with` targets.
"""

from collections.abc import Callable

from ty_extensions import Intersection

# Fields inherit mutability from their owner: the `ty` fork gives an attribute read through a
# `Mut[T]` (`T & MutMarker`) the marker too.
class MutMarker: ...

# noinspection type-hints
type Mut[T] = Intersection[T, MutMarker]

def mut_method[F: Callable[..., object]](method: F) -> F: ...
def mut[T](value: T) -> Mut[T]: ...
