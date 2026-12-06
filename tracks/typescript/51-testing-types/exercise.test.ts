// Grades YOUR type tests in exercise.ts: it must compile against impl.ts and FAIL to compile against
// every planted mutant (same runtime code, looser or wrong types).
import { test } from "node:test"
import assert from "node:assert/strict"
import { execFile } from "node:child_process"
import { existsSync, mkdtempSync, readFileSync, copyFileSync, rmSync, writeFileSync } from "node:fs"
import { tmpdir } from "node:os"
import { dirname, join } from "node:path"
import { promisify } from "node:util"

const HERE = import.meta.dirname
const SRC = process.env.GYM_SRC ?? HERE // mutants/reference live in the track, not your workspace
const MIN_CHECKS = 6
// Neutral numbers + a vague area: a survivor tells you where to look, not what the bug is.
const MUTANTS: Record<string, string> = {
  m1: "which keys pick accepts",
  m2: "what pick returns",
  m3: "whether groupBy's groups can be missing",
  m4: "groupBy's keys",
  m5: "what emit accepts",
  m6: "what handlers receive",
  m7: "which events can be subscribed to",
}

/** The gym's own tsc: walk up from here (the workspace) or from where gym was started (validate's temp copy). */
function findGymRoot(): string | undefined {
  if (process.env.GYM_ROOT) return process.env.GYM_ROOT
  for (let start of [HERE, process.env.PWD, process.cwd()]) {
    for (let dir = start; dir; dir = dir === dirname(dir) ? "" : dirname(dir)) {
      if (existsSync(join(dir, "node_modules", ".bin", "tsc"))) return dir
    }
  }
}
const ROOT = findGymRoot()

/** Type-check exercise.ts with `impl` copied in as impl.ts, with the same flags gym uses. */
async function typecheck(impl: string): Promise<{ ok: boolean; out: string }> {
  const dir = mkdtempSync(join(tmpdir(), "gym-types-"))
  try {
    copyFileSync(join(HERE, "exercise.ts"), join(dir, "exercise.ts"))
    copyFileSync(impl, join(dir, "impl.ts"))
    writeFileSync(join(dir, "package.json"), '{"type": "module"}')
    const args = [join(ROOT!, "node_modules", ".bin", "tsc"), "--noEmit", "--strict", "--target", "es2023",
      "--module", "nodenext", "--allowImportingTsExtensions", "--erasableSyntaxOnly", "--noUncheckedIndexedAccess",
      "--typeRoots", join(ROOT!, "node_modules", "@types"), "--types", "node", "--pretty", "false",
      "exercise.ts", "impl.ts"]
    try {
      await promisify(execFile)(process.execPath, args, { cwd: dir, timeout: 60_000 })
      return { ok: true, out: "" }
    } catch (e) {
      const { stdout = "", stderr = "" } = e as { stdout?: string; stderr?: string }
      return { ok: false, out: (stdout + stderr).trim() || String(e) }
    }
  } finally {
    rmSync(dir, { recursive: true, force: true })
  }
}

const names = Object.keys(MUTANTS)
const [real, ...mutants] = ROOT
  ? await Promise.all([join(HERE, "impl.ts"), ...names.map((m) => join(SRC, "mutants", `${m}.ts`))].map(typecheck))
  : []

test("TypeScript is installed", () => {
  assert.ok(ROOT, "Couldn't find node_modules/.bin/tsc: run `npm install` in the gym root.")
})

test("your type tests compile against the real impl.ts", (t) => {
  if (!ROOT) return t.skip("TypeScript not found")
  assert.ok(real?.ok, `exercise.ts must type-check against the correct impl.ts:\n${real?.out.slice(-3000)}`)
})

test("your type tests reject every mutant", (t) => {
  if (!real?.ok) return t.skip("fix the type errors against impl.ts first")
  const survivors = names.flatMap((m, i) => (mutants[i]?.ok ? [`  mutant ${i + 1} survived (area: ${MUTANTS[m]})`] : []))
  assert.ok(survivors.length === 0, `Caught ${names.length - survivors.length}/${names.length} mutants. ` +
    `Add type tests that would stop compiling on these:\n${survivors.join("\n")}`)
})

test(`you wrote at least ${MIN_CHECKS} checks (Expect<...> or @ts-expect-error)`, () => {
  const src = readFileSync(join(HERE, "exercise.ts"), "utf8")
  const directives = src.match(/^\s*\/\/\s*@ts-expect-error/gm)?.length ?? 0
  const expects = src.replace(/\/\/.*$/gm, "").match(/(?<!type )\bExpect</g)?.length ?? 0 // not the helper itself
  const count = directives + expects
  assert.ok(count >= MIN_CHECKS, `exercise.ts has ${count} checks; write at least ${MIN_CHECKS}.`)
})
