import { describe, test } from "node:test"
import assert from "node:assert/strict"
import * as subject from "./subject.ts"

// ---------- implementation ----------

const UNITS = [86_400_000, 3_600_000, 60_000, 1000, 1] // d, h, m, s, ms
// Each unit optional, at most once, in this order; the regex enforces the grammar in one place.
const PATTERN = /^(?:(\d+)d)?(?:(\d+)h)?(?:(\d+)m)?(?:(\d+)s)?(?:(\d+)ms)?$/

export function parseDuration(text: string): number {
  const m = PATTERN.exec(text)
  if (!text || !m) throw new RangeError(`invalid duration: ${JSON.stringify(text)}`)
  return UNITS.reduce((total, size, i) => total + Number(m[i + 1] ?? 0) * size, 0)
}

// ---------- tests ----------

const parse = (text: string) => subject.parseDuration(text)

describe("single units", () => {
  const cases: [string, number][] = [
    ["0s", 0], ["5s", 5000], ["250ms", 250], ["2m", 120_000], ["1h", 3_600_000], ["1d", 86_400_000], ["05m", 300_000],
  ]
  for (const [text, ms] of cases) test(`${text} is ${ms}ms`, () => assert.equal(parse(text), ms))
})

describe("combinations add up", () => {
  test("1h30m", () => assert.equal(parse("1h30m"), 5_400_000))
  test("1s500ms: ms after s", () => assert.equal(parse("1s500ms"), 1500))
  test("all five units", () => assert.equal(parse("1d2h3m4s5ms"), 86_400_000 + 7_200_000 + 180_000 + 4000 + 5))
})

describe("rejects", () => {
  const bad: [string, string][] = [
    ["", "empty"], ["10", "number without unit"], ["h", "unit without number"], ["1w", "unknown unit"],
    ["30m1h", "units out of order"], ["1h1h", "repeated unit"], ["1hx", "trailing junk"], ["1h30", "trailing digits"],
    ["-5s", "sign"], [" 5s", "leading space"], ["1.5h", "decimal"],
  ]
  for (const [text, why] of bad) test(`${JSON.stringify(text)} (${why})`, () => assert.throws(() => parse(text), RangeError))
})
