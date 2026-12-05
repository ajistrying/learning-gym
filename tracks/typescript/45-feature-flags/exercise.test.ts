import { describe, test } from "node:test"
import assert from "node:assert/strict"
import { FlagService, bucket } from "./exercise.ts"

const none = {}

describe("level 1", () => {
  test("a new flag is on or off for everyone", () => {
    const f = new FlagService()
    assert.equal(f.createFlag(1, "dark-mode", true), true)
    assert.equal(f.createFlag(1, "beta", false), true)
    assert.equal(f.isEnabled(2, "dark-mode", "u1", none), true)
    assert.equal(f.isEnabled(2, "dark-mode", "u2", { country: "BR" }), true)
    assert.equal(f.isEnabled(2, "beta", "u1", none), false)
  })

  test("unknown flags are off", () => {
    const f = new FlagService()
    assert.equal(f.isEnabled(1, "ghost", "u1", none), false)
  })

  test("a flag name can't be created twice", () => {
    const f = new FlagService()
    f.createFlag(1, "beta", true)
    assert.equal(f.createFlag(2, "beta", false), false)
    assert.equal(f.isEnabled(3, "beta", "u1", none), true)
  })

  test("setEnabled flips the flag; unknown flags give false", () => {
    const f = new FlagService()
    f.createFlag(1, "beta", false)
    assert.equal(f.setEnabled(2, "beta", true), true)
    assert.equal(f.isEnabled(3, "beta", "u1", none), true)
    assert.equal(f.setEnabled(4, "beta", false), true)
    assert.equal(f.isEnabled(5, "beta", "u1", none), false)
    assert.equal(f.setEnabled(6, "ghost", true), false)
  })

  test("deleted flags are off and can be created again", () => {
    const f = new FlagService()
    f.createFlag(1, "beta", true)
    assert.equal(f.deleteFlag(2, "beta"), true)
    assert.equal(f.deleteFlag(3, "beta"), false)
    assert.equal(f.isEnabled(4, "beta", "u1", none), false)
    assert.equal(f.setEnabled(5, "beta", true), false)
    assert.equal(f.createFlag(6, "beta", true), true)
    assert.equal(f.isEnabled(7, "beta", "u1", none), true)
  })
})

describe("level 2", () => {
  test("a matching rule decides the result", () => {
    const f = new FlagService()
    f.createFlag(1, "pix", false)
    f.setEnabled(1, "pix", true)
    f.addRule(2, "pix", "country", ["BR", "PT"], true)
    f.addRule(2, "pix", "plan", ["free"], false)
    assert.equal(f.isEnabled(3, "pix", "u1", { country: "BR" }), true)
    assert.equal(f.isEnabled(3, "pix", "u2", { country: "US", plan: "free" }), false)
    assert.equal(f.isEnabled(3, "pix", "u3", { country: "US", plan: "pro" }), true) // no match: default on
  })

  test("rules are checked in the order added; the first match wins", () => {
    const f = new FlagService()
    f.createFlag(1, "pix", true)
    f.addRule(2, "pix", "plan", ["free"], false)
    f.addRule(2, "pix", "country", ["BR"], true)
    assert.equal(f.isEnabled(3, "pix", "u1", { country: "BR", plan: "free" }), false)
    assert.equal(f.isEnabled(3, "pix", "u1", { country: "BR", plan: "pro" }), true)
  })

  test("a missing attribute never matches", () => {
    const f = new FlagService()
    f.createFlag(1, "pix", true)
    f.addRule(2, "pix", "country", ["BR"], false)
    assert.equal(f.isEnabled(3, "pix", "u1", none), true)
    assert.equal(f.isEnabled(3, "pix", "u1", { region: "BR" }), true)
  })

  test("a user override beats every rule", () => {
    const f = new FlagService()
    f.createFlag(1, "pix", true)
    f.addRule(2, "pix", "country", ["US"], false)
    assert.equal(f.setOverride(3, "pix", "vip", true), true)
    assert.equal(f.isEnabled(4, "pix", "vip", { country: "US" }), true)
    f.setOverride(5, "pix", "vip", false)
    assert.equal(f.isEnabled(6, "pix", "vip", { country: "BR" }), false)
  })

  test("a disabled flag is off for everyone, overrides included", () => {
    const f = new FlagService()
    f.createFlag(1, "pix", true)
    f.addRule(2, "pix", "country", ["BR"], true)
    f.setOverride(2, "pix", "vip", true)
    f.setEnabled(3, "pix", false)
    assert.equal(f.isEnabled(4, "pix", "vip", { country: "BR" }), false)
  })

  test("clearRules removes rules but keeps overrides", () => {
    const f = new FlagService()
    f.createFlag(1, "pix", true)
    f.addRule(2, "pix", "country", ["BR"], false)
    f.setOverride(2, "pix", "u9", false)
    assert.equal(f.clearRules(3, "pix"), true)
    assert.equal(f.isEnabled(4, "pix", "u1", { country: "BR" }), true)
    assert.equal(f.isEnabled(4, "pix", "u9", none), false)
  })

  test("rule and override calls on unknown flags give false", () => {
    const f = new FlagService()
    assert.equal(f.addRule(1, "ghost", "country", ["BR"], true), false)
    assert.equal(f.clearRules(1, "ghost"), false)
    assert.equal(f.setOverride(1, "ghost", "u1", true), false)
    assert.equal(f.isEnabled(2, "ghost", "u1", { country: "BR" }), false)
  })
})

