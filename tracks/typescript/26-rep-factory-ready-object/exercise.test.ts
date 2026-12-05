import { test } from "node:test"
import assert from "node:assert/strict"
import { readFileSync } from "node:fs"
import { createSearchIndex } from "./exercise.ts"
import type { Doc } from "./exercise.ts"

const docs: Doc[] = [
  { id: "install", text: "Install the CLI with npm." },
  { id: "config", text: "Config files live in your home directory. The CLI reads them on start." },
  { id: "faq", text: "FAQ: why does npm install fail behind a proxy?" },
]

test("pinned: single-term search is case-insensitive and sorted by id", () => {
  const index = createSearchIndex(docs)
  assert.deepEqual(index.search("cli"), ["config", "install"])
  assert.deepEqual(index.search("NPM"), ["faq", "install"])
  assert.deepEqual(index.search("missing"), [])
  assert.equal(index.size, 3)
})

test("the index is ready as soon as the factory returns", () => {
  assert.deepEqual(createSearchIndex([]).search("anything"), [])
})

test("the index is a snapshot: later changes to the input array don't leak in", () => {
  const input = [...docs]
  const index = createSearchIndex(input)
  input.push({ id: "late", text: "cli" })
  assert.deepEqual(index.search("cli"), ["config", "install"])
  assert.equal(index.size, 3)
})

test("new: multi-word queries match docs containing every word", () => {
  const index = createSearchIndex(docs)
  assert.deepEqual(index.search("npm install"), ["faq", "install"])
  assert.deepEqual(index.search("the cli"), ["config", "install"])
  assert.deepEqual(index.search("npm proxy"), ["faq"])
  assert.deepEqual(index.search("  "), [])
})

test("structure: no setDocuments/build steps and no 'not built' state left", () => {
  const code = readFileSync("exercise.ts", "utf8").replace(/\/\*[\s\S]*?\*\/|\/\/.*$/gm, "")
  assert.doesNotMatch(code, /\bsetDocuments\b/)
  assert.doesNotMatch(code, /\bbuild\s*\(/)
  assert.doesNotMatch(code, /not built/)
})

// Type-level tests: checked by tsc, never run. Each marked line must NOT compile.
export function typeTests() {
  // @ts-expect-error you can't get an index without giving it documents
  createSearchIndex()
  const index = createSearchIndex(docs)
  // @ts-expect-error there is no build step to forget
  index.build()
  // @ts-expect-error size is read-only
  index.size = 0
}
