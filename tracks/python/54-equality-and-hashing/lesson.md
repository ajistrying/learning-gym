# Equality and hashing: values, entities, and the `__eq__`/`__hash__` contract

**Why this exists.** "Why can't I put this object in a set?", "why is my dict lookup missing an
entry I just added?" and "what's the difference between `==` and `is`?" are interview staples.
They are also real bugs: a deduplication pass that keeps duplicates, or a cache that never
hits. All of them come from one rule in Python's data model.

**First principles**
- `a is b` asks "same object?" (identity). `a == b` calls `a.__eq__(b)`, which means whatever
  the class says. The default `__eq__` falls back to identity.
- **The contract:** if `a == b` then `hash(a) == hash(b)`. Dicts and sets find a bucket by hash
  first and only then compare with `==`. Equal objects with different hashes land in different
  buckets, so a lookup misses.
- Define `__eq__` without `__hash__` and Python sets `__hash__ = None`: the class becomes
  unhashable. That's deliberate, because the default identity hash would break the contract.
- **Hash only what `__eq__` compares, and only what can't change.** If a key's hash changes
  while it sits in a set, the set can no longer find it. That's why value objects are immutable.
- `__eq__` should `return NotImplemented` (not `False`) for types it doesn't understand. Python
  then tries the other operand's `__eq__` and finally falls back to identity, which gives `False`.
- **Value object vs entity** (Evans): a value object *is* its attributes (two equal emails are
  interchangeable). An entity has an *identity* that survives changes (a customer who changes
  their name is still the same customer). Entities compare and hash by id.
- `@dataclass(frozen=True)` generates `__eq__` and `__hash__` from all fields and blocks
  assignment. `@dataclass(eq=False)` keeps whatever `__eq__`/`__hash__` you write yourself.

## Your task (`exercise.py`)
1. `EmailAddress(text)`, hand-written (no dataclass): strip and lowercase; `ValueError` unless
   there is exactly one `@` with something on both sides. Read-only property `value` (assigning
   raises `AttributeError`). `__eq__` by value, returning `NotImplemented` for non-`EmailAddress`.
   `__hash__` consistent with it. `repr` is `EmailAddress('ada@example.com')`.
2. `GeoPoint(lat, lon)`: frozen dataclass (hashable, equal by value).
3. `Customer(id, name, email)`: a dataclass entity, equal only to a `Customer` with the same `id`,
   hashed by `id`, with `name` still assignable.
4. `unique_customers(customers) -> list[Customer]`: drop customers equal to an earlier one, keep
   order and the first object.
5. `mailing_list(customers) -> set[EmailAddress]`.

## How this connects
- **01-dataclasses** introduced `frozen=True`. This exercise shows why frozen and hashable go
  together.
- **16-kata-primitive-obsession** and **34-order-domain**: `EmailAddress` is the value object that
  replaces a raw `str`. `Order` in 34 is an entity compared by id, like `Customer` here.
- **55-ordering-and-sorting** (next) adds `<` to value objects.
