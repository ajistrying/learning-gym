# ABCs vs Protocols

**Why this exists.** Python gives you two ways to say "these objects share an interface", and they
answer different questions. Picking the wrong one leads either to needless inheritance or to
duplicated code.

**First principles**
- An **ABC** (`class Exporter(ABC)` with `@abstractmethod`) is *nominal*: implementations must
  inherit from it. In return you get two things:
  1. enforcement at instantiation: a subclass missing an abstract method raises `TypeError`;
  2. **shared implementation**: concrete methods on the base can call the abstract ones. This is
     the *template method* pattern: the base fixes the algorithm, subclasses fill in a step.
- A **Protocol** is *structural*: nothing inherits, nothing is shared. It only describes what a
  consumer needs. Perfect for objects you do not own (files, `io.StringIO`, third-party clients).
- They combine well: an ABC for the family of classes you write, a Protocol for the thing you
  write *to*.

**Arjan's angle:** he leans towards Protocols for decoupling, and uses ABCs when there is genuine
shared behaviour or when you want the "forgot to implement it" error to fire early. Ask: do the
implementations need to share code? If not, a Protocol is lighter.

## Your task (`exercise.py`)
1. `Exporter(ABC)` with abstract `serialize(self, rows: list[dict]) -> str`, and a concrete
   template method `export(self, rows: list[dict]) -> str` that raises `ValueError` for an empty
   list and otherwise returns `self.serialize(rows)` followed by a single `"\n"`.
2. `CsvExporter(Exporter)`: header line from the first row's keys, then one line per row, values
   joined with `,` (no quoting needed), lines joined with `"\n"`.
3. `JsonExporter(Exporter)`: `json.dumps(rows, sort_keys=True)`.
4. `Sink(Protocol)` with `write(self, text: str) -> int` (like a file or `io.StringIO`).
5. `export_to(exporter: Exporter, rows: list[dict], sink: Sink) -> None`: write the export to sink.
