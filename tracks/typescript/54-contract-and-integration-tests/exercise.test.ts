/** Grades YOUR tests in exercise.ts: they must pass on impl.ts and fail on every planted mutant. */
import { test } from "node:test"
import assert from "node:assert/strict"
import { spawnSync } from "node:child_process"
import { copyFileSync, mkdtempSync, rmSync, writeFileSync } from "node:fs"
import { tmpdir } from "node:os"
import { join } from "node:path"

const HERE = import.meta.dirname
const SRC = process.env.GYM_SRC ?? HERE // mutants/reference live in the track, not your workspace
const MIN_TESTS = 10
// Neutral names + a vague area, so a survivor tells you where to look, not what the bug is.
const MUTANTS: Record<string, string> = {
  m1: "InMemoryNoteRepo: what get hands out",
  m2: "InMemoryNoteRepo: remove",
  m3: "JsonFileNoteRepo: list",
  m4: "JsonFileNoteRepo: ids",
  m5: "JsonFileNoteRepo: update",
  m6: "handler: POST validation",
  m7: "handler: GET by id",
  m8: "handler: DELETE",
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
  ["real", runSuite(join(HERE, "impl.ts"))],
  ...Object.keys(MUTANTS).map((m): [string, Run] => [m, runSuite(join(SRC, "mutants", `${m}.ts`))]),
])
const failed = ({ code, out }: Run) => code !== null && code !== 0 && /^ℹ fail [1-9]/m.test(out)

test("your tests pass on the real impl.ts", () => {
  const { code, out } = runs().get("real")!
  if (code !== 0) assert.fail(`Your tests must pass against the correct impl.ts (exit ${code}):\n${out.slice(-3000)}`)
})

test("your tests catch every mutant", (t) => {
  if (runs().get("real")!.code !== 0) return t.skip("fix the failing tests first")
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
  const tests = Number(/^ℹ tests (\d+)/m.exec(runs().get("real")!.out)?.[1] ?? 0)
  assert.ok(tests >= MIN_TESTS, `your suite ran ${tests} tests; write at least ${MIN_TESTS}.`)
})
