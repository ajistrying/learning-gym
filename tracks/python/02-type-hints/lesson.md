# Type hints: Optional, unions and generics

**Why this exists.** A function signature is the cheapest piece of documentation you will ever write.
Type hints turn "what does this take and return?" from a guess into a fact your editor and a type
checker (mypy, pyright) can verify before the code ever runs.

**First principles**
- Hints are *not* enforced at runtime. They are metadata for tools and for readers.
- `X | None` (old spelling: `Optional[X]`) says "this may be missing". It forces the caller to deal
  with `None` instead of discovering it in production.
- A union `int | str` means "either". Prefer narrow unions; a function that accepts everything
  tells the reader nothing.
- Accept abstract types, return concrete ones: take `Iterable[T]` or `Sequence[T]` (from
  `collections.abc`), return `list[T]` or `dict[K, V]`.
- Generics keep the relationship between input and output. Since Python 3.12 you write the type
  parameter inline: `def first[T](items: Sequence[T]) -> T | None`, and `class Stack[T]: ...`.
  No more `T = TypeVar("T")` boilerplate.

**Arjan's angle:** types are a design tool. If a signature is hard to type, the function is probably
doing too much. Writing `-> int | None` makes you decide, up front, what "not found" means.

## Your task (`exercise.py`)
Use PEP 695 syntax (`def f[T]`, `class C[T]`) for the generics.

1. `parse_int(text: str) -> int | None`: return the integer in `text` (surrounding whitespace allowed),
   or `None` if it is not a valid integer. Never raise.
2. `first[T](items: Sequence[T]) -> T | None`: the first item, or `None` if empty.
3. `group_by[T, K](items: Iterable[T], key: Callable[[T], K]) -> dict[K, list[T]]`: group items by
   `key(item)`, keeping the original order inside each group.
4. `class Stack[T]`: `push(item: T) -> None`, `pop() -> T` (raises `IndexError` when empty),
   `peek() -> T | None` (does not remove), and `__len__`.
