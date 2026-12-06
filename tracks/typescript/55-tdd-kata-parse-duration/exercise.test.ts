/**
 * Grades BOTH halves of exercise.ts:
 *   (a) your parseDuration must pass a hidden reference suite (reference/suite.ts);
 *   (b) your tests must pass on the reference implementation (reference/impl.ts) and fail on every mutant.
 * Each run happens in a temp dir. For (a), subject.ts re-exports your exercise.ts; for (b), subject.ts IS the
 * implementation under test, so your tests (which go through subject.ts) exercise it, not your own code.
 */
import { test } from "node:test"
import assert from "node:assert/strict"
import { spawnSync } from "node:child_process"
import { copyFileSync, mkdtempSync, rmSync, writeFileSync } from "node:fs"
import { tmpdir } from "node:os"
import { join } from "node:path"

const HERE = import.meta.dirname
const SRC = process.env.GYM_SRC ?? HERE // mutants/reference live in the track, not your workspace
const MIN_TESTS = 8
// Neutral names + a vague area, so a survivor tells you where to look, not what the bug is.
const MUTANTS: Record<string, string> = {
  m1: "the smallest possible input",
  m2: "unit sizes",
  m3: "how units combine",
  m4: "how units combine (another way)",
  m5: "the end of the input",
  m6: "milliseconds next to other units",
  m7: "the start of the input",
}

type Run = { code: number | null; out: string }

function run(subject: string, testFile: string, extraArgs: string[] = []): Run {
  const dir = mkdtempSync(join(tmpdir(), "gym-ts-"))
  try {
    writeFileSync(join(dir, "package.json"), '{"type": "module"}')
    copyFileSync(join(HERE, "exercise.ts"), join(dir, "exercise.ts"))
    copyFileSync(subject, join(dir, "subject.ts"))
    if (testFile !== "exercise.ts") copyFileSync(join(SRC, "reference", "suite.ts"), join(dir, testFile))
    // NODE_TEST_CONTEXT (set by the outer runner) would make the nested runner report into this one.
    const env = Object.fromEntries(Object.entries(process.env).filter(([k]) => !k.startsWith("NODE_TEST")))
    const r = spawnSync(process.execPath, ["--test", "--test-reporter=spec", "--disable-warning=ExperimentalWarning",
      ...extraArgs, testFile], { cwd: dir, env: { ...env, NO_COLOR: "1" }, encoding: "utf8", timeout: 30_000 })
    return { code: r.status, out: `${r.stdout}${r.stderr}`.trim() }
  } finally {
    rmSync(dir, { recursive: true, force: true })
  }
}

let cache: Map<string, Run> | undefined
const runs = () => cache ??= new Map([
  // Importing exercise.ts registers your own tests as well; the name pattern keeps only the reference suite.
  ["yours", run(join(HERE, "subject.ts"), "reference.test.ts", ["--test-name-pattern=^hidden reference suite$"])],
  ["reference", run(join(SRC, "reference", "impl.ts"), "exercise.ts")],
  ...Object.keys(MUTANTS).map((m): [string, Run] => [m, run(join(SRC, "mutants", `${m}.ts`), "exercise.ts")]),
])
const failed = ({ code, out }: Run) => code !== null && code !== 0 && /^ℹ fail [1-9]/m.test(out)

test("(a) your parseDuration passes the hidden reference suite", () => {
  const { code, out } = runs().get("yours")!
  if (code !== 0) {
    const fails = out.split("\n").filter((l) => /^\s+✖ /.test(l)).map((l) => l.trim())
    assert.fail(`Your implementation fails ${fails.length || "some"} reference checks:\n`
      + `${(fails.length ? [...new Set(fails)].join("\n") : out).slice(0, 3000)}`)
  }
})

test("(b) your tests pass on the reference implementation", () => {
  const { code, out } = runs().get("reference")!
  if (code !== 0) {
    assert.fail("Your tests fail on a correct parseDuration, so at least one of them expects something the spec "
      + `doesn't say (exit ${code}):\n${out.slice(-3000)}`)
  }
})

test("(b) your tests catch every mutant", (t) => {
  if (runs().get("reference")!.code !== 0) return t.skip("make your tests pass on the reference implementation first")
  const survived: string[] = []
  Object.entries(MUTANTS).forEach(([m, area], i) => {
    const r = runs().get(m)!
    if (r.code === null) survived.push(`  mutant ${i + 1} timed out (area: ${area})`)
    else if (!failed(r)) survived.push(`  mutant ${i + 1} survived (area: ${area})`)
  })
  if (survived.length) {
    assert.fail(`Caught ${Object.keys(MUTANTS).length - survived.length}/${Object.keys(MUTANTS).length} mutants. `
      + `Add tests that would fail on these:\n${survived.join("\n")}`)
  }
})

test("you wrote enough tests", () => {
  const tests = Number(/^ℹ tests (\d+)/m.exec(runs().get("reference")!.out)?.[1] ?? 0)
  assert.ok(tests >= MIN_TESTS, `your suite ran ${tests} tests; write at least ${MIN_TESTS}.`)
})
