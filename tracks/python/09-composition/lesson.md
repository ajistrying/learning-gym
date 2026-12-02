# Composition over inheritance

**Why this exists.** Inheritance looks like reuse: put shared code in a base class, specialise in
subclasses. It breaks down as soon as variation happens along two axes. Notifications vary by
*channel* (email, SMS) and by *formatting* (uppercase, signed). With inheritance every combination
needs a class: `UppercaseEmailNotifier`, `SignedSMSNotifier`, `SignedUppercaseEmailNotifier`...
The tree grows multiplicatively and every change ripples through it.

**First principles**
- Inheritance means **is-a**, and it couples the child to the parent's internals forever.
- Composition means **has-a**: an object holds collaborators and delegates to them. Each axis of
  variation becomes its own small piece, and you combine pieces at runtime.
- Pieces can be tiny classes (a channel with a `deliver` method) or plain functions (a formatter
  `str -> str`). Python's first-class functions make composition cheap.
- Adding a new channel or formatter now means adding one piece, not N subclasses.

**Arjan's angle:** "prefer composition" is one of his recurring rules. Deep hierarchies are hard to
read (where is `send` actually defined?) and hard to change. Keep inheritance shallow and use it
for real is-a relationships only.

## Your task (`exercise.py`)
The stub is a working inheritance tree. Replace it with composition:

1. `EmailChannel` and `SMSChannel`, each with `deliver(to: str, message: str) -> str` returning
   `f"email:{to}:{message}"` and `f"sms:{to}:{message[:20]}"` respectively (SMS truncates to 20 chars).
2. Formatters are plain functions `str -> str`: `upper(message)` and `signed(signature) ->
   formatter` (a factory: `signed("Ann")("hi")` is `"hi -- Ann"`).
3. `Notifier(channel, formatters=())`: a single, non-subclassed class. `send(to, message)` applies
   the formatters in order, calls `channel.deliver`, appends the result to `self.sent` (a list,
   not shared between instances) and returns it.
4. Delete all the old `*Notifier` subclasses. Nothing may inherit from `Notifier`.
