// The hidden reference suite: the grader runs it against YOUR parseDuration (via subject.ts).
import { describe, test } from "node:test"
import assert from "node:assert/strict"
import * as subject from "./subject.ts"

const parse = (text: string) => subject.parseDuration(text)

describe("hidden reference suite", () => {
  const ok: [string, number][] = [
    ["0s", 0], ["7s", 7000], ["999ms", 999], ["3m", 180_000], ["2h", 7_200_000], ["2d", 172_800_000],
    ["007s", 7000], ["1h30m", 5_400_000], ["2m5s", 125_000], ["1s1ms", 1001], ["5m10ms", 300_010],
    ["1d1ms", 86_400_001], ["1d2h3m4s5ms", 93_784_005], ["10d", 864_000_000],
  ]
  for (const [text, ms] of ok) test(`${JSON.stringify(text)} -> ${ms}`, () => assert.equal(parse(text), ms))

  const bad = ["", "5", "s", "ms", "1w", "1H", "1m1h", "1s1m", "1ms1s", "1s1s", "2h2h", "1h ", " 1h", "1h 30m",
    "1hx", "1h30", "+1h", "-1h", "1.5h", "1e3ms", "1,5h", "1y"]
  for (const text of bad) {
    test(`${JSON.stringify(text)} throws a RangeError`, () => assert.throws(() => parse(text), RangeError))
  }
})
