import { test } from "node:test"
import assert from "node:assert/strict"
import { MoneyFormatter, OrderEvents, Outbox, ReceiptMailer, type Order } from "./exercise.ts"

const a: Order = { id: "A-1", email: "ann@example.com", totalCents: 1250 }
const b: Order = { id: "B-2", email: "bob@example.com", totalCents: 399 }

function setup() {
  const outbox = new Outbox()
  const mailer = new ReceiptMailer(outbox, new MoneyFormatter("$"))
  return { outbox, mailer }
}

test("calling onOrderPlaced directly sends a receipt (already works)", () => {
  const { outbox, mailer } = setup()
  mailer.onOrderPlaced(a)
  assert.deepEqual(outbox.sent, [{ to: "ann@example.com", body: "Thanks! Receipt for A-1: $12.50" }])
  assert.equal(mailer.sentCount, 1)
})

test("an empty digest sends nothing (already works)", () => {
  const { outbox, mailer } = setup()
  mailer.sendDigest("ops@example.com", [])
  assert.deepEqual(outbox.sent, [])
})

test("an attached mailer sends a receipt for every published order", () => {
  const { outbox, mailer } = setup()
  const events = new OrderEvents()
  mailer.attach(events)
  events.publish(a)
  events.publish(b)
  assert.deepEqual(outbox.sent.map((m) => m.body), [
    "Thanks! Receipt for A-1: $12.50",
    "Thanks! Receipt for B-2: $3.99",
  ])
  assert.equal(mailer.sentCount, 2)
})

test("the digest lists each order and the total", () => {
  const { outbox, mailer } = setup()
  mailer.sendDigest("ops@example.com", [a, b])
  assert.deepEqual(outbox.sent, [{ to: "ops@example.com", body: "A-1: $12.50\nB-2: $3.99\nTotal: $16.49" }])
})
