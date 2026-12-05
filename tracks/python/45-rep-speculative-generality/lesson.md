# Refactoring rep: speculative generality → delete the unused abstraction (YAGNI)

**The smell.** An abstract base class with one subclass. A factory with a registry of one. Hooks
(`before_send`, `after_send`) nobody overrides. An `options` parameter nobody passes and nobody
reads. A `TemplateEngine` wrapping `str.format` "in case we switch". All of it built for a future
that didn't arrive.

**Why it hurts.** Every layer is something a reader must open, understand and rule out before
changing anything. The hooks and options look like supported features, so nobody dares delete
them. And the guessed-at flexibility is rarely the flexibility you end up needing: when SMS
finally comes, its real requirements won't match the shape of `deliver(recipient, subject, body)`.

**The move: collapse hierarchy, inline class, remove parameter**
1. Find the real callers and what they actually pass. Here: one caller, always the defaults.
2. **Remove parameters** nobody passes (`channel`, `engine`, `options`).
3. **Inline** each single-use class into its caller: the factory returns `EmailChannel`, the
   channel appends a dict, the template engine calls `str.format`. Replace each call with what it
   does.
4. **Collapse the hierarchy**: an ABC with one implementation is just that implementation.
5. Delete the hooks. If a second channel ever arrives, extract the abstraction *then*, shaped by
   two real examples instead of one imagined one.

## Your task (`exercise.py`)
`send_welcome(user, outbox)` keeps appending exactly the same message dict, and:

1. The module defines **no classes** and doesn't import `ABC` or `abstractmethod`.
2. `send_welcome`'s parameters are exactly `(user, outbox)`.
3. `send_welcome` is at most 8 non-blank lines (including the `def` line).
4. **New rule:** if `user.get("unsubscribed")` is truthy, nothing is appended and the function
   returns `False`; otherwise it returns `True` after appending.

## How this connects
- **11-abc-vs-protocol** and **10-protocols**: abstractions are great when there are two real
  implementations, or a test double that needs the seam.
- **12-dependency-injection**: note `outbox` stays a parameter. Injecting a real seam that tests
  use is not speculative; a factory for one class is.
- **46-rep-composition-over-inheritance**: the opposite problem: a hierarchy that *does* have many
  variants, but in the wrong shape.
