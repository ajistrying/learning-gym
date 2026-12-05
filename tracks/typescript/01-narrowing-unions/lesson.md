# Unions and narrowing

A **union** type says a value is one of several shapes: `string | number`. You can only use what all
members have in common until you **narrow**: prove to the checker which member you're holding.

TypeScript follows your control flow. Inside `if (typeof x === "string")`, `x` *is* a `string`; after an
early `return`, it's whatever is left.

| check | narrows | use it for |
|---|---|---|
| `typeof x === "number"` | primitives | `string`, `number`, `boolean`, `bigint`, `symbol`, `undefined`, `function` |
| `Array.isArray(x)` | arrays | `typeof []` is just `"object"` |
| `x instanceof Date` | class instances | anything built with `new` |
| `"radius" in shape` | object shapes | plain objects with different keys |

```ts
type Circle = { radius: number }
type Rect = { width: number; height: number }
function describe(s: Circle | Rect) {
  if ("radius" in s) return `circle r=${s.radius}`  // s: Circle
  return `rect ${s.width}x${s.height}`               // s: Rect
}
```

## Your task

In `exercise.ts`:

1. `formatValue(value: Value): string` where `Value = string | number | Date | string[]`:
   - numbers: two decimals (`3` gives `"3.00"`)
   - dates: ISO date only (`"2026-01-31"`, use `toISOString().slice(0, 10)`)
   - arrays: joined with `", "`
   - strings: returned unchanged
2. `area(shape: Shape): number` for `Circle | Rect` (circle uses `Math.PI * r ** 2`).
3. `lengthOf(input: unknown): number`: the length of a string or array, else `0`. No `any`, no casts (`as`).

The tests also type-check: `exercise.test.ts` contains lines marked `// @ts-expect-error`. They must
*fail* to compile, so your signatures can't be looser than asked.
