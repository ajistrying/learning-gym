# Iterators and generators: lazy pipelines

**Why this exists.** Building a full list at every step of a data pipeline costs memory and time,
and it cannot work at all on an endless stream (a log tail, a socket, `itertools.count()`).
Generators let you describe each step separately and still process one item at a time.

**First principles**
- An *iterable* has `__iter__`; an *iterator* also has `__next__` and raises `StopIteration` when
  exhausted. `for` loops just call these.
- A function containing `yield` is a **generator function**. Calling it returns a generator (an
  iterator) without running the body. Each `next()` runs until the next `yield`.
- Generators are **lazy** and **single-use**: once consumed, they are empty.
- Chain small generators into a pipeline: each stage takes an iterable and yields results. The
  stages stay independent and individually testable.
- `yield from other` delegates to another iterable. `itertools` (`islice`, `chain`, `batched`
  in 3.12, `accumulate`) covers most plumbing.

**Arjan's angle:** generators are a way to separate *what* you do to each item from *how many*
items there are. Small composable stages beat one loop that does five things.

## Your task (`exercise.py`)
All four must be generator functions (use `yield`) and must work on infinite inputs.

1. `clean_lines(lines: Iterable[str]) -> Iterator[str]`: strip each line; skip empty lines and
   lines starting with `#`.
2. `parse_records(lines: Iterable[str]) -> Iterator[tuple[str, int]]`: each line is `name,amount`;
   yield `(name, int(amount))`.
3. `running_total(amounts: Iterable[int]) -> Iterator[int]`: yield the cumulative sum so far.
4. `chunked[T](items: Iterable[T], size: int) -> Iterator[list[T]]`: yield lists of `size` items;
   the last chunk may be shorter. `size < 1` raises `ValueError` (when called or when first
   iterated, either is fine).
