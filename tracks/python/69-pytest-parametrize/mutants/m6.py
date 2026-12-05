"""Cinema ticket pricing. Read-only: you write tests for this in exercise.py."""


def ticket_price(age: int, *, student: bool = False) -> int:
    """Return the ticket price in cents.

    - `age` must be an int from 0 to 120 inclusive, otherwise ValueError.
    - 0-2: free (0)
    - 3-12: child, 800
    - 13-64: adult, 1400; an adult with `student=True` pays 1000
    - 65+: senior, 900 (the student flag doesn't change it)
    """
    if not 0 <= age <= 120:
        raise ValueError(f"age out of range: {age}")
    if age < 3:
        return 0
    if age < 13:
        return 800
    if student:
        return 1000
    if age >= 65:
        return 900
    return 1400
