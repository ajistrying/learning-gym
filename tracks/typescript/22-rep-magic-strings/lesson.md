# Rep: magic strings to `as const`

`"urgent"` is typed out four times in the helpdesk router. Each copy is a chance for a typo that
compiles (`"urgnt"`), and when product adds a priority there's no list of places to update; you grep
and hope. These are **magic strings**: values whose meaning lives only in the programmer's head.

The TypeScript fix has two halves:

```ts
export const Priority = { Low: "low", Normal: "normal", ... } as const   // the values, named once
export type Priority = (typeof Priority)[keyof typeof Priority]          // "low" | "normal" | ...
```

`as const` keeps the literal types (`"low"`, not `string`), and the type with the same name derives
the union from the object, so there's one source of truth. Signatures that took `string` take
`Priority`, and per-value `if` chains become tables checked with
`satisfies Record<Priority, number>`: add a priority, forget its SLA, and it won't compile.

(Why not `enum`? This gym compiles with `--erasableSyntaxOnly`, as Node's type stripping does: enums
generate runtime code, so they're out. The `as const` object gives you the same `Priority.Urgent`
call sites.)

## Your task

In `exercise.ts`:

- export `Priority` = `{ Low: "low", Normal: "normal", Urgent: "urgent", Critical: "critical" } as const`
  and a type `Priority` (the union of its values); same for `Channel` = `{ Email: "email", Phone: "phone", Chat: "chat" }`;
- `Ticket` becomes `{ id: number; priority: Priority; channel: Channel }`; `slaHours` and `escalate`
  take a `Priority`, and `escalate` returns a `Priority`;
- each of the seven quoted literals (`"low"`, `"phone"`, ...) appears **exactly once** in
  `exercise.ts` (in the const object; everywhere else uses `Priority.Low` or a table keyed by the type);
- **new:** `critical` has a 1-hour SLA, routes to `"oncall"`, `urgent` escalates to `critical`, and
  `critical` stays `critical`.

Hint on the "exactly once" rule: an object key like `{ low: 72 }` is not a quoted literal, so a
`satisfies Record<Priority, number>` table is fine.

## How this connects

- **TS 05 (as const, satisfies and readonly)** taught the tools; this rep applies them to legacy code.
- **TS 14 (flags to unions)** went further: when strings select *shapes*, use a discriminated union.
- In the Python track, the **magic strings** rep in *Refactoring reps* does the same with `Enum` /
  `Literal`.
