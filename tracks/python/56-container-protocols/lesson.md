# Container protocols: build a collection that feels built-in

**Why this exists.** Wrapping a list in a domain class (a `Playlist`, a `Cart`, an `Inventory`)
is good design. A wrapper that can't be looped over, sliced or tested with `in` is annoying to
use, so people reach past it to `.items` and the encapsulation is gone. Python's container
protocols let your class answer `len()`, `for`, `in`, `[i]` and `[a:b]` like a list does.

**First principles**
- Python finds these operations through special methods: `len(x)` calls `__len__`, `x[i]` calls
  `__getitem__`, `v in x` calls `__contains__`, `for v in x` calls `__iter__`. Nothing is
  inherited by accident. You get what you define.
- `x[1:3]` calls `__getitem__` with a **`slice` object**, not an int. Check
  `isinstance(index, slice)` and decide what to return. Built-ins return the *same type* (a
  slice of a list is a list), so a slice of a playlist should be a `Playlist`.
- Fallbacks: without `__contains__`, `in` loops via `__iter__`. Without `__iter__`, Python uses
  `__getitem__` with 0, 1, 2... until `IndexError`. Without `__len__`, `bool(x)` is always
  `True`. Define them explicitly when you want specific behaviour, like case-insensitive
  membership.
- `__iter__` should return a **new iterator** each call (`iter(self._items)`). Returning
  `self` makes the object single-use, like a generator.
- **`collections.abc.Sequence`** is a mixin: implement `__getitem__` and `__len__`, and it gives
  you `__contains__`, `__iter__`, `__reversed__`, `index` and `count`, and `isinstance(x,
  Sequence)` becomes true. Override any of them (here, `__contains__`) when you need to.
- A mutable container should be **unhashable** (like `list`). Defining `__eq__` already sets
  `__hash__` to `None`.
- Binary operators (`+`) follow the comparison rule: return `NotImplemented` for types you don't
  handle, and Python raises the `TypeError` for you.

## Your task (`exercise.py`)
`Playlist(tracks=())` copies any iterable of title strings. It must:

1. Subclass `collections.abc.Sequence`, so `index`, `count` and `reversed()` work.
2. Support `len()`, truthiness (empty is falsy), iteration in order (repeatable, and `iter(p) is
   not p`) and `append(track)`.
3. `p[i]` returns a title (negative indices work, out of range raises `IndexError`). `p[a:b:c]`
   returns a new `Playlist`. Any other index type raises `TypeError`.
4. `title in p` is case-insensitive (`casefold`). Non-strings are never in it.
5. `==` compares with another `Playlist` by tracks in order (`NotImplemented` otherwise, so a
   playlist never equals a list). Playlists are unhashable.
6. `p + q` with two Playlists returns a new one. With anything else it raises `TypeError`.
7. `repr` is `Playlist(['Heroes', 'Jolene'])`.

## How this connects
- **07-generators**: iterators and iterables. `__iter__` returning a fresh iterator is the
  "iterable, not iterator" rule.
- **10-protocols**: these are the language's own duck-typed protocols. `Sequence` is the ABC
  version, with mixin methods (compare **11-abc-vs-protocol**).
- **54-equality-and-hashing**: why a mutable container gives up hashing.
