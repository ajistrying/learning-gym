# Protocols and structural typing

**Why this exists.** Python has always been duck-typed: if it has a `.read()`, you can read from it.
But duck typing is invisible to your editor and type checker. `typing.Protocol` writes the duck
down: an interface defined by *what an object can do*, not by what it inherits from.

**First principles**
- A Protocol is a class listing method signatures (bodies are `...`). Any class with matching
  methods satisfies it, **without inheriting** from it. This is *structural* typing, versus the
  *nominal* typing of base classes.
- The consumer owns the protocol. A function says "I need something with `area() -> float`"; the
  producers never have to know that protocol exists. That decouples modules.
- Keep protocols small: one or two methods. Narrow interfaces are easy to satisfy and to fake.
- `@runtime_checkable` lets `isinstance(obj, Proto)` work, but it only checks that the members
  exist, not their signatures.

**Arjan's angle:** Protocols are his go-to tool for decoupling. Define the interface next to the
code that *uses* it, depend on that, and swap implementations (real, fake, future) freely. You will
lean on this for dependency injection and repositories later in the track.

## Your task (`exercise.py`)
1. `SupportsArea(Protocol)` with `area(self) -> float`.
2. `Circle(radius)` and `Square(side)` as dataclasses with `area()`. They must **not** inherit
   from anything: not `SupportsArea`, and not the old `Shape` base class (delete `Shape`).
3. `total_area(shapes: Iterable[SupportsArea]) -> float`.
4. `largest(shapes: Iterable[SupportsArea]) -> SupportsArea | None` (None when empty).
5. `Closeable`: a `@runtime_checkable` Protocol with `close(self) -> None`.
6. `close_all(objects: Iterable[object]) -> int`: call `close()` on every object that is
   `Closeable` (use `isinstance`), skip the rest, return how many were closed.
