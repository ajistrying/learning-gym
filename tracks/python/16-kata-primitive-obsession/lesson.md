# Smell kata: primitive obsession and long parameter lists

**Why this exists.** A function with eleven parameters of type `str`, `float` and `bool` is easy to
call wrong and impossible to read at the call site: `quote("Ann", "Main 1", "Delft", "2611AB", "NL",
2.0, 30, 20, 10, True, False)`. Which number is the height? What does `True` mean? And the
validation ("postcode must look like 1234AB") gets copy-pasted into every function that receives one.

**First principles**
- **Primitive obsession**: using raw strings and numbers for domain concepts (an address, a parcel)
  that have rules and belong together.
- **Long parameter list**: a symptom of the same thing. Parameters that always travel together
  want to be one object.
- A **value object** is a small immutable type (`@dataclass(frozen=True)`) that groups related
  values and **validates itself** in `__post_init__`. If you hold one, it is valid.
- Behaviour that belongs to the data moves onto it (a parcel knows its billable weight).
- Flags go into an options/config object with sensible defaults, so callers name what they mean.

**Arjan's angle:** this is one of his favourite refactors: introduce a dataclass, move the
validation in, and watch the signatures shrink and the bugs disappear.

## Your task (`exercise.py`)
Replace `quote(...)` with value objects. Keep the pricing rules identical (read the stub).

1. `Address(name, street, city, postcode, country)`: frozen. `postcode` must be 4 digits followed
   by 2 uppercase letters (e.g. `"2611AB"`) when `country == "NL"`; otherwise only non-empty.
   Invalid -> `ValueError` on construction.
2. `Parcel(weight_kg: float, length_cm: float, width_cm: float, height_cm: float)`: frozen; every
   value must be > 0 (`ValueError`). Method `billable_kg() -> int`: the larger of actual weight
   and volumetric weight (`l*w*h / 5000`), rounded **up** to a whole kg.
3. `ShippingOptions(express: bool = False, insured: bool = False)`: frozen.
4. `quote(parcel: Parcel, to: Address, options: ShippingOptions = ShippingOptions()) -> int`
   (cents). At most 3 parameters.
