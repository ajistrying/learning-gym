/** Grades YOUR tests in exercise.ts: they must pass on impl.ts AND impl_refactored.ts, and fail on every mutant. */
import { test } from "node:test"
import assert from "node:assert/strict"
import { spawnSync } from "node:child_process"
import { copyFileSync, mkdtempSync, rmSync, writeFileSync } from "node:fs"
import { tmpdir } from "node:os"
import { join } from "node:path"

const HERE = import.meta.dirname
const SRC = process.env.GYM_SRC ?? HERE // mutants/reference live in the track, not your workspace
const MIN_TESTS = 6
// Neutral names + a vague area, so a survivor tells you where to look, not what the bug is.
const MUTANTS: Record<string, string> = {
  m1: "when the discount starts",
  m2: "the discount amount",
  m3: "scanning a SKU twice",
  m4: "quantity validation",
  m5: "remove",
  m6: "what a rejected scan leaves behind",
  m7: "the order of receipt lines",
}

type Run = { code: number | null; out: string }

function runSuite(impl: string): Run {
  const dir = mkdtempSync(join(tmpdir(), "gym-ts-"))
  try {
    writeFileSync(join(dir, "package.json"), '{"type": "module"}')
    copyFileSync(join(HERE, "exercise.ts"), join(dir, "exercise.ts"))
    copyFileSync(impl, join(dir, "impl.ts"))
    // NODE_TEST_CONTEXT (set by the outer runner) would make the nested runner report into this one.
    const env = Object.fromEntries(Object.entries(process.env).filter(([k]) => !k.startsWith("NODE_TEST")))
    const r = spawnSync(process.execPath, ["--test", "--test-reporter=spec", "--disable-warning=ExperimentalWarning",
      "exercise.ts"], { cwd: dir, env: { ...env, NO_COLOR: "1" }, encoding: "utf8", timeout: 30_000 })
    return { code: r.status, out: `${r.stdout}${r.stderr}`.trim() }
  } finally {
    rmSync(dir, { recursive: true, force: true })
  }
}

let cache: Map<string, Run> | undefined
const runs = () => cache ??= new Map([
  ["impl.ts", runSuite(join(HERE, "impl.ts"))],
  ["impl_refactored.ts", runSuite(join(HERE, "impl_refactored.ts"))],
  ...Object.keys(MUTANTS).map((m): [string, Run] => [m, runSuite(join(SRC, "mutants", `${m}.ts`))]),
])
const failed = ({ code, out }: Run) => code !== null && code !== 0 && /^ℹ fail [1-9]/m.test(out)
const passesBoth = () => runs().get("impl.ts")!.code === 0 && runs().get("impl_refactored.ts")!.code === 0

test("your tests pass on impl.ts", () => {
  const { code, out } = runs().get("impl.ts")!
  if (code !== 0) assert.fail(`Your tests must pass against impl.ts (exit ${code}):\n${out.slice(-3000)}`)
})

test("your tests pass on impl_refactored.ts (same behaviour, different internals)", () => {
  const { code, out } = runs().get("impl_refactored.ts")!
  if (code !== 0) {
    assert.fail("impl_refactored.ts behaves exactly like impl.ts, so a failure here means a test depends on "
      + `internals (fields, helper methods, call counts, message wording). Exit ${code}:\n${out.slice(-3000)}`)
  }
})

test("your tests catch every mutant", (t) => {
  if (!passesBoth()) return t.skip("make your tests pass on both implementations first")
  const survived: string[] = []
  Object.entries(MUTANTS).forEach(([m, area], i) => {
    const run = runs().get(m)!
    if (run.code === null) survived.push(`  mutant ${i + 1} timed out (area: ${area})`)
    else if (!failed(run)) survived.push(`  mutant ${i + 1} survived (area: ${area})`)
  })
  if (survived.length) {
    assert.fail(`Caught ${Object.keys(MUTANTS).length - survived.length}/${Object.keys(MUTANTS).length} mutants. `
      + `Add tests that would fail on these:\n${survived.join("\n")}`)
  }
})

test("you wrote enough tests", () => {
  const tests = Number(/^ℹ tests (\d+)/m.exec(runs().get("impl.ts")!.out)?.[1] ?? 0)
  assert.ok(tests >= MIN_TESTS, `your suite ran ${tests} tests; write at least ${MIN_TESTS}.`)
})
