/** Grades YOUR tests in exercise.ts: they must pass on impl.ts and fail on every planted mutant. */
import { test } from "node:test"
import assert from "node:assert/strict"
import { spawnSync } from "node:child_process"
import { copyFileSync, mkdtempSync, readFileSync, rmSync, symlinkSync, writeFileSync } from "node:fs"
import { tmpdir } from "node:os"
import { join } from "node:path"

const HERE = import.meta.dirname
const SRC = process.env.GYM_SRC ?? HERE // mutants/reference live in the track, not your workspace
const MIN_TESTS = 4
const MIN_PROPERTIES = 3
const SEED = 20261205 // fixed, so the same suite gets the same verdict every time
// Neutral names + a vague area, so a survivor tells you where to look, not what the bug is.
const MUTANTS: Record<string, string> = {
  m1: "formatting negative amounts",
  m2: "the digits after the point",
  m3: "thousands separators when formatting",
  m4: "parsing large amounts",
  m5: "input validation in formatCents",
  m6: "what parseCents accepts",
}

type Run = { code: number | null; out: string }

function runSuite(impl: string): Run {
  const dir = mkdtempSync(join(tmpdir(), "gym-ts-"))
  try {
    writeFileSync(join(dir, "package.json"), '{"type": "module"}')
    copyFileSync(join(HERE, "exercise.ts"), join(dir, "exercise.ts"))
    copyFileSync(impl, join(dir, "impl.ts"))
    // Node resolves "fast-check" next to the importing file, so the temp dir needs a node_modules too.
    symlinkSync(join(process.env.GYM_ROOT ?? join(HERE, "../../.."), "node_modules"), join(dir, "node_modules"), "dir")
    writeFileSync(join(dir, "seed.mjs"), `import fc from "fast-check"\nfc.configureGlobal({ seed: ${SEED} })\n`)
    // NODE_TEST_CONTEXT (set by the outer runner) would make the nested runner report into this one.
    const env = Object.fromEntries(Object.entries(process.env).filter(([k]) => !k.startsWith("NODE_TEST")))
    const r = spawnSync(process.execPath, ["--import", "./seed.mjs", "--test", "--test-reporter=spec",
      "--disable-warning=ExperimentalWarning", "exercise.ts"],
    { cwd: dir, env: { ...env, NO_COLOR: "1" }, encoding: "utf8", timeout: 60_000 })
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

test("you wrote enough tests and properties", () => {
  const tests = Number(/^ℹ tests (\d+)/m.exec(runs().get("real")!.out)?.[1] ?? 0)
  const props = readFileSync(join(HERE, "exercise.ts"), "utf8").match(/\bfc\.(property|asyncProperty)\s*\(/g)?.length ?? 0
  assert.ok(tests >= MIN_TESTS, `your suite ran ${tests} tests; write at least ${MIN_TESTS}.`)
  assert.ok(props >= MIN_PROPERTIES, `exercise.ts has ${props} fc.property calls; write at least ${MIN_PROPERTIES}.`)
})
