/**
 * TDD kata: parseDuration (the spec is in the lesson). Write BOTH halves in this file:
 *
 *   1. the implementation: export function parseDuration
 *   2. the tests: they call `subject.parseDuration`, never the local function directly, so the
 *      grader can point them at other implementations (see subject.ts)
 *
 * Red, green, refactor: one small test, the least code that passes it, tidy, repeat.
 */
import { test } from "node:test"
import assert from "node:assert/strict"
import * as subject from "./subject.ts"

// ---------- implementation ----------

export function parseDuration(text: string): number {
  throw new Error(`not implemented: ${text}`)
}

// ---------- tests ----------

test("seconds", () => {
  assert.equal(subject.parseDuration("5s"), 5000)
})
