import { test } from "node:test"
import assert from "node:assert/strict"
import { request } from "./exercise.ts"

test("builds a request once url and method are set, in either order", () => {
  assert.deepEqual(request().url("/a").method("GET").build(), { url: "/a", method: "GET", headers: {} })
  assert.deepEqual(request().method("DELETE").url("/b").build(), { url: "/b", method: "DELETE", headers: {} })
})

test("optional parts: headers accumulate (last wins) and body is set", () => {
  const req = request()
    .header("Accept", "text/plain")
    .method("POST")
    .header("X-Id", "1")
    .url("/orders")
    .header("Accept", "application/json")
    .body("{}")
    .build()
  assert.deepEqual(req, {
    url: "/orders", method: "POST", headers: { Accept: "application/json", "X-Id": "1" }, body: "{}",
  })
})

test("no body call means no body key", () => {
  assert.equal("body" in request().url("/").method("GET").build(), false)
})

test("builders are immutable: a shared base can be branched", () => {
  const base = request().header("Auth", "t").url("/items")
  const get = base.method("GET").build()
  const post = base.method("POST").header("X", "y").body("hi").build()
  assert.deepEqual(get, { url: "/items", method: "GET", headers: { Auth: "t" } })
  assert.deepEqual(post, { url: "/items", method: "POST", headers: { Auth: "t", X: "y" }, body: "hi" })
})

test("built requests don't share header objects", () => {
  const ready = request().url("/").method("GET")
  const a = ready.build()
  a.headers["mutated"] = "yes"
  assert.deepEqual(ready.build().headers, {})
})

// Type-level tests: checked by tsc, never run. Each marked line must NOT compile.
export function typeTests() {
  // @ts-expect-error nothing set yet
  request().build()
  // @ts-expect-error method is still missing
  request().url("/").build()
  // @ts-expect-error url is still missing
  request().method("GET").header("a", "b").build()
  // @ts-expect-error not an HTTP method we support
  request().method("FETCH")
  // Setting a field twice is allowed; it still compiles.
  request().url("/a").url("/b").method("PUT").build()
}
