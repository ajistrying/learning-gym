# Rep: duplicated code to a generic helper

Three leaderboard functions, one algorithm: total a number per key, sort descending (ties
alphabetical), keep the top `n`. Only two things differ between the copies: **which key** and
**which number**. That's the signal for *Extract Function* with the differences as parameters, and
since the parameters are behaviour, they're functions:

```ts
topBy(items, keyOf, valueOf, n)
topBy(orders, (o) => o.region, (o) => o.units * o.unitPrice, 3)
```

Make it generic (`topBy<T>`) so it isn't tied to `Order`: then the type of `keyOf`'s parameter is
inferred from the items, and the old functions shrink to one line each. The payoff shows up when
someone asks for a fourth report and it costs one line instead of ten copied ones (with a chance to
paste the wrong tie-break).

Be careful with "duplicated" code that only *looks* alike: if two copies are likely to change for
different reasons, merging them couples them. Here they share the same business rule (how a
leaderboard is ranked), so one helper is right.

## Your task

In `exercise.ts`:

- export `topBy<T>(items: Iterable<T>, keyOf: (item: T) => string, valueOf: (item: T) => number, n: number): Ranking`;
- the three existing functions keep their names and results but delegate to `topBy`;
- `.sort(` appears **exactly once** in the file and `new Map` **at most once**;
- **new report:** `topSellersByOrders(orders, n)` ranks sellers by number of orders.

(The test file imports `topBy` and `topSellersByOrders`, so it won't compile until both exist. Add
stubs first if you want to watch the pinned tests stay green while you refactor.)

## How this connects

- **TS 03 (generics)**: a type parameter linking the input items to the callback's argument.
- **TS 10 (strategy as records of functions)**: passing `keyOf`/`valueOf` is the lightweight form of
  Strategy.
- In the Python track, the **extract function** rep in *Refactoring reps* removes the same kind of
  duplication with a higher-order function.
