# Rep: long parameter list to an options object

```ts
scheduleJob("nightly-report", "0 2 * * *", undefined, 60_000, undefined, true)
```

Seven positional parameters, five optional. Callers count commas, pass `undefined` as padding, and
adding an eighth option means touching the order everyone depends on. The fix keeps the **required,
obvious** parameters positional and moves the **optional knobs** into one object:

```ts
scheduleJob("nightly-report", "0 2 * * *", { timeoutMs: 60_000, notifyOnFailure: true })
```

The call site now names every value, order doesn't matter, and TypeScript's excess property check
catches typos like `{ priorty: "high" }`.

Defaults belong in **one place**. Two idiomatic ways:

- destructuring with defaults: `const { retries = 3, timeoutMs = 30_000 } = options`;
- a `DEFAULT_JOB_OPTIONS` object merged with `{ ...DEFAULTS, ...options }`.

They differ on one edge: `{ retries: undefined }`. Destructuring defaults apply to `undefined`; spread
copies the `undefined` over the default. (Use `??` per field, or destructuring, if callers may pass
`undefined`; one of the tests does.) And use `??`/defaults, never `||`: `retries: 0` is a real value.

## Your task

In `exercise.ts`:

- export `type JobOptions` (all optional: `retries`, `timeoutMs`, `priority`, `notifyOnFailure`,
  `tags`, and the new `maxConcurrent`);
- `scheduleJob(name: string, cron: string, options?: JobOptions): Job`, so `scheduleJob.length`
  is **at most 3** (a test checks; a parameter with a default doesn't count);
- same defaults and results as before; `{ retries: undefined }` still gets 3;
- **new option:** `maxConcurrent: number`, default `1`, included in the returned `Job`.

## How this connects

- **TS 05 (as const, satisfies)**: `DEFAULT_JOB_OPTIONS ... satisfies Required<JobOptions>` makes
  a forgotten default a compile error.
- **TS 13 (typestate builder)** is the heavyweight alternative when options depend on each other.
- In the Python track, the **long parameter list** rep in *Refactoring reps* uses keyword-only
  arguments (`*,`) or a dataclass for the same effect.
