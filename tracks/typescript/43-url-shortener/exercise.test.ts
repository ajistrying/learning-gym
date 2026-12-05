import { describe, test } from "node:test"
import assert from "node:assert/strict"
import { LinkShortener } from "./exercise.ts"

describe("level 1", () => {
  test("create returns sequential codes that resolve to the url", () => {
    const s = new LinkShortener()
    assert.equal(s.create(1, "ann", "https://a.example"), "l1")
    assert.equal(s.create(2, "bob", "https://b.example"), "l2")
    assert.equal(s.resolve(3, "l1"), "https://a.example")
    assert.equal(s.resolve(3, "l2"), "https://b.example")
  })

  test("resolving an unknown code gives null", () => {
    const s = new LinkShortener()
    assert.equal(s.resolve(1, "l1"), null)
    s.create(2, "ann", "https://a.example")
    assert.equal(s.resolve(3, "nope"), null)
  })

  test("the same url twice gets two codes", () => {
    const s = new LinkShortener()
    assert.equal(s.create(1, "ann", "https://a.example"), "l1")
    assert.equal(s.create(2, "ann", "https://a.example"), "l2")
  })

  test("the owner can delete; the code stops resolving", () => {
    const s = new LinkShortener()
    s.create(1, "ann", "https://a.example")
    assert.equal(s.delete(2, "ann", "l1"), true)
    assert.equal(s.resolve(3, "l1"), null)
    assert.equal(s.delete(4, "ann", "l1"), false)
  })

  test("someone else cannot delete your link", () => {
    const s = new LinkShortener()
    s.create(1, "ann", "https://a.example")
    assert.equal(s.delete(2, "bob", "l1"), false)
    assert.equal(s.resolve(3, "l1"), "https://a.example")
  })

  test("generated codes are never reused after a delete", () => {
    const s = new LinkShortener()
    s.create(1, "ann", "https://a.example")
    s.delete(2, "ann", "l1")
    assert.equal(s.create(3, "ann", "https://b.example"), "l2")
  })
})

describe("level 2", () => {
  test("a valid alias resolves like any code", () => {
    const s = new LinkShortener()
    assert.equal(s.createAlias(1, "ann", "https://docs.example", "my-docs"), true)
    assert.equal(s.resolve(2, "my-docs"), "https://docs.example")
  })

  test("invalid aliases are rejected", () => {
    const s = new LinkShortener()
    for (const bad of ["", "ab", "Has-Caps", "with space", "under_score", "x".repeat(31)]) {
      assert.equal(s.createAlias(1, "ann", "https://a.example", bad), false, bad)
    }
    assert.equal(s.createAlias(1, "ann", "https://a.example", "x".repeat(30)), true)
    assert.equal(s.createAlias(1, "ann", "https://a.example", "abc"), true)
  })

  test("an alias already taken, by an alias or a generated code, is rejected", () => {
    const s = new LinkShortener()
    assert.equal(s.createAlias(1, "ann", "https://a.example", "news"), true)
    assert.equal(s.createAlias(2, "bob", "https://b.example", "news"), false)
    for (let i = 0; i < 10; i++) s.create(3, "ann", `https://x${i}.example`)
    assert.equal(s.createAlias(4, "bob", "https://b.example", "l10"), false)
    assert.equal(s.resolve(5, "news"), "https://a.example")
  })

  test("generated codes skip a code an alias already holds", () => {
    const s = new LinkShortener()
    s.createAlias(1, "ann", "https://alias.example", "l10")
    const codes = Array.from({ length: 10 }, (_, i) => s.create(2, "bob", `https://x${i}.example`))
    assert.deepEqual(codes.slice(8), ["l9", "l11"])
    assert.equal(s.resolve(3, "l10"), "https://alias.example")
  })

  test("a deleted alias can be taken by someone else", () => {
    const s = new LinkShortener()
    s.createAlias(1, "ann", "https://a.example", "promo")
    s.delete(2, "ann", "promo")
    assert.equal(s.createAlias(3, "bob", "https://b.example", "promo"), true)
    assert.equal(s.resolve(4, "promo"), "https://b.example")
  })

  test("listByUser returns live codes in creation order", () => {
    const s = new LinkShortener()
    s.create(1, "ann", "https://a.example")
    s.createAlias(2, "ann", "https://b.example", "zeta")
    s.create(3, "bob", "https://c.example")
    s.createAlias(4, "ann", "https://d.example", "alpha")
    s.create(5, "ann", "https://e.example")
    s.delete(6, "ann", "l1")
    assert.deepEqual(s.listByUser(7, "ann"), ["zeta", "alpha", "l3"])
    assert.deepEqual(s.listByUser(7, "bob"), ["l2"])
    assert.deepEqual(s.listByUser(7, "nobody"), [])
  })
})

