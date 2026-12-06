// Grades YOUR tests in exercise.ts: they must pass on impl.ts and fail on every planted mutant.
import { test } from "node:test"
import assert from "node:assert/strict"
import { spawnSync } from "node:child_process"
import { copyFileSync, mkdtempSync, readFileSync, rmSync, writeFileSync } from "node:fs"
import { tmpdir } from "node:os"
import { join } from "node:path"

const HERE = import.meta.dirname
const SRC = process.env.GYM_SRC ?? HERE // mutants/reference live in the track, not your workspace
const MIN_TESTS = 5
// Neutral numbers + a vague area: a survivor tells you where to look, not what the bug is.
const MUTANTS: Record<string, string> = {
  m1: "how many attempts retry makes",
  m2: "what retry does between attempts",
  m3: "retry timing",
  m4: "which failure retry reports",
  m5: "handling a failed attempt",
  m6: "when every attempt fails",
  m7: "the moment a cache entry expires",
  m8: "overwriting a cache entry",
}

/** Run exercise.ts in a temp dir with `impl` copied in as impl.ts. code 0 = all tests passed. */
function runSuite(impl: string): { code: number | null; out: string } {
  const dir = mkdtempSync(join(tmpdir(), "gym-mutant-"))
  try {
    copyFileSync(join(HERE, "exercise.ts"), join(dir, "exercise.ts"))
    copyFileSync(impl, join(dir, "impl.ts"))
    writeFileSync(join(dir, "package.json"), '{"type": "module"}')
    // NODE_TEST_CONTEXT is set while we run under `node --test`; left in, the child reports into us.
    const env = Object.fromEntries(Object.entries(process.env).filter(([k]) => !k.startsWith("NODE_TEST")))
    const r = spawnSync(process.execPath, ["--test", "--test-reporter=spec", "--disable-warning=ExperimentalWarning",
      "exercise.ts"], { cwd: dir, env: { ...env, NO_COLOR: "1" }, encoding: "utf8", timeout: 30_000 })
    if (r.error || r.status === null) return { code: null, out: `did not finish: ${r.error ?? r.signal}` }
    return { code: r.status, out: (r.stdout + r.stderr).trim() }
  } finally {
    rmSync(dir, { recursive: true, force: true })
  }
}

const real = runSuite(join(HERE, "impl.ts"))

test("your tests pass on the real impl.ts", () => {
  assert.ok(real.code === 0, `Your tests must pass against the correct impl.ts:\n${real.out.slice(-3000)}`)
})

test("your tests catch every mutant", (t) => {
  if (real.code !== 0) return t.skip("fix the failing tests first")
  const survivors = Object.entries(MUTANTS).flatMap(([m, area], i) => {
    const { code, out } = runSuite(join(SRC, "mutants", `${m}.ts`))
    if (code === 0) return [`  mutant ${i + 1} survived (area: ${area})`]
    if (code === null) return [`  mutant ${i + 1}: ${out}`]
    return []
  })
  const n = Object.keys(MUTANTS).length
  assert.ok(survivors.length === 0,
    `Caught ${n - survivors.length}/${n} mutants. Add tests that would fail on these:\n${survivors.join("\n")}`)
})

test(`you wrote at least ${MIN_TESTS} test()/it() calls`, () => {
  const src = readFileSync(join(HERE, "exercise.ts"), "utf8").replace(/\/\/.*$/gm, "")
  const count = src.match(/\b(test|it)\s*\(/g)?.length ?? 0
  assert.ok(count >= MIN_TESTS, `exercise.ts has ${count} test()/it() calls; write at least ${MIN_TESTS}.`)
})
