# Rep: inheritance tree to composition

Two independent axes of variation, **channel** (email, Slack) and **behaviour** (retry, logging), modelled
with one inheritance tree. The result is the classic combinatorial explosion:
`RetryingEmailNotifier`, `RetryingSlackNotifier`, `LoggingRetryingSlackNotifier`... the retry loop is
pasted twice, and adding SMS means three more classes. Inheritance fixes each combination at
compile time; you can't have "logging + email without retry" unless someone writes that class.

Composition splits the axes:

- one small interface: `interface Notifier { send(to: string, message: string): void }`;
- **channels** are factories that implement it: `email(transport)`, `slack(transport)`;
- **behaviours** are wrappers that take a `Notifier` and return a `Notifier` (the Decorator pattern):
  `withRetry(inner, attempts)`, `withLogging(inner, log)`.

```ts
const pager = withLogging(withRetry(slack(transport), 3), log)
```

Any channel, any stack of behaviours, chosen at the call site, with each behaviour written once.

## Your task

Rewrite `exercise.ts` with no `class` and no `extends`:

- keep `type Transport`; export `interface Notifier { send(to: string, message: string): void }`;
- `email(transport)` and `slack(transport)` produce the same formatted bodies as before;
- `withRetry(inner: Notifier, attempts: number): Notifier` retries on a throw and rethrows the last
  error after `attempts` tries;
- `withLogging(inner: Notifier, log: string[]): Notifier` appends `"sent to <to>"` after a
  successful send only;
- **new channel:** `sms(transport)` sends the message truncated to 160 characters, and composes with
  both wrappers without any new wrapper code.

## How this connects

- **TS 09 (structural DI)**: the `Transport` function is an injected dependency, which is why the
  tests can fake network failures.
- **TS 20 (command router)** used the same wrapper/decorator shape for middleware.
- In the Python track, the **composition over inheritance** rep in *Refactoring reps* does the same
  with a `Protocol` and wrapper classes.
