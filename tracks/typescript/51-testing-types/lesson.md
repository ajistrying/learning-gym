# Writing tests: testing the types

**Why this exists.** In a TypeScript codebase the types *are* part of the API. A generic helper whose
signature quietly widens to `any`, or a `Record` that claims keys that may be missing, passes every
runtime test and still lets callers ship crashes. Library authors (and teams with shared utility
packages) therefore test the types themselves. It's also a strong interview signal: you know the
type system well enough to state, and check, exactly what a signature promises.

**First principles**
- A **type-level test** is code that only compiles when the types are right. Nothing runs: the test
  runner is `tsc`. Here the grader type-checks your `exercise.ts` against `impl.ts` (it must compile)
  and against *mutants*: impls with the same runtime code but looser or wrong types. Each mutant must
  make your file **fail to compile**.
- **Positive checks** pin a type exactly:
  `type Expect<T extends true> = T` compiles only for `true`, and `Equal<A, B>` is `true` only for
  identical types. So `type _ = Expect<Equal<typeof result, { id: number }>>` breaks as soon as
  `result`'s type changes, wider *or* narrower.
- **Why that odd `Equal`.** The obvious `A extends B ? (B extends A ? true : false) : false` says
  `any` equals everything, because `any` is assignable both ways. The version in the stub compares two
  generic functions, `<G>() => G extends A ? 1 : 2`; TypeScript only treats those as the same when A
  and B are *identical*, so `Equal<any, string>` is `false`. Use it whenever "accidentally `any`" is
  the bug you're guarding against.
- **Negative checks** pin what must be *rejected*: `// @ts-expect-error` on the line above a call that
  must not compile. If a looser type makes that line valid, TypeScript reports "Unused
  '@ts-expect-error' directive", and the test fails. (`@ts-ignore` can't do this: it's silent either
  way.) Keep each one on a single minimal call, so an unrelated typo can't satisfy it.
- **Look at inferred types where users see them**: the return value, an indexed property
  (`typeof byRole.admin`), the parameter a callback receives (assert *inside* the callback).
- Put the checks inside an exported function that's never called, so the values exist for `typeof`
  without anything running.

## Your task (`exercise.ts`)
`impl.ts` (read-only) has `pick`, `groupBy` and a typed `Emitter`; the doc comments say what each type
promises. The `Equal`/`Expect` helpers and a `User` type are in the stub. Write at least 6 checks
(`Expect<...>` lines plus `@ts-expect-error` directives) covering:
1. `pick`: the exact result type, and that unknown keys are rejected;
2. `groupBy`: exactly which keys the result has, and the type you get reading one group;
3. `Emitter`: which event names `on` accepts, what payloads `emit` accepts, and the exact type a
   handler's parameter receives.

`gym check` compiles your file against `impl.ts` and against several variants with looser types, and
names the rough area of any variant your checks didn't reject.

## How this connects
- **TS 01-08 (type system foundations)**: `keyof`, mapped types, `Pick`/`Partial`/`Record`, `unknown`
  vs `any`. This exercise is those lessons turned into assertions.
- **TS 48-50** test runtime behaviour with mutants; this one applies the same idea to the compiler.
- **python/69-72** have no direct twin: Python's closest equivalent is running a type checker
  (pyright/mypy) over test files with `assert_type(x, T)` and `# type: ignore` / pyright's
  `reportUnnecessaryTypeIgnoreComment` playing the role of `@ts-expect-error`.
