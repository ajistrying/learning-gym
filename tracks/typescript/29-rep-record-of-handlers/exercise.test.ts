import { test } from "node:test"
import assert from "node:assert/strict"
import { readFileSync } from "node:fs"
import { describe, invoice, label, monthlyCost } from "./exercise.ts"
import type { Resource } from "./exercise.ts"

const vm: Resource = { kind: "vm", id: "web-1", vcpus: 2, hours: 720 }
const bucket: Resource = { kind: "bucket", id: "logs", gb: 500 }
const db: Resource = { kind: "database", id: "main", gb: 100, replicas: 2 }

test("pinned: cost, description and label per kind", () => {
  assert.equal(monthlyCost(vm), 57.6)
  assert.equal(monthlyCost(bucket), 10)
  assert.ok(Math.abs(monthlyCost(db) - 30) < 1e-9)
  assert.equal(describe(db), "Database main (100 GB, 2 replicas)")
  assert.deepEqual([vm, bucket, db].map(label), ["compute", "storage", "data"])
})

test("pinned: invoice lines", () => {
  assert.deepEqual(invoice([vm, bucket]), [
    "compute: VM web-1 (2 vCPU, 720h) = $57.60",
    "storage: Bucket logs (500 GB) = $10.00",
  ])
})

test("new kind: cdn (0.08 per GB out, label 'network')", () => {
  const cdn: Resource = { kind: "cdn", id: "assets", gbOut: 250 }
  assert.deepEqual(invoice([cdn]), ["network: CDN assets (250 GB out) = $20.00"])
})

test("structure: no switch and no kind comparisons left", () => {
  const code = readFileSync("exercise.ts", "utf8").replace(/\/\*[\s\S]*?\*\/|\/\/.*$/gm, "")
  assert.doesNotMatch(code, /\bswitch\b/)
  assert.doesNotMatch(code, /kind\s*[!=]==/)
})
