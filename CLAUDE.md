# Rust-Inspired Mutability System for Python — Project Rules

Capability-based mutability system for Python, inspired by Rust but not a port of it.
Targets conventional typed Python (no `getattr`/`setattr`/monkeypatching). Fully static
enforcement, no runtime checks.

**Philosophy**: personal project — fun, interesting, possibly useful. Where "looks and
feels right" conflicts with "broad compatibility," the former wins most of the time.

Rationale, rejected alternatives, and confirmation/testing trails for every rule below
live in `docs/decisions.md` — read it before proposing a design change, so you don't
re-litigate something already settled.

## Core model

- `Mut[T]` = permission to mutate. Unannotated `T` = implicitly read-only.
- Single axis: `Mut[T] <: T`. No finer sub-permission tiers.
- `Mut` is transitive: required to mutate anything reachable at any depth, no per-field
  override, no field-scoped grants.
- Fields inherit mutability from their owner: through a `Mut` owner (including `self` in
  a `Mut[Self]`/`@mut` method) a field is writable/mutable; through a read-only owner it
  is read-only. There are no locked fields. The one explicit exception: a field
  annotated with an outer `Mut` is always mutable, through any owner (interior
  mutability — a memo, a counter).
- No *type* defaults to `Mut` — not `list`/`dict`/`set`, not `Mutable*` ABCs. Always
  explicit on locals, parameters and returns; a field's mutability comes from its owner.

## Rules

### Locals and reassignment
Unannotated local `T` is read-only; reassignment (plain or augmented) requires `Mut[T]`
on the declaration. A local's *first* real assignment is always free. Parameters have
no free first assignment. `for`/`with`/unpacking target bindings establish/preserve
status but a subsequent reassignment inside the body is checked. Enforced in the patched
`ty` (`reassignment-without-mut`), name targets only — attribute writes are a separate rule
(`mutability-required`: a write requires `Mut` on the owner). "Already holds a value" follows
control flow: each arm of an `if` and each loop body's own first assignment are free.

### Immutable types always satisfy `Mut[T]`
Any value of an immutable type — `int`, `str`, `bytes`, `float`, `bool`, `complex`,
`frozenset`, `tuple`, and structurally read-only types with no mutating members
(`Sequence[T]`, `Mapping[K, V]`, `Iterable[T]`, `Iterator[T]`, `Container[T]`, `Sized`,
`Hashable`, `Reversible`, the `*View` types, ...) — satisfies a `Mut[T]` position
unconditionally, regardless of origin. `MutableSequence`/`MutableMapping`/`MutableSet`
stay excluded, same as `list`/`dict`/`set`. Hand-maintained allowlist, not derived from
structure; enforced in the patched `ty`. This does not change the local-reassignment rule
above — only the "does a value satisfy a `Mut` position" direction.

### Constructors and literals satisfy `Mut` positions
A value with no prior type commitment — a literal, comprehension/generator expression,
or a class-instantiation call (not an arbitrary function call, not a method call) — can
be assigned/passed/returned as `Mut` at its point of construction. A `Name` reference
is never exempt; its type was already fixed by its declaration.

### Pre-declaration for `for`/`with`/unpacking
No post-assignment annotation (`ty` rejects it). Pre-declare the binding's type, then
assign:
```python
i: Mut[int]
for i in range(5): ...       # i is Mut[int] per the pre-declaration

a: Mut[int]
b: int
a, b = pair                  # unpacking into pre-declared bindings

f: Mut[io.StringIO]
with io.StringIO() as f: ... # f is Mut per the pre-declaration
```
For loops: pre-declaring `Mut[T]` is only required if the loop body reassigns/mutates
the target. A read-only loop needs no `Mut` at all. Unpacking without pre-declaration
produces immutable bindings by default.

### Comprehensions are exempt
Comprehension variables are scoped to the comprehension — no annotation can reach them.
Mutation permission for a comprehension's iteration variable is derived from the source
iterable's element type, not from an annotation on the variable.

