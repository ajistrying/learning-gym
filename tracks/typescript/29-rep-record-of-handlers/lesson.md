# Rep: switch on type to a record of handlers

Three functions, each with its own branch per resource kind. That's **shotgun surgery** waiting to
happen: a new kind means visiting every switch, and `label` uses an `if` chain with a fallback, so
the compiler won't even tell you it needs updating; a CDN would quietly be labelled "storage".

The fix is *Replace Conditional with Polymorphism*. With plain-data variants in TypeScript, the
lightweight form is a **record of handlers keyed by the discriminant**: one entry per kind, holding
everything that varies.

```ts
const handlers: { [K in Kind]: Handler<Extract<Resource, { kind: K }>> } = {
  vm:     { label: "compute", cost: (r) => r.vcpus * r.hours * 0.04, describe: (r) => ... },
  bucket: { ... },
  ...
}
```

The mapped type does two jobs: a missing kind is a compile error, and inside each entry `r` is
already narrowed (`r.vcpus` exists only in `vm`). The per-kind knowledge now lives in **one place per
kind** instead of one place per operation.

The dispatch has one TypeScript wrinkle: `handlers[r.kind].cost(r)` doesn't compile, because TS
can't connect "the handler I looked up" with "the variant `r` is". Declare the handler's functions
with method syntax (`cost(r: R): number`), and a small
`handlerFor(r: Resource): Handler<Resource>` that returns `handlers[r.kind]` type-checks without a cast.

(Compare TS 14: an exhaustive `switch` is fine for one or two operations. Once several functions
switch on the same tag, the table wins.)

## Your task

In `exercise.ts`:

- replace the switches and the `if` chain with a record of per-kind handlers (cost, description,
  label); `monthlyCost`, `describe`, `label` and `invoice` keep their names and results;
- the file contains no `switch` and no `kind ===` / `kind !==` comparisons;
- **new kind:** `{ kind: "cdn"; id: string; gbOut: number }` costs 0.08 per GB out, is described as
  `CDN <id> (<gbOut> GB out)`, and is labelled `"network"`.

Once the table is typed with the mapped type, adding `cdn` to the union makes tsc point at exactly
the one place to fill in.

## How this connects

- **TS 02 (discriminated unions)** and **TS 04 (mapped types)** are the two ingredients.
- **TS 10 (strategy as records of functions)**: the same table, chosen by configuration instead of by
  the data's tag.
- In the Python track, the **conditional to polymorphism** rep in *Refactoring reps* replaces
  `if kind == ...` chains with a dict of handlers or per-class methods.
