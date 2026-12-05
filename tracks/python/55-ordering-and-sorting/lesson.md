# Ordering: comparisons, `total_ordering` and multi-key sorts

**Why this exists.** Sorting domain objects comes up all the time: releases by version, tickets by
priority, then age. Interviewers like it because it tests whether you know the comparison
protocol, and whether you can sort "newest first, then alphabetically" without writing a
comparator by hand.

**First principles**
- `a < b` calls `a.__lt__(b)`. If that returns `NotImplemented`, Python tries the reflected
  `b.__gt__(a)`. If both decline, it raises `TypeError`. So return `NotImplemented` for foreign
  types and let Python produce the right error.
- `sorted`, `min`, `max` and `list.sort` only need `__lt__`. `<=`, `>`, `>=` are separate methods.
  `functools.total_ordering` derives the missing three from `__eq__` plus one of them.
- **Compare via a key tuple.** Tuples compare element by element, so most orderings are "build
  the right tuple, compare tuples". A pre-release (`1.0.0-rc1`) sorts before its final release:
  `(release, is_final, pre)` works because `False < True`.
- Ordering, equality and hashing must agree: if `1.2 == 1.2.0` they need the same hash, and
  neither can be `<` the other.
- `@dataclass(order=True)` generates comparisons that compare fields *in declaration order* as a
  tuple. `field(compare=False)` leaves a field out of `==`, `<` and `hash`.
- **Mixed directions** (version descending, name ascending): numbers can be negated in a key,
  versions can't. Python's sort is **stable**, so sort by the secondary key first, then by the
  primary key with `reverse=True`. Ties keep their order from the first pass.

## Your task (`exercise.py`)
1. `Version(text)`: `"MAJOR.MINOR"` or `"MAJOR.MINOR.PATCH"`, digits only, optional `"-pre"` tag
   (non-empty). Anything else raises `ValueError`. Attributes `release: tuple[int, int, int]`
   (missing patch = 0) and `pre: str | None`. Ordering: numeric by release, and for the same
   release, pre-releases (compared as strings) come before the final one. `==`/`hash` consistent
   with that, so `Version("1.2") == Version("1.2.0")`. Comparison methods return `NotImplemented`
   for non-`Version` operands. `str()` is normalised (`"1.2.0-rc1"`) and `repr` is
   `Version('1.2.0-rc1')`.
2. `Ticket(priority, created, title)`: frozen and ordered by `(priority, created)`. `title` is
   ignored by comparisons and the hash.
3. `sort_releases(releases) -> list[Release]`: newest version first, ties by name A to Z. Returns a
   new list.

## How this connects
- **54-equality-and-hashing**: the `__eq__`/`__hash__` contract, extended to ordering.
- **34-order-domain** used `@total_ordering` on `Money` (with a currency check in `__lt__`).
- **23-task-scheduler**: heap entries need an ordering. A `Ticket`-style `order=True` dataclass
  with a tiebreak field is the usual trick.