describe("level 3", () => {
  test("bucket is the given FNV-1a hash", () => {
    assert.equal(bucket("checkout", "u0"), 96)
    assert.equal(bucket("checkout", "u1"), 15)
    assert.equal(bucket("checkout", "u2"), 34)
    assert.equal(bucket("search", "u1"), 11)
  })

  test("a rollout lets in users whose bucket is below the percentage", () => {
    const f = new FlagService()
    f.createFlag(1, "checkout", true)
    assert.equal(f.setRollout(2, "checkout", 30), true)
    assert.equal(f.isEnabled(3, "checkout", "u1", none), true) // 15
    assert.equal(f.isEnabled(3, "checkout", "u4", none), true) // 20
    assert.equal(f.isEnabled(3, "checkout", "u2", none), false) // 34
    assert.equal(f.isEnabled(3, "checkout", "u0", none), false) // 96
    f.setRollout(4, "checkout", 35)
    assert.equal(f.isEnabled(5, "checkout", "u2", none), true)
  })

  test("0% is nobody and 100% is everybody", () => {
    const f = new FlagService()
    f.createFlag(1, "checkout", true)
    f.setRollout(2, "checkout", 0)
    const users = Array.from({ length: 200 }, (_, i) => `user${i}`)
    assert.equal(users.some((u) => f.isEnabled(3, "checkout", u, none)), false)
    f.setRollout(4, "checkout", 100)
    assert.equal(users.every((u) => f.isEnabled(5, "checkout", u, none)), true)
  })

  test("rollouts are sticky: raising the percentage only adds users", () => {
    const f = new FlagService()
    f.createFlag(1, "checkout", true)
    const users = Array.from({ length: 1000 }, (_, i) => `user${i}`)
    f.setRollout(2, "checkout", 20)
    const at20 = users.filter((u) => f.isEnabled(3, "checkout", u, none))
    f.setRollout(4, "checkout", 50)
    const at50 = users.filter((u) => f.isEnabled(5, "checkout", u, none))
    assert.ok(at20.every((u) => at50.includes(u)))
    assert.ok(at50.length > 400 && at50.length < 600, `about half, got ${at50.length}`)
  })

  test("overrides and matching rules are not subject to the rollout", () => {
    const f = new FlagService()
    f.createFlag(1, "checkout", true)
    f.setRollout(2, "checkout", 0)
    f.addRule(3, "checkout", "staff", ["yes"], true)
    f.setOverride(3, "checkout", "u0", true)
    assert.equal(f.isEnabled(4, "checkout", "u0", none), true)
    assert.equal(f.isEnabled(4, "checkout", "u2", { staff: "yes" }), true)
    assert.equal(f.isEnabled(4, "checkout", "u2", { staff: "no" }), false)
  })

  test("invalid percentages are refused", () => {
    const f = new FlagService()
    f.createFlag(1, "checkout", true)
    for (const bad of [-1, 101, 12.5, Number.NaN]) assert.equal(f.setRollout(2, "checkout", bad), false)
    assert.equal(f.setRollout(2, "ghost", 50), false)
    assert.equal(f.isEnabled(3, "checkout", "u0", none), true)
  })
})

