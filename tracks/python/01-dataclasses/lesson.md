# Model data with dataclasses

**Why this exists.** Most classes in real code just hold data. Writing `__init__`, `__repr__` and `__eq__`
by hand for each one is noise and a source of bugs. `@dataclass` generates them from type-hinted fields.

**First principles**
- A field is a class-level annotation: `price: float`.
- `frozen=True` makes instances immutable *and* hashable: a **value object**.
- Mutable defaults (`[]`) are shared between instances; use `field(default_factory=list)`.
- "Changing" a frozen object means building a new one: `dataclasses.replace(obj, price=2.0)`.

**Arjan's angle:** separate *data* from *behaviour that needs dependencies*. Small, immutable data
classes with a few pure methods are easy to test and easy to pass around.

## Your task (`exercise.py`)
1. `Money`: frozen dataclass with `amount: int` (cents) and `currency: str`. Implement `__add__` that
   returns a new `Money`, raising `ValueError` if the currencies differ.
2. `LineItem`: frozen, with `sku: str`, `unit_price: Money`, `qty: int = 1`, and a `total()` method.
3. `Order`: **mutable** dataclass with `id: str` and `items: list[LineItem]` (default empty, done
   safely), plus `total() -> Money`. An empty order should raise `ValueError`.