### Container content mutability is compositional
`Mut[list[User]]` (can restructure the list, can't mutate elements) and
`Mut[list[Mut[User]]]` (can do both) are genuinely different permissions — matches
Rust's `&mut Vec<&T>` vs `&mut Vec<&mut T>`.

### Methods and per-field mutability
- `Mut[Self]` marks mutating methods. For mypy (which hard-errors on this): use the
  `@mut` decorator, not per-line/project-wide suppression.
- No implicit inference of mutability from method bodies — ever.
- Fields have no mutability of their own: writing or mutating `o.field` (including
  `self.field` in a method) requires `Mut` on `o`. A plain field annotation inherits its
  owner's mutability. An outer `Mut` on a field annotation is the escape hatch: that
  field is mutable through *any* owner, even a read-only one (interior state a logically
  read-only method updates, like a memo or counter), and a plain reference can't be
  stored in it. `Mut` nested in type arguments (`list[Mut[User]]`) stays explicit, per
  "Container content mutability is compositional".
- To make a field unchangeable, use what Python already has, enforced by every checker:
  `typing.Final` (no rebinding, even from the class's own methods), a read-only
  `@property`, or an immutable/read-only field type (`tuple`, `frozenset`, `Sequence`,
  `Mapping`). `mut_check` adds no lock of its own.
- Initializers (`__init__`, `__post_init__`) get an implicit `Mut` on their unannotated
  `self`, the one place `Mut` is implicit. Objects built in `__new__` or a classmethod use
  `obj: Mut[Self] = cls()`. Details in `docs/decisions.md`.

### Protocols
No locked fields means no class can lock a field a protocol claims is `Mut`; whether
a protocol attribute is settable is Python's own rule, enforced by every checker (a
read-only `@property` or `Final` attribute fails a settable protocol attribute). A
protocol member declared `Mut[...]` means an always-mutable attribute, so a class whose
field is plain doesn't satisfy it (`ty`'s native check catches that). Otherwise mutation
permission comes from the reference (`Mut[P]`), like any type. Remaining gap:
unanalyzed third-party/untyped code.

## Implementation architecture (summary)

- Tool ships its own private, patched build of `ty` (a patch series in `ty-patches/`, built
  on first use and rebuilt when the patches change), invoked as a CLI subprocess.
- The private `ty` instance resolves `Mut[T]` to a real `Intersection[T, MutMarker]`
  type internally. Users' own type checkers see the plain transparent definition
  (`type Mut[T] = T`) — zero config, zero breakage for them.
- Enforcement lives in the patched `ty`: its native `Mut[T] <: T` checking, attribute writes
  requiring a `Mut` owner, an implicit `Mut` `self` in initializers, and immutable values,
  fresh values (displays, comprehensions, class instantiation) and pre-declared `for`/`with`
  targets satisfying `Mut` positions; reassignment of a name without `Mut`. `immut check`
  runs that binary and shows its output unchanged (`mut_check._ty` builds the command).
- Stdlib/third-party support: only genuinely mutable stdlib types (`list`, `dict`,
  `set`, `bytearray`, ...) need stubbing, via a vendored `stubs/typeshed` fork pointed
  to by `ty.toml`'s `typeshed` setting (replaces `ty`'s embedded default entirely, not
  an `extra-paths` overlay), with `Mut`-aware signatures for the mutating methods.
  AST-filter fallback remains viable.

**Target audience**: developers who prefer functional-style programming and want
strict static guarantees — stricter than most Python developers will tolerate.

## Incremental adoption

Mypy-style scope-level opt-in: a function/file/module with zero `Mut` annotations is
skipped by the reassignment check; any `Mut` annotation makes the scope fully checked.
Adding `Mut` to one function doesn't require adding it to every other function
touching the same values. Each function/lambda/module scope is gated independently.
`ClassDef` and comprehension scopes are not gated by this ratchet.

## Untyped-code handling

Three-mode knob on the reassignment check, default `"permissive"`:
- **`permissive`** (default): the incremental-adoption ratchet above
  (`reassignment-without-mut`, checking scopes that declare `Mut`).
- **`strict`**: ratchet disabled — every scope checked regardless of annotations. This
  enables the fork's `reassignment-in-untyped-scope` rule, off by default.
- **`ignored`**: same diagnostics as `permissive` (a file with no annotations has no `Mut`
  to opt a scope in).

CLI-only today: `immut check --untyped=<mode>`. The wrapper runs `ty` against its own
project, so a user's `[tool.ty.rules]` is not read yet.

## Open

- Stdlib stubs: scope is the entire stdlib (decided 2026-12-30). Only part is annotated so far
  (`builtins`, `typing`, `ast`).
- User configuration: the wrapper runs `ty` against its own project (`_ty_project`), so a
  user's `[tool.ty]` settings, including `untyped` as a rule level, are not read.