describe("level 4", () => {
  test("history lists every successful change", () => {
    const f = new FlagService()
    f.createFlag(1, "pix", false)
    f.createFlag(2, "pix", true) // refused: not recorded
    f.setEnabled(3, "pix", true)
    f.addRule(4, "pix", "country", ["BR"], true)
    f.setOverride(5, "pix", "u1", false)
    f.setRollout(6, "pix", 50)
    f.setRollout(7, "pix", 500) // refused
    f.clearRules(8, "pix")
    f.setEnabled(9, "pix", false)
    f.deleteFlag(10, "pix")
    assert.deepEqual(f.history("pix"), [
      "1:create", "3:enable", "4:add-rule", "5:override", "6:rollout", "8:clear-rules", "9:disable", "10:delete",
    ])
    assert.deepEqual(f.history("ghost"), [])
  })

  test("rollback restores the whole config as of a timestamp", () => {
    const f = new FlagService()
    f.createFlag(1, "pix", true)
    f.addRule(2, "pix", "country", ["BR"], false)
    f.setRollout(3, "pix", 0)
    f.setOverride(4, "pix", "u1", true)
    assert.equal(f.isEnabled(5, "pix", "u9", { country: "US" }), false)
    assert.equal(f.rollback(6, "pix", 2), true)
    assert.equal(f.isEnabled(7, "pix", "u9", { country: "US" }), true) // rollout back to 100
    assert.equal(f.isEnabled(7, "pix", "u9", { country: "BR" }), false) // rule kept
    assert.equal(f.isEnabled(7, "pix", "u1", { country: "BR" }), false) // override gone
    assert.deepEqual(f.history("pix").slice(-1), ["6:rollback"])
  })

  test("rollback uses the last change at or before the timestamp", () => {
    const f = new FlagService()
    f.createFlag(10, "pix", false)
    f.setEnabled(20, "pix", true)
    f.setEnabled(20, "pix", false)
    f.setEnabled(30, "pix", true)
    f.rollback(40, "pix", 25)
    assert.equal(f.isEnabled(41, "pix", "u1", none), false)
    f.rollback(50, "pix", 19)
    assert.equal(f.isEnabled(51, "pix", "u1", none), false)
    f.rollback(60, "pix", 30)
    assert.equal(f.isEnabled(61, "pix", "u1", none), true)
  })

  test("rollback before the flag existed, or of an unknown flag, fails", () => {
    const f = new FlagService()
    f.createFlag(10, "pix", true)
    assert.equal(f.rollback(20, "pix", 9), false)
    assert.equal(f.rollback(20, "ghost", 100), false)
    assert.deepEqual(f.history("pix"), ["10:create"])
  })

  test("rollback can undo a delete, and can roll back to a deleted state", () => {
    const f = new FlagService()
    f.createFlag(1, "pix", true)
    f.addRule(2, "pix", "plan", ["free"], false)
    f.deleteFlag(3, "pix")
    assert.equal(f.rollback(4, "pix", 2), true)
    assert.equal(f.isEnabled(5, "pix", "u1", { plan: "free" }), false)
    assert.equal(f.isEnabled(5, "pix", "u1", { plan: "pro" }), true)
    assert.equal(f.rollback(6, "pix", 3), true)
    assert.equal(f.isEnabled(7, "pix", "u1", none), false)
    assert.equal(f.createFlag(8, "pix", true), true)
  })

  test("a rollback is itself a change you can roll back to", () => {
    const f = new FlagService()
    f.createFlag(1, "pix", true)
    f.setEnabled(2, "pix", false)
    f.rollback(3, "pix", 1)
    f.setEnabled(4, "pix", false)
    f.rollback(5, "pix", 3)
    assert.equal(f.isEnabled(6, "pix", "u1", none), true)
    assert.deepEqual(f.history("pix"), ["1:create", "2:disable", "3:rollback", "4:disable", "5:rollback"])
  })
})