describe("level 3", () => {
  test("a link resolves until its expiry time, and not at it", () => {
    const s = new LinkShortener()
    s.create(10, "ann", "https://a.example")
    assert.equal(s.setExpiry(10, "ann", "l1", 5), true)
    assert.equal(s.resolve(14, "l1"), "https://a.example")
    assert.equal(s.resolve(15, "l1"), null)
    assert.equal(s.resolve(100, "l1"), null)
  })

  test("setExpiry rejects strangers, bad ttl and unknown codes", () => {
    const s = new LinkShortener()
    s.create(1, "ann", "https://a.example")
    assert.equal(s.setExpiry(2, "bob", "l1", 10), false)
    assert.equal(s.setExpiry(2, "ann", "l1", 0), false)
    assert.equal(s.setExpiry(2, "ann", "l1", -5), false)
    assert.equal(s.setExpiry(2, "ann", "nope", 10), false)
    assert.equal(s.resolve(1000, "l1"), "https://a.example")
  })

  test("expiry can be moved while live, but an expired link cannot be revived", () => {
    const s = new LinkShortener()
    s.create(0, "ann", "https://a.example")
    s.setExpiry(0, "ann", "l1", 10)
    assert.equal(s.setExpiry(5, "ann", "l1", 20), true) // now expires at 25
    assert.equal(s.resolve(20, "l1"), "https://a.example")
    assert.equal(s.resolve(25, "l1"), null)
    assert.equal(s.setExpiry(30, "ann", "l1", 100), false)
  })

  test("expired links drop out of listByUser and cannot be deleted", () => {
    const s = new LinkShortener()
    s.create(0, "ann", "https://a.example")
    s.create(0, "ann", "https://b.example")
    s.setExpiry(0, "ann", "l1", 5)
    assert.deepEqual(s.listByUser(4, "ann"), ["l1", "l2"])
    assert.deepEqual(s.listByUser(5, "ann"), ["l2"])
    assert.equal(s.delete(6, "ann", "l1"), false)
  })

  test("an expired alias is free again for anyone", () => {
    const s = new LinkShortener()
    s.createAlias(0, "ann", "https://old.example", "sale")
    s.setExpiry(0, "ann", "sale", 10)
    assert.equal(s.createAlias(9, "bob", "https://new.example", "sale"), false)
    assert.equal(s.createAlias(10, "bob", "https://new.example", "sale"), true)
    assert.equal(s.resolve(11, "sale"), "https://new.example")
    assert.deepEqual(s.listByUser(11, "bob"), ["sale"])
  })

  test("generated codes may take a code whose alias has expired", () => {
    const s = new LinkShortener()
    s.createAlias(0, "ann", "https://alias.example", "l10")
    s.setExpiry(0, "ann", "l10", 5)
    const codes = Array.from({ length: 10 }, (_, i) => s.create(10, "bob", `https://x${i}.example`))
    assert.equal(codes[9], "l10")
    assert.equal(s.resolve(11, "l10"), "https://x9.example")
  })
})

describe("level 4", () => {
  test("clicks counts successful resolves of a live link", () => {
    const s = new LinkShortener()
    s.create(0, "ann", "https://a.example")
    assert.equal(s.clicks(1, "l1"), 0)
    s.resolve(2, "l1")
    s.resolve(3, "l1")
    s.resolve(3, "nope")
    assert.equal(s.clicks(4, "l1"), 2)
    assert.equal(s.clicks(4, "nope"), null)
  })

  test("clicks is null once the link expired, and resolving it does not count", () => {
    const s = new LinkShortener()
    s.create(0, "ann", "https://a.example")
    s.setExpiry(0, "ann", "l1", 10)
    s.resolve(5, "l1")
    s.resolve(10, "l1")
    assert.equal(s.clicks(9, "l1"), 1)
    assert.equal(s.clicks(10, "l1"), null)
  })

  test("topLinks orders by clicks, ties by code ascending", () => {
    const s = new LinkShortener()
    s.create(0, "ann", "https://a.example") // l1
    s.create(0, "bob", "https://b.example") // l2
    s.createAlias(0, "ann", "https://c.example", "abc")
    s.createAlias(0, "bob", "https://d.example", "zed")
    for (const code of ["l2", "l2", "zed", "zed", "abc", "l1"]) s.resolve(1, code)
    assert.deepEqual(s.topLinks(2, 3), ["l2(2)", "zed(2)", "abc(1)"])
    assert.deepEqual(s.topLinks(2, 10), ["l2(2)", "zed(2)", "abc(1)", "l1(1)"])
    assert.deepEqual(s.topLinks(2, 0), [])
  })

  test("topLinks skips deleted and expired links", () => {
    const s = new LinkShortener()
    s.create(0, "ann", "https://a.example")
    s.create(0, "ann", "https://b.example")
    s.create(0, "ann", "https://c.example")
    for (const code of ["l1", "l1", "l2", "l3"]) s.resolve(1, code)
    s.delete(2, "ann", "l1")
    s.setExpiry(2, "ann", "l2", 3)
    assert.deepEqual(s.topLinks(5, 5), ["l3(1)"])
  })

  test("topUsers counts lifetime clicks, even on deleted links", () => {
    const s = new LinkShortener()
    s.create(0, "cat", "https://a.example") // l1
    s.create(0, "ann", "https://b.example") // l2
    s.create(0, "bob", "https://c.example") // l3
    s.create(0, "dan", "https://d.example") // l4
    for (const code of ["l1", "l1", "l2", "l3", "l3"]) s.resolve(1, code)
    s.delete(2, "cat", "l1")
    assert.deepEqual(s.topUsers(3, 3), ["bob(2)", "cat(2)", "ann(1)"])
    assert.deepEqual(s.topUsers(3, 9), ["bob(2)", "cat(2)", "ann(1)", "dan(0)"])
  })

  test("a reused alias starts again at zero clicks", () => {
    const s = new LinkShortener()
    s.createAlias(0, "ann", "https://old.example", "sale")
    s.setExpiry(0, "ann", "sale", 10)
    s.resolve(1, "sale")
    s.resolve(2, "sale")
    s.createAlias(20, "bob", "https://new.example", "sale")
    assert.equal(s.clicks(21, "sale"), 0)
    assert.deepEqual(s.topUsers(21, 2), ["ann(2)", "bob(0)"])
  })
})
