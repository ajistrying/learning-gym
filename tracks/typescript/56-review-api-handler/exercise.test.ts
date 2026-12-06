import { test } from "node:test"
import assert from "node:assert/strict"
import { createHash } from "node:crypto"
import { readFileSync } from "node:fs"
import { join } from "node:path"
import type { Comment, Severity } from "./review.ts"
import { review } from "./exercise.ts"

// The planted issues live in the track (reference/issues.json), never in your workspace.
type Issue = { area: string; min: Severity; ranges: [number, number][] }
const SRC = process.env.GYM_SRC ?? import.meta.dirname
const ISSUES: Issue[] = JSON.parse(readFileSync(join(SRC, "reference", "issues.json"), "utf8"))

const PR_SHA256 = "df95b18a2e650faceaf69abf001ce5dcd1459ddac178ff8e5a2f0d47cef5b24c"
const RANK: Record<Severity, number> = { nit: 0, minor: 1, major: 2, blocker: 3 }
const pr = readFileSync(new URL("./pr.ts", import.meta.url), "utf8").replaceAll("\r\n", "\n")
const prLines = pr.split("\n").length

const near = (c: Comment, i: Issue) => i.ranges.some(([a, b]) => a <= c.line && c.line <= b)
const hits = (c: Comment, i: Issue) => near(c, i) && RANK[c.severity] >= RANK[i.min]

// One comment answers one issue: bipartite matching (Kuhn), blockers first so they are never displaced.
function match(comments: Comment[]): Set<Issue> {
  const owner = new Map<number, Issue>() // comment index -> issue
  const tryAssign = (issue: Issue, seen: Set<number>): boolean => {
    for (const [ci, c] of comments.entries()) {
      if (seen.has(ci) || !hits(c, issue)) continue
      seen.add(ci)
      const prev = owner.get(ci)
      if (!prev || tryAssign(prev, seen)) {
        owner.set(ci, issue)
        return true
      }
    }
    return false
  }
  const ordered = [...ISSUES].sort((a, b) => RANK[b.min] - RANK[a.min])
  for (const issue of ordered) tryAssign(issue, new Set())
  return new Set(owner.values())
}

function explain(missed: Issue[]): string {
  return missed
    .map((i) => {
      const low = review.filter((c) => near(c, i) && !hits(c, i))
      const why = low.length ? ` (you commented nearby, but as "${low[0]?.severity}": is that severe enough?)` : ""
      return `  - ${i.area}${why}`
    })
    .join("\n")
}

test("pr.ts is unchanged (the answer key points at its line numbers)", () => {
  assert.equal(createHash("sha256").update(pr).digest("hex"), PR_SHA256,
    "pr.ts was edited. Restore it: the review must point at the original lines.")
})

test("every comment points at a real line and says something", () => {
  assert.ok(review.length > 0, "the review is empty: add comments to `review` in exercise.ts")
  for (const c of review) {
    assert.ok(Number.isInteger(c.line) && c.line >= 1 && c.line <= prLines, `line ${c.line} is not a line of pr.ts`)
    assert.ok(c.note.trim().length >= 15, `line ${c.line}: the note is too short to act on; say what is wrong and what to do`)
  }
})

test("every blocker is flagged, at blocker severity", () => {
  const found = match(review)
  const missed = ISSUES.filter((i) => i.min === "blocker" && !found.has(i))
  assert.equal(missed.length, 0, `Missed ${missed.length} blocker(s), in these areas:\n${explain(missed)}`)
})

test("most of the other issues are found", () => {
  const found = match(review)
  const others = ISSUES.filter((i) => i.min !== "blocker")
  const missed = others.filter((i) => !found.has(i))
  const need = Math.round(others.length * 0.7)
  assert.ok(others.length - missed.length >= need,
    `Found ${others.length - missed.length} of ${others.length} non-blocker issues; need ${need}. Missed areas:\n${explain(missed)}`)
})

test("the review is focused (not a comment on every line)", () => {
  const noise = review.filter((c) => !ISSUES.some((i) => near(c, i)))
  assert.ok(noise.length <= ISSUES.length,
    `${noise.length} comments are on lines with no planted issue (limit ${ISSUES.length}). ` +
      "A review that flags everything hides what matters.")
})
