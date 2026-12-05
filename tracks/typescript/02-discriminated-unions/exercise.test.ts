import { test } from "node:test"
import assert from "node:assert/strict"
import { assertNever, describe, type FetchState } from "./exercise.ts"

test("describe covers every state", () => {
  assert.equal(describe({ status: "idle" }), "idle")
  assert.equal(describe({ status: "loading" }), "loading")
  assert.equal(describe({ status: "success", data: ["a", "b"] }), "loaded 2 items")
  assert.equal(describe({ status: "error", error: "boom" }), "failed: boom")
})

test("assertNever throws if a bad value sneaks in at runtime", () => {
  assert.throws(() => assertNever("surprise" as never), Error)
})

// Type-level tests: checked by tsc, never run. Each marked line must NOT compile.
export function typeTests() {
  // @ts-expect-error success must carry data
  const noData: FetchState = { status: "success" }
  // @ts-expect-error error must carry an error message
  const noError: FetchState = { status: "error" }
  // @ts-expect-error idle has no error field
  const idleWithError: FetchState = { status: "idle", error: "x" }
  // @ts-expect-error loading has no data field
  const loadingWithData: FetchState = { status: "loading", data: [] }
  // @ts-expect-error assertNever only accepts `never`
  assertNever("idle")

  const narrowed = (s: FetchState) => {
    if (s.status === "success") {
      const items: string[] = s.data // narrowed: data is definitely there
    }
  }
  return [noData, noError, idleWithError, loadingWithData, narrowed]
}
