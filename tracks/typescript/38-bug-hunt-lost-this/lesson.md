# Bug hunt: receipts that crash

**Bug report #4182, "Order emails broken since the notifications refactor"**

> Since we moved receipts onto the `OrderEvents` bus, placing an order blows up inside the mailer:
>
> ```
> TypeError: Cannot read properties of undefined (reading '#sentCount')
> ```
>
> The daily digest is also down, with a different `TypeError` (something about reading `format`).
> Weird part: the support tool that calls `mailer.onOrderPlaced(order)` by hand still sends receipts
> fine, and the code type-checks with `--strict`.

**Repro**

```ts
const outbox = new Outbox()
const mailer = new ReceiptMailer(outbox, new MoneyFormatter("$"))
const events = new OrderEvents()
mailer.attach(events)
events.publish({ id: "A-1", email: "ann@example.com", totalCents: 1250 })   // throws

mailer.sendDigest("ops@example.com", [{ id: "A-1", email: "ann@example.com", totalCents: 1250 }])  // throws
```

**Expected**

- Every published order sends one receipt (`"Thanks! Receipt for A-1: $12.50"`) and bumps `sentCount`.
- The digest sends one email: one `"<id>: <amount>"` line per order, then `"Total: <amount>"`.

## Your task

Find and fix the bug(s) in `exercise.ts`. Keep the public API the same; the fix is small. Two
tests already pass: keep them passing.

In a debugging interview, say your hypothesis out loud before you change code, and explain why the
direct call works while the other paths don't.
