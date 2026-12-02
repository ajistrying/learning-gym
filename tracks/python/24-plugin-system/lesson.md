# Design interview: plugin system and command dispatcher

## The prompt
> "We have an internal CLI/chat-ops bot. Today every command is a branch in one huge `if/elif`.
> Design it so teams can add commands without touching the core, and commands can use shared
> services like a clock or a database."

## Clarify first
- *How does a command get found?* By name: the first word of the input line.
- *How does a command declare itself?* With a decorator, next to its code. No central list to edit.
- *What does a command look like?* All commands share one Protocol: `run(args) -> str`.
- *How does a command get its services?* It asks for them as `__init__` parameters; the dispatcher
  supplies the matching ones by **parameter name**. Commands never import or build services.
- *Unknown command?* A clear error that names it and lists what's available.
- *Same name registered twice?* An error at registration time, not a silent overwrite.

## Design sketch
```
@registry.register("now")           Registry: name -> command class
class NowCommand:            ───►   {"echo": EchoCommand, "now": NowCommand}
    def __init__(self, clock): ...                  │ get(name)
    def run(self, args) -> str: ...                 ▼
                                    Dispatcher(registry, clock=..., db=...)
"now --utc"  ──dispatch──►  shlex.split ─► look up class ─► build it with the services
                                           its __init__ asks for ─► run(args)
```
- The **registry** is an object, not a global dict, so tests (and separate apps) get their own.
- The **dispatcher** is a tiny DI container: `inspect.signature(cls)` tells it which services to
  pass. This is the open/closed principle in practice: open for extension (new classes), closed
  for modification (the dispatcher never changes).
- Commands stay trivially testable: construct one with a fake service and call `run`.

## Your task (`exercise.py`)
1. `Command`: a `typing.Protocol` with `run(self, args: list[str]) -> str`.
2. `UnknownCommandError`: given in the stub (a `LookupError`).
3. `Registry()`:
   - `register(name: str)` returns a class decorator that records the class under `name` and
     **returns the class unchanged**. Registering a name twice raises `ValueError`.
   - `get(name: str) -> type` returns the registered class; an unknown name raises
     `UnknownCommandError` whose message contains the unknown name **and** every registered name.
   - `names() -> list[str]`: registered names, sorted.
4. `Dispatcher(registry: Registry, **services: object)`:
   - `dispatch(line: str) -> str` splits `line` with `shlex.split`; the first token is the command
     name and the rest are `args`. It builds the command, passing as keyword arguments exactly the
     services whose names match the class's `__init__` parameters, then returns `run(args)`.
   - A blank line raises `ValueError`. An unknown command raises `UnknownCommandError`. A command
     whose required parameter has no matching service raises `TypeError` (calling the class
     without it does that for you).
5. A module-level `registry = Registry()` with two built-in commands registered on it:
   - `"echo"` → `EchoCommand`: returns the args joined by single spaces (`""` for no args).
   - `"now"` → `NowCommand(clock: Callable[[], datetime])`: returns `clock().isoformat()`.
6. Open/closed: the tests register **new** commands on fresh `Registry` objects and expect the
   unchanged `Dispatcher` to run them.

## Follow-ups an interviewer asks
- **Third-party plugins.** Discover packages at startup via `importlib.metadata.entry_points(group=...)`
  so installing a wheel adds commands.
- **Fail fast.** Validate at startup that every command's dependencies can be satisfied, instead of
  on first use.
- **Lifetimes.** Should services be singletons, per-request, or per-command? Real DI containers
  (e.g. `dependency-injector`, FastAPI's `Depends`) make this explicit.
- **Help and arguments.** Let each command declare an `argparse` parser so `help` is generated.
