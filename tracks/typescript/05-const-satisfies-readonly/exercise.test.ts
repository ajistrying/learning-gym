import { test } from "node:test"
import assert from "node:assert/strict"
import { addItem, isRole, ROLES, ROUTES, type Cart, type Role } from "./exercise.ts"

test("isRole narrows a string to Role", () => {
  assert.deepEqual([...ROLES], ["admin", "editor", "viewer"])
  const input: string = "editor"
  if (isRole(input)) {
    const role: Role = input
    assert.equal(role, "editor")
  } else assert.fail("editor is a role")
  assert.equal(isRole("guest"), false)
})

test("ROUTES keeps each route's exact type", () => {
  assert.equal(ROUTES.home, "/")
  assert.equal(ROUTES.user("42"), "/users/42")
  assert.equal(ROUTES.order("7"), "/orders/7")
})

test("addItem returns a new cart and never mutates the old one", () => {
  const frozen: Cart = Object.freeze({ items: Object.freeze([Object.freeze({ sku: "a", qty: 1 })]) })
  const added = addItem(frozen, { sku: "b", qty: 2 })
  assert.deepEqual(added.items, [{ sku: "a", qty: 1 }, { sku: "b", qty: 2 }])
  const merged = addItem(added, { sku: "a", qty: 3 })
  assert.deepEqual(merged.items, [{ sku: "a", qty: 4 }, { sku: "b", qty: 2 }])
  assert.deepEqual(frozen.items, [{ sku: "a", qty: 1 }])
  assert.deepEqual(added.items[0], { sku: "a", qty: 1 })
})

// Type-level tests: checked by tsc, never run. Each marked line must NOT compile.
export function typeTests(cart: Cart) {
  // @ts-expect-error "guest" is not a Role
  const guest: Role = "guest"
  // @ts-expect-error ROLES is a readonly tuple
  ROLES.push("guest")
  // @ts-expect-error ROUTES only has the keys it was written with
  ROUTES.admin
  // @ts-expect-error home is a string, not a function
  ROUTES.home("1")
  // @ts-expect-error the items array is read-only
  cart.items.push({ sku: "x", qty: 1 })
  // @ts-expect-error the items property can't be reassigned
  cart.items = []
  const first = cart.items[0]
  if (first) {
    // @ts-expect-error items themselves are read-only
    first.qty = 2
  }
  return guest
}
